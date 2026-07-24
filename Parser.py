import Tree

class Parser:
    def __init__(self, tokens, sym_table, errors, semantic_errors):
        self.tokens = tokens
        self.pos = 0
        self.sym_table = sym_table
        self.errors = errors
        self.semantic_errors = semantic_errors

        # ================= ESTRUTURAS DE GERAÇÃO DE CÓDIGO =================
        self.code = []           # Vetor C da MEPA (lista de strings ou tuplas com as instruções)
        self.label_counter = 0   # Gerador de rótulos L1, L2, L3...

    def emit(self, instruction, arg=None):
        """Insere uma instrução da MEPA no vetor de código C."""
        if arg is not None:
            self.code.append(f"{instruction} {arg}")
        else:
            self.code.append(f"{instruction}")

    def new_label(self):
        """Gera um novo rótulo único (ex: L1, L2, L3...)."""
        self.label_counter += 1
        return f"L{self.label_counter}"

    # ================= MÉTODOS AUXILIARES DO PARSER =================

    def error(self, message):
        token = self.current()
        if not token and self.pos > 0 and self.pos - 1 < len(self.tokens):
            token = self.tokens[self.pos - 1]
            
        self.errors.append({
            "message": message,
            "line": token.line if token else "-",
            "col": token.col_start if token else "-"
        })

    def semantic_error(self, message):
        token = self.current()
        if not token and self.pos > 0 and self.pos - 1 < len(self.tokens):
            token = self.tokens[self.pos - 1]

        self.semantic_errors.append({
            "message": message,
            "line": token.line if token else "-",
            "col": token.col_start if token else "-"
        })

    def current(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def advance(self):
        self.pos += 1

    def sync(self, sync_symbols):
        while self.current() is not None:
            if self.current().type in sync_symbols:
                return
            self.advance()

    def match(self, token_type, sync_symbols):
        token = self.current()

        if token and token.type == token_type:
            self.advance()
            return token

        self.error(f"Esperado token do tipo {token_type}, mas encontrado {token.type if token else 'EOF'}")
        self.sync(sync_symbols)
        return None
    
    def match_node(self, token_type, sync_symbols, flag_return_token=False):
        curr_token = self.current()
        token = self.match(token_type, sync_symbols)
        if token:
            node = Tree.TreeNode(type=token.type, value=token.lexeme)
            if flag_return_token:
                return token, node
            return node
        else:
            err_node = Tree.TreeNode('<ERROR>', f'Token do tipo {token_type} esperado')
            if flag_return_token:
                return None, err_node
            return err_node        
            
    def fill_table(self, identifiers, type_token, category):
        count = 0
        for ident in identifiers:
            if self.sym_table.lookup_current_scope(ident.lexeme):
                error_message = f"Erro Semântico: {category.capitalize()} '{ident.lexeme}' já existe no escopo atual"
                self.semantic_error(error_message)
            else:
                t_name = type_token.lexeme if type_token else "indefinido"
                self.sym_table.insert(name=ident.lexeme, type=t_name, category=category)
                count += 1
        return count

    def verify_unutilized_variables(self):
        for symbol in self.sym_table.symbols:
            if symbol.lexical_level == self.sym_table.current_level and not symbol.used:
                if (symbol.category == "variável") and (symbol.type != "nome_programa"):
                    token = self.current()
                    self.semantic_errors.append({
                        "message": f"Aviso Semântico: A {symbol.category} '{symbol.name}' foi declarada, mas nunca utilizada.",
                        "line": token.line if token else "-",
                        "col": token.col_start if token else "-"
                    })

    # ================= REGRAS GRAMATICAIS COM GERAÇÃO =================

    def programa(self):
        program_node = Tree.TreeNode(type="<programa>")
        
        # GERAR: Inicializa a MEPA
        self.emit("INPP")

        program_node.add_child(self.match_node("programa", {"identificador", "ponto_virgula", "identificador_tipo", "procedimento", "begin", "ponto"}))

        name = self.match("identificador", {"ponto_virgula", "identificador_tipo", "procedimento", "begin", "ponto"})

        if name:
            self.sym_table.insert(name=name.lexeme, type="nome_programa", category="variável", rel_address=-1)  
            program_node.add_child(Tree.TreeNode(type="Terminal", value=name.lexeme))

        program_node.add_child(self.match_node("ponto_virgula", {"identificador_tipo", "procedimento", "begin", "ponto"}))
        program_node.add_child(self.bloco())
        program_node.add_child(self.match_node("ponto", {}))

        self.verify_unutilized_variables()

        # Desaloca apenas as variáveis globais alocadas no nível 0
        total_global_vars = self.sym_table.get_current_scope_vars_count()
        if total_global_vars > 0:
            self.emit("DMEM", total_global_vars)

        self.emit("PARA")

        return program_node

    def bloco(self):
        block_node = Tree.TreeNode(type="<bloco>")
        if self.current() and self.current().type == "identificador_tipo":
            block_node.add_child(self.parte_declaracao_variaveis())

        if self.current() and self.current().type == "procedimento":
            block_node.add_child(self.parte_declaracao_sub_rotinas())

        block_node.add_child(self.comando_composto())
        return block_node

    def parte_declaracao_variaveis(self):
        variable_declaration_part_node = Tree.TreeNode(type="<parte_declaracao_variaveis>")
        
        # Adiciona a primeira declaração de variáveis como filho do nó da árvore
        variable_declaration_part_node.add_child(self.declaracao_variaveis())

        while self.current() and self.current().type == "ponto_virgula":
            variable_declaration_part_node.add_child(
                self.match_node("ponto_virgula", {"identificador_tipo", "procedimento", "begin"})
            )

            if self.current() and self.current().type == "identificador_tipo":
                # Adiciona as declarações subsequentes ao nó pai
                variable_declaration_part_node.add_child(self.declaracao_variaveis())
            else:
                break

        return variable_declaration_part_node

    def declaracao_variaveis(self):
        variable_declaration_node = Tree.TreeNode(type="<declaracao_variaveis>")
        tipo = self.match("identificador_tipo", {"identificador", "ponto_virgula"})

        if tipo:
            variable_declaration_node.add_child(self.tipo(tipo))
        
        identifiers, variable_list_node = self.lista_identificadores()
        variable_declaration_node.add_child(variable_list_node)
        
        # Insere na Tabela de Símbolos e obtém quantas variáveis foram declaradas
        num_added = self.fill_table(identifiers, tipo, "variável")

        # GERAR MEPA: Emite a instrução AMEM 1 para cada variável alocada
        for _ in range(num_added):
            self.emit("AMEM", 1)

        # ponto e virgula
        variable_declaration_node.add_child(self.match_node("ponto_virgula", {"identificador_tipo", "procedimento", "begin"}))
        # Retorna o Nó da Árvore Sintática para ser encadeado no nó pai
        return variable_declaration_node
    
    def tipo(self, tipo):
        type_node = Tree.TreeNode(type="<tipo>")
        type_node.add_child(Tree.TreeNode(type="Terminal", value=tipo.lexeme))
        return type_node

    def lista_identificadores(self):
        variable_list_node = Tree.TreeNode(type="<lista_identificadores>")  
        ids = []
        sync_set = {"virgula", "dois_pontos", "ponto_virgula"}

        token, variable_child = self.match_node("identificador", sync_set, flag_return_token=True)

        if token: 
            ids.append(token)
        variable_list_node.add_child(variable_child)

        while self.current() and self.current().type == "virgula":
            variable_list_node.add_child(self.match_node("virgula", sync_set))

            token, variable_child = self.match_node("identificador", sync_set, flag_return_token=True)
            if token:
                ids.append(token)
            variable_list_node.add_child(variable_child)

        return ids, variable_list_node

    def parte_declaracao_sub_rotinas(self):
        subroutine_declaration_part_node = Tree.TreeNode(type="<parte_declaracao_sub_rotinas>")
        subroutine_declaration_part_node.add_child(self.declaracao_procedimento())

        while self.current() and self.current().type == "ponto_virgula":
            subroutine_declaration_part_node.add_child(self.match_node("ponto_virgula", {"procedimento", "begin"}))

            if self.current() and self.current().type == "procedimento":
                subroutine_declaration_part_node.add_child(self.declaracao_procedimento())
            else:
                break

        return subroutine_declaration_part_node
    def declaracao_procedimento(self):
        subroutine_declaration_node = Tree.TreeNode(type="<declaracao_procedimento>")
        subroutine_declaration_node.add_child(self.match_node("procedimento", {"identificador", "abre_parentese", "ponto_virgula"}))
        identificador = self.match("identificador", {"abre_parentese", "ponto_virgula"})

        proc_symbol = None
        if identificador:
            if self.sym_table.lookup_current_scope(identificador.lexeme):
                error_message = f"Erro Semântico: Procedimento '{identificador.lexeme}' já declarado"
                self.semantic_error(error_message)
                subroutine_declaration_node.add_child(Tree.TreeNode('<ERROR>', error_message))
            else:  
                subroutine_declaration_node.add_child(Tree.TreeNode(type="Terminal", value=identificador.lexeme)) 
                proc_symbol = self.sym_table.insert(name=identificador.lexeme, type='procedure', category="procedimento")
                proc_symbol.params = []

        lbl_fim_proc = self.new_label()
        lbl_inicio_proc = self.new_label()
        
        self.emit("DSVS", lbl_fim_proc)
        self.emit(f"{lbl_inicio_proc}: NADA")

        if proc_symbol:
            proc_symbol.label = lbl_inicio_proc

        self.sym_table.enter_scope(identificador.lexeme if identificador else "subrotina")

        params_info = []
        if self.current() and self.current().type == "abre_parentese":
            param_node, params_info = self.parametros_formais() 
            subroutine_declaration_node.add_child(param_node)
            if proc_symbol:
                proc_symbol.params_info = params_info
                proc_symbol.params = [p['type'] for p in params_info]

        self.emit("ENPR", f"{self.sym_table.current_level},{len(params_info)}")

        subroutine_declaration_node.add_child(self.match_node("ponto_virgula", {"identificador_tipo", "procedimento", "begin"}))
        
        # Analisa o bloco local (aloca variáveis locais com AMEM se houver)
        subroutine_declaration_node.add_child(self.bloco())

        num_params = len(params_info)
        
        # RTPR remove o nível e a quantidade exata de parâmetros
        self.emit("RTPR", f"{self.sym_table.current_level},{num_params}")

        self.verify_unutilized_variables()
        self.sym_table.exit_scope()
        self.emit(f"{lbl_fim_proc}: NADA")

        return subroutine_declaration_node
    
    def parametros_formais(self):
        formal_parameters_node = Tree.TreeNode(type="<parametros_formais>")
        formal_parameters_node.add_child(self.match_node("abre_parentese", {"ponto_virgula", "variavel", "identificador", "fecha_parentese"}))

        param_types = []
        secao_node, p_types = self.secao_parametros_formais()
        formal_parameters_node.add_child(secao_node)
        param_types.extend(p_types)

        while self.current() and self.current().type == "ponto_virgula":
            formal_parameters_node.add_child(self.match_node("ponto_virgula", {"variavel", "identificador", "fecha_parentese"}))
            secao_node, p_types = self.secao_parametros_formais()
            formal_parameters_node.add_child(secao_node)
            param_types.extend(p_types)

        formal_parameters_node.add_child(self.match_node("fecha_parentese", {"ponto_virgula"}))
        return formal_parameters_node, param_types
    
    def secao_parametros_formais(self):
        formal_parameter_section_node = Tree.TreeNode(type="<secao_parametros_formais>")

        is_var = False
        if self.current() and self.current().type == "variavel":
            is_var = True
            formal_parameter_section_node.add_child(self.match_node("variavel", {"dois_pontos", "identificador_tipo", "ponto_virgula", "fecha_parentese"}))

        identifiers, variable_list_node = self.lista_identificadores()
        formal_parameter_section_node.add_child(variable_list_node)

        formal_parameter_section_node.add_child(self.match_node("dois_pontos", {"identificador_tipo", "ponto_virgula", "fecha_parentese"}))

        identificador_tipo, child = self.match_node("identificador_tipo", {"ponto_virgula", "fecha_parentese"}, flag_return_token=True)
        formal_parameter_section_node.add_child(child)

        # Preenche a Tabela de Símbolos marcando o modo de passagem (var ou valor)
        passed_mode = "var" if is_var else "value"
        types_list = []
        params_info = []

        for ident in identifiers:
            sym = self.sym_table.lookup_current_scope(ident.lexeme)
            if not sym:
                t_name = identificador_tipo.lexeme if identificador_tipo else "indefinido"
                sym = self.sym_table.insert(name=ident.lexeme, type=t_name, category="parâmetro", passed_as=passed_mode)
            else:
                sym.passed_as = passed_mode
            
            types_list.append(sym.type)
            params_info.append({'name': sym.name, 'type': sym.type, 'passed_as': passed_mode})

        return formal_parameter_section_node, params_info

    def comando_composto(self):
        compound_command_node = Tree.TreeNode(type="<comando_composto>")
        compound_command_node.add_child(self.match_node("begin", {"identificador", "identificador_procedimento", "if", "while", "begin", "ponto_virgula", "end"}))

        if self.current() and self.current().type != "end":
            compound_command_node.add_child(self.comando())

            while self.current() and self.current().type == "ponto_virgula":
                compound_command_node.add_child(self.match_node("ponto_virgula", {"identificador", "identificador_procedimento", "if", "while", "begin", "ponto_virgula", "end"}))
                compound_command_node.add_child(self.comando())

        compound_command_node.add_child(self.match_node("end", {"ponto", "ponto_virgula", "end", "else"}))
        return compound_command_node
    
    def comando(self):
        command_node = Tree.TreeNode(type="<comando>")
        token = self.current()

        if not token or token.type == "end":
            return command_node

        if token.type in ("identificador", "identificador_procedimento"):
            ident, child = self.match_node(token.type, {"if", "while", "begin", "abre_colchete", "fecha_colchete", "atribuicao", "abre_parentese", "fecha_parentese", "ponto_virgula", "end", "else"}, flag_return_token=True)
            command_node.add_child(child)
            command_node.add_child(self.resto_identificador(ident))
        elif token.type == "if":
            command_node.add_child(self.comando_condicional())
        elif token.type == "while":
            command_node.add_child(self.comando_repetitivo())
        elif token.type == "begin":
            command_node.add_child(self.comando_composto())
        else:
            self.error(f"Comando inesperado: '{token.lexeme}'")
            self.advance() 
            command_node.add_child(Tree.TreeNode('<ERROR>', f"Comando inesperado: '{token.lexeme}'"))
        
        return command_node

    def resto_identificador(self, ident):
        ident_rest_node = Tree.TreeNode(type="<resto_identificador>")
        token = self.current()

        # 1. Atribuição: ident := expressao
        if token and token.type == "atribuicao":
            ident_symbol = None
            if ident:
                ident_symbol = self.sym_table.lookup(ident.lexeme)
                if not ident_symbol:
                    self.semantic_error(f"Erro Semântico: Identificador '{ident.lexeme}' não declarado.")
                else:
                    self.sym_table.mark_used(ident.lexeme)
    
            ident_rest_node.add_child(self.match_node("atribuicao", {"abre_parentese", "fecha_parentese", "ponto_virgula", "end", "else"}))
            
            expr_node, expr_type = self.expressao()
            ident_rest_node.add_child(expr_node)

            if ident_symbol:
                if ident_symbol.type != expr_type:
                    self.semantic_error(f"Erro Semântico: Incompatibilidade de tipos na atribuição.")
                
                # GERAR MEPA: Se for parâmetro por referência (var), usa ARMI
                if getattr(ident_symbol, 'category', '') == "parâmetro" and getattr(ident_symbol, 'passed_as', '') == "var":
                    self.emit("ARMI", f"{ident_symbol.lexical_level},{ident_symbol.rel_address}")
                else:
                    self.emit("ARMZ", f"{ident_symbol.lexical_level},{ident_symbol.rel_address}")

        # 2. Chamada de Procedimentos (read / write / definidos pelo usuário)
        elif token and token.type == "abre_parentese":
            proc_symbol = None
            if ident:
                proc_symbol = self.sym_table.lookup(ident.lexeme)
                if not proc_symbol:
                    self.semantic_error(f"Erro Semântico: Procedimento '{ident.lexeme}' não declarado.")
                else:
                    self.sym_table.mark_used(ident.lexeme)

            ident_rest_node.add_child(self.match_node("abre_parentese", {"fecha_parentese", "ponto_virgula", "end", "else"}))

            if ident and ident.lexeme == "read":
                identifiers, list_node = self.lista_identificadores()
                ident_rest_node.add_child(list_node)
                for var_tok in identifiers:
                    symbol = self.sym_table.lookup(var_tok.lexeme)
                    if symbol:
                        self.emit("LEIT")
                        if getattr(symbol, 'category', '') == "parâmetro" and getattr(symbol, 'passed_as', '') == "var":
                            self.emit("ARMI", f"{symbol.lexical_level},{symbol.rel_address}")
                        else:
                            self.emit("ARMZ", f"{symbol.lexical_level},{symbol.rel_address}")

            elif ident and ident.lexeme == "write":
                list_node, actual_types = self.lista_expressoes()
                ident_rest_node.add_child(list_node)
                for _ in actual_types:
                    self.emit("IMPR")

            else:
                # PROCEDIMENTO DO USUÁRIO
                params_info = getattr(proc_symbol, 'params_info', [])
                idx = 0
                
                if self.current() and self.current().type != "fecha_parentese":
                    while True:
                        is_var_param = (idx < len(params_info) and params_info[idx].get('passed_as') == 'var')
                        
                        if is_var_param and self.current() and self.current().type == "identificador":
                            var_tok = self.current()
                            sym_var = self.sym_table.lookup(var_tok.lexeme)
                            if sym_var:
                                self.emit("CREN", f"{sym_var.lexical_level},{sym_var.rel_address}")
                            
                            arg_node = Tree.TreeNode(type="Terminal", value=var_tok.lexeme)
                            ident_rest_node.add_child(arg_node)
                            self.advance()
                        else:
                            expr_node, expr_type = self.expressao()
                            ident_rest_node.add_child(expr_node)

                        idx += 1
                        if self.current() and self.current().type == "virgula":
                            ident_rest_node.add_child(self.match_node("virgula", {"ponto_virgula", "fecha_parentese"}))
                        else:
                            break

                if proc_symbol and hasattr(proc_symbol, 'label'):
                    self.emit("CHPR", proc_symbol.label)

            ident_rest_node.add_child(self.match_node("fecha_parentese", {"ponto_virgula", "end", "else"}))
        return ident_rest_node
    # ================= ESTRUTURA PARA VOCÊ CONTINUAR (IF e WHILE) =================

    def comando_condicional(self):
        sync_symbols = {"then", "else", "ponto_virgula", "end"}
        conditional_command_node = Tree.TreeNode(type="<comando_condicional>")
        conditional_command_node.add_child(self.match_node("if", sync_symbols))

        expr_node, expr_type = self.expressao()
        conditional_command_node.add_child(expr_node)

        if expr_type != "boolean":
            self.semantic_error("Erro Semântico: A condição do 'if' deve ser 'boolean'.")

        l1 = self.new_label() # Rótulo para o else/fim
        l2 = self.new_label() # Rótulo para o fim do else

        # GERAR: Se a condição for falsa, pula para L1
        self.emit("DSVF", l1)

        conditional_command_node.add_child(self.match_node("then", sync_symbols))
        conditional_command_node.add_child(self.comando())

        if self.current() and self.current().type == "else":
            # GERAR: Pula o bloco else se executou o then
            self.emit("DSVS", l2)
            self.emit(f"{l1}: NADA") # Marca inicio do Else

            conditional_command_node.add_child(self.match_node("else", sync_symbols))
            conditional_command_node.add_child(self.comando())
            
            self.emit(f"{l2}: NADA") # Marca Fim
        else:
            self.emit(f"{l1}: NADA") # Marca Fim se não tiver else

        return conditional_command_node

    def comando_repetitivo(self):
        sync_symbols = {"do", "ponto_virgula", "end"}
        repetitive_command_node = Tree.TreeNode(type="<comando_repetitivo>")
        repetitive_command_node.add_child(self.match_node("while", sync_symbols))

        l1 = self.new_label() # Rótulo do início do loop
        l2 = self.new_label() # Rótulo da saída do loop

        # GERAR: Marca o início da verificação da condição
        self.emit(f"{l1}: NADA")

        expr_node, expr_type = self.expressao()
        repetitive_command_node.add_child(expr_node)
        
        if expr_type != "boolean":
            self.semantic_error("Erro Semântico: A condição do 'while' deve ser 'boolean'.")

        # GERAR: Se for falso, sai do loop
        self.emit("DSVF", l2)

        repetitive_command_node.add_child(self.match_node("do", sync_symbols))
        repetitive_command_node.add_child(self.comando())

        # GERAR: Volta para a condição
        self.emit("DSVS", l1)
        self.emit(f"{l2}: NADA") # Marca a saída

        return repetitive_command_node

    # ================= EXPRESSÕES E OPERADORES =================

    def lista_expressoes(self):
        expression_list_node = Tree.TreeNode(type="<lista_expressoes>")
        expr_node, expr_type = self.expressao() 
        expression_list_node.add_child(expr_node)
        actual_types = [expr_type]

        while self.current() and self.current().type == "virgula":
            expression_list_node.add_child(self.match_node("virgula", {"ponto_virgula", "fecha_parentese"}))
            expr_node, expr_type = self.expressao()
            expression_list_node.add_child(expr_node)
            actual_types.append(expr_type)

        return expression_list_node, actual_types

    def expressao(self):
        expression_node = Tree.TreeNode(type="<expressao>")
        expr_left_node, type_actual = self.expressao_simples()
        expression_node.add_child(expr_left_node)

        if self.current() and self.current().type == "relacao":
            relacao_token = self.current()
            expression_node.add_child(self.match_node("relacao", {"ponto_virgula", "end", "then", "do", "fecha_parentese", "fecha_colchete", "virgula"}))
            
            expr_right_node, type_right = self.expressao_simples()
            expression_node.add_child(expr_right_node)

            if type_actual != type_right:
                self.semantic_error(f"Erro Semântico: Tipos incompatíveis para comparação '{relacao_token.lexeme}'.")

            # GERAR: Instruções de Comparação Relacional
            rel_op = relacao_token.lexeme
            if rel_op == "=": self.emit("CMIG")
            elif rel_op == "<>": self.emit("CMDG")
            elif rel_op == "<": self.emit("CMME")
            elif rel_op == "<=": self.emit("CMEG")
            elif rel_op == ">": self.emit("CMMA")
            elif rel_op == ">=": self.emit("CMAG")

            type_actual = "boolean"
        
        return expression_node, type_actual

    def expressao_simples(self):
        sync_symbols = {"ponto_virgula", "end", "else", "then", "do", "fecha_parentese", "fecha_colchete", "virgula", "relacao"}
        simple_expression_node = Tree.TreeNode(type="<expressao_simples>")
        optional_sign = None

        if self.current() and self.current().type in ("operador_soma", "operador_subtracao"):
            optional_sign = self.current()
            simple_expression_node.add_child(self.match_node(self.current().type, sync_symbols))

        termo_left_node, type_actual = self.termo()
        simple_expression_node.add_child(termo_left_node)

        if optional_sign:
            if type_actual != "int":
                self.semantic_error("Erro Semântico: Sinal unário exige operando 'int'.")
            if optional_sign.type == "operador_subtracao":
                self.emit("INVR") # Inverte o sinal do valor no topo

        while self.current() and self.current().type in ("operador_soma", "operador_subtracao", "or"):
            op_token = self.current()
            simple_expression_node.add_child(self.match_node(op_token.type, sync_symbols))

            termo_right_node, type_right = self.termo()
            simple_expression_node.add_child(termo_right_node)

            if op_token.type == "operador_soma":
                self.emit("SOMA")
            elif op_token.type == "operador_subtracao":
                self.emit("SUBT")
            elif op_token.type == "or":
                self.emit("DISJ")

            type_actual = "int" if op_token.type != "or" else "boolean"

        return simple_expression_node, type_actual

    def termo(self):
        sync_symbols = {"operador_soma", "operador_subtracao", "or", "ponto_virgula", "end", "else", "then", "do", "fecha_parentese", "fecha_colchete", "virgula", "relacao"}
        term_node = Tree.TreeNode(type="<termo>")
        factor_left_node, type_actual = self.fator()
        term_node.add_child(factor_left_node)

        while self.current() and self.current().type in ("operador_multiplicacao", "operador_divisao", "and"):
            op_token = self.current()
            term_node.add_child(self.match_node(op_token.type, sync_symbols))

            fator_right_node, type_right = self.fator()
            term_node.add_child(fator_right_node)

            if op_token.type == "operador_multiplicacao":
                self.emit("MULT")
            elif op_token.type == "operador_divisao":
                self.emit("DIVI")
            elif op_token.type == "and":
                self.emit("CONJ")

            type_actual = "int" if op_token.type != "and" else "boolean"
        
        return term_node, type_actual
    
    def fator(self):
        sync_symbols_fator = {"operador_multiplicacao", "operador_divisao", "and", "operador_soma", "operador_subtracao", "or", "relacao", "ponto_virgula", "end", "else", "then", "do", "fecha_parentese", "fecha_colchete", "virgula"}

        factor_node = Tree.TreeNode(type="<fator>")
        token = self.current()
        factor_type = "error"

        if not token:
            self.error("Fim de arquivo inesperado")
            return factor_node, factor_type
        
        if token.type == "numero_inteiro":
            num_tok = self.match("numero_inteiro", sync_symbols_fator)
            if num_tok:
                # GERAR: Carrega Constante Inteira
                self.emit("CRCT", num_tok.lexeme)
                factor_node.add_child(Tree.TreeNode(type="numero_inteiro", value=num_tok.lexeme))
            factor_type = "int"

        elif token.type == "identificador_constante":
            ident = self.match_node("identificador_constante", sync_symbols_fator, flag_return_token=True)
            val = 1 if token.lexeme == "true" else 0
            # GERAR: Carrega Constante Booleana (1 ou 0)
            self.emit("CRCT", val)
            factor_type = "boolean" 
            factor_node.add_child(ident[1] if isinstance(ident, tuple) else ident)
        
        elif token.type == "identificador":
            ident = self.match("identificador", sync_symbols_fator | {"abre_colchete"})
            if ident:
                symbol = self.sym_table.lookup(ident.lexeme)
                if not symbol:
                    self.semantic_error(f"Erro Semântico: Identificador '{ident.lexeme}' não declarado.")
                else:
                    self.sym_table.add_reference(ident.lexeme)
                    factor_type = symbol.type
                    
                    # GERAR MEPA: Se for parâmetro por referência (var), usa CRVI
                    if getattr(symbol, 'category', '') == "parâmetro" and getattr(symbol, 'passed_as', '') == "var":
                        self.emit("CRVI", f"{symbol.lexical_level},{symbol.rel_address}")
                    else:
                        self.emit("CRVL", f"{symbol.lexical_level},{symbol.rel_address}")

                factor_node.add_child(Tree.TreeNode(type="Terminal", value=ident.lexeme))

        elif token.type == "abre_parentese":
            factor_node.add_child(self.match_node("abre_parentese", sync_symbols_fator))
            expr_node, expr_type = self.expressao()
            factor_type = expr_type
            factor_node.add_child(expr_node)
            factor_node.add_child(self.match_node("fecha_parentese", sync_symbols_fator))
        
        elif token.type == "not":
            factor_node.add_child(self.match_node("not", sync_symbols_fator))
            factor_child_node, factor_child_type = self.fator()
            factor_node.add_child(factor_child_node)
            
            # GERAR: Negação Lógica
            self.emit("NEGA")
            factor_type = "boolean"

        else:
            self.error(f"Fator inesperado: '{token.lexeme}'")
            self.advance()
        
        return factor_node, factor_type