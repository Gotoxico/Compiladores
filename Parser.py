import Tree
from Code_generation import CodeGenerator
class Parser:
    def __init__(self, tokens, sym_table, errors, code_generator, semantic_errors):
        self.tokens = tokens
        self.pos = 0
        self.sym_table = sym_table
        self.code_generator = code_generator
        self.errors = errors
        self.semantic_errors = semantic_errors

    def generate(self, label, command, arg1=None, arg2=None):
        self.code_generator.generate(label, command, arg1, arg2)

    def new_label(self):
        return self.code_generator.new_label()

    def error(self, message):
        token = self.current()
        self.errors.append({
            "message": message,
            "line": token.line if token else None,
            "col": token.col_start if token else None
        })

    def semantic_error(self, message):
        token = self.current()
        self.semantic_errors.append({
            "message": message,
            "line": token.line if token else None,
            "col": token.col_start if token else None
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
        token = self.match(token_type, sync_symbols)
        if token:
            if flag_return_token:
                return token, Tree.TreeNode(type=token.type, value=token.lexeme)
            else:
                return Tree.TreeNode(type=token.type, value=token.lexeme)
        else:
            if flag_return_token:
                return None, Tree.TreeNode('<ERROR>', f'Token do tipo {token_type} esperado, mas encontrado {token.type if token else "EOF"}')
            else:
                return Tree.TreeNode('<ERROR>', f'Token do tipo {token_type} esperado, mas encontrado {token.type if token else "EOF"}')        
            
    def fill_table(self, identifiers, type, category):
        for ident in identifiers:
            # We still need to change this error handling
            if self.sym_table.lookup_current_scope(ident.lexeme):
                error_message = f"{category.capitalize()} {ident.lexeme} já existe no escopo atual"
                self.error(error_message)

            self.sym_table.insert(name=ident.lexeme, type=type.lexeme, category=category)

    def verify_unutilized_variables(self):
        for symbol in self.sym_table.symbols:
            if symbol.lexical_level == self.sym_table.current_level and not symbol.used:
                if (symbol.category in ("variável")) and (symbol.type not in ("nome_programa")):
                    token = self.current()
                    self.semantic_errors.append({
                        "message": f"Aviso Semântico: A {symbol.category} '{symbol.name}' foi declarada, mas nunca utilizada.",
                        "line": token.line if token else None,
                        "col": token.col_start if token else None
                    })
                elif symbol.category in ("parâmetro"):
                    token = self.current()
                    self.semantic_errors.append({
                        "message": f"Aviso Semântico: O {symbol.category} '{symbol.name}' foi declarado, mas nunca utilizado.",
                        "line": token.line if token else None,
                        "col": token.col_start if token else None
                    })
    

    
    def programa(self):
        program_node = Tree.TreeNode(type="<programa>")
        program_node.add_child(self.match_node("programa", {"identificador", "ponto_virgula", "identificador_tipo", "procedimento", "begin", "ponto"}))

        name = self.match("identificador", {"ponto_virgula", "identificador_tipo", "procedimento", "begin", "ponto"})

        self.generate(label=None, command="INPP", arg1=None, arg2=None)

        if name:
            self.sym_table.insert(name=name.lexeme, type="nome_programa", category="variável")
            program_node.add_child(Tree.TreeNode(type="Terminal", value=name.lexeme))

        program_node.add_child(self.match_node("ponto_virgula", {"identificador_tipo", "procedimento", "begin", "ponto"}))

        program_node.add_child(self.bloco())

        program_node.add_child(self.match_node("ponto", {}))

        self.verify_unutilized_variables()

        self.generate(label=None, command="PARA", arg1=None, arg2=None)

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
        variable_declaration_part_node.add_child(self.declaracao_variaveis())

        while self.current() and self.current().type == "ponto_virgula":
            variable_declaration_part_node.add_child(self.match_node("ponto_virgula", {"identificador_tipo", "procedimento", "begin"}))

            if self.current() and self.current().type == "identificador_tipo":
                variable_declaration_part_node.add_child(self.declaracao_variaveis())
        return variable_declaration_part_node

    def declaracao_variaveis(self):
        variable_declaration_node = Tree.TreeNode(type="<declaracao_variaveis>")
        tipo = self.match("identificador_tipo", {"identificador", "ponto_virgula"})

        if tipo:
            variable_declaration_node.add_child(self.tipo(tipo))
        
        identifiers, variable_list_node = self.lista_identificadores()
        variable_declaration_node.add_child(variable_list_node)
        self.fill_table(identifiers, tipo, "variável")

        for ident in identifiers:
            self.generate(label=None, command="AMEM", arg1=1, arg2=None)

        return variable_declaration_node
    
    def tipo(self, tipo):
        type_node = Tree.TreeNode(type="<tipo>")
        type_node.add_child(Tree.TreeNode(type="Terminal", value=tipo.lexeme))
        return type_node

    def lista_identificadores(self ):
        variable_list_node = Tree.TreeNode(type="<lista_identificadores>")  
        ids = []
        sync_set = {"virgula", "dois_pontos", "ponto_virgula"}

        token, variable_child = self.match_node("identificador", sync_set, flag_return_token=True)

        if token: 
            ids.append(token)
        variable_list_node.add_child(variable_child)


        while self.current() and self.current().type == "virgula":
            variable_list_node.add_child(self.match_node("virgula", sync_set))
            token, variable_child = self.match_node("identificador", sync_set, 
            flag_return_token=True)
            if token:
                ids.append(token)
            variable_list_node.add_child(variable_child)

        return ids, variable_list_node
    
    

    def parte_declaracao_sub_rotinas(self):
        self.code_generator.has_procedure = True
        subroutine_declaration_part_node = Tree.TreeNode(type="<parte_declaracao_sub_rotinas>")
        subroutine_declaration_part_node.add_child(self.declaracao_procedimento())


        while self.current() and self.current().type == "ponto_virgula":
            subroutine_declaration_part_node.add_child(self.match_node("ponto_virgula", {"procedimento", "begin"}))

            if self.current() and self.current().type == "procedimento":
                subroutine_declaration_part_node.add_child(self.declaracao_procedimento())

        return subroutine_declaration_part_node


    def declaracao_procedimento(self):
        subroutine_declaration_node = Tree.TreeNode(type="<declaracao_procedimento>")
        subroutine_declaration_node.add_child(self.match_node("procedimento", {"identificador", "abre_parentese", "ponto_virgula"}))
        identificador = self.match("identificador", {"abre_parentese", "ponto_virgula"})

        proc_symbol = None
        if identificador:
            if self.sym_table.lookup_current_scope(identificador.lexeme) :
                error_message = f"Erro Semântico: Procedimento '{identificador.lexeme}' já declarado"
                self.semantic_error(error_message)
                subroutine_declaration_node.add_child(Tree.TreeNode('<ERROR>', error_message))
            else:  
                subroutine_declaration_node.add_child(Tree.TreeNode(type="Terminal", value=identificador.lexeme)) 
                proc_symbol = self.sym_table.insert(name=identificador.lexeme, type='procedure', category="procedimento")
                proc_symbol.params = []

        self.sym_table.enter_scope(identificador.lexeme)

        if self.current() and self.current().type == "abre_parentese":
            param_node, param_types = self.parametros_formais() 
            subroutine_declaration_node.add_child(param_node)
            
            if proc_symbol:
                proc_symbol.params = param_types

        subroutine_declaration_node.add_child(self.match_node("ponto_virgula", {"identificador_tipo", "procedimento", "begin"}))

        subroutine_declaration_node.add_child(self.bloco())

        self.verify_unutilized_variables()
        self.sym_table.exit_scope()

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

        passed_as = "valor"

        if self.current().type == "variavel":
            passed_as = "referência"
            formal_parameter_section_node.add_child(self.match_node("variavel", {"dois_pontos", "identificador_tipo", "ponto_virgula", "fecha_parentese"}))

        identifiers, variable_list_node = self.lista_identificadores()
        formal_parameter_section_node.add_child(variable_list_node)

        formal_parameter_section_node.add_child(self.match_node("dois_pontos", {"identificador_tipo", "ponto_virgula", "fecha_parentese"}))

        identificador_tipo, child = self.match_node("identificador_tipo", {"ponto_virgula", "fecha_parentese"}, flag_return_token=True)
        formal_parameter_section_node.add_child(child)

        self.fill_table(identifiers, identificador_tipo, "parâmetro")

        for ident in identifiers:
            symbol = self.sym_table.lookup_current_scope(ident.lexeme)
            if symbol:
                symbol.passed_as = passed_as

        types_list = [identificador_tipo.lexeme] * len(identifiers) if identificador_tipo else []
        return formal_parameter_section_node, types_list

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

        if not token:
            return 
        
        if token.type == "end":
            return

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
            self.error(f"Comando inesperado: {token.lexeme} Linha: {token.line}")
            self.advance() 
            command_node.add_child(Tree.TreeNode('<ERROR>', f"Comando inesperado: {token.lexeme} Linha: {token.line}"))
        
        return command_node

    def resto_identificador(self, ident):
        ident_rest_node = Tree.TreeNode(type="<resto_identificador>")
        token = self.current()

        if token and token.type == "abre_colchete":
            ident_rest_node.add_child(self.match_node("abre_colchete", {"fecha_colchete", "atribuicao", "abre_parentese", "fecha_parentese", "ponto_virgula", "end", "else"}))
            
            expr_node, expr_type = self.expressao()
            ident_rest_node.add_child(expr_node)

            if expr_type != "int":
                self.semantic_error("Erro Semântico: O índice do array deve ser do tipo 'int'.")

            ident_rest_node.add_child(self.match_node("fecha_colchete", {"atribuicao", "abre_parentese", "fecha_parentese", "ponto_virgula", "end", "else"}))
            token = self.current() 

        if token and token.type == "atribuicao":
            ident_type = None
            if ident:
                symbol = self.sym_table.lookup(ident.lexeme)
                if not symbol:
                    self.semantic_error(f"Erro Semântico: Identificador '{ident.lexeme}' não declarado.")
                    end_rel = None
                else:
                    self.sym_table.mark_used(ident.lexeme)
                    ident_type = symbol.type
                    end_rel = self.sym_table.lookup(ident.lexeme).end_rel 
                    



    
            ident_rest_node.add_child(self.match_node("atribuicao", {"abre_parentese", "fecha_parentese", "ponto_virgula", "end", "else"}))
            
            expr_node, expr_type = self.expressao()
            ident_rest_node.add_child(expr_node)
            
            self.generate(label=None, command="ARMZ", arg1=end_rel, arg2=None)

            if ident_type and ident_type != expr_type:
                self.semantic_error(f"Erro Semântico: Incompatibilidade de tipos na atribuição. A variável '{ident.lexeme}' é do tipo '{ident_type}', mas a expressão resulta em '{expr_type}'.")

        elif token and token.type == "abre_parentese":
            proc_symbol = None
            if ident:
                proc_symbol = self.sym_table.lookup(ident.lexeme)
                if not proc_symbol:
                    self.semantic_error(f"Erro Semântico: Procedimento '{ident.lexeme}' não declarado.")
                else:
                    self.sym_table.mark_used(ident.lexeme)

            ident_rest_node.add_child(self.match_node("abre_parentese", {"fecha_parentese", "ponto_virgula", "end", "else"}))

            # =========================================================
            # LÓGICA ESPECIAL DE GERAÇÃO DE CÓDIGO PARA READ E WRITE
            # =========================================================
            if proc_symbol and proc_symbol.name == "read":
                # Trata comandos do tipo read(v1, v2, ...)
                actual_types = []
                while self.current() and self.current().type != "fecha_parentese":
                    # O argumento do read precisa ser uma variável/identificador
                    var_token = self.current()
                    if var_token and var_token.type == "identificador":
                        var_sym = self.sym_table.lookup(var_token.lexeme)
                        if not var_sym:
                            self.semantic_error(f"Erro Semântico: Variável '{var_token.lexeme}' não declarada no read.")
                        else:
                            self.sym_table.mark_used(var_token.lexeme)
                            # 1. Gera instrução para ler da entrada padrão
                            self.generate(label=None, command="LEIT", arg1=None, arg2=None)
                            # 2. Guarda o valor lido na posição da variável
                            self.generate(label=None, command="ARMZ", arg1=var_sym.end_rel, arg2=None)
                            actual_types.append(var_sym.type)

                        # Consome o nó e o token da variável
                        _, child = self.match_node("identificador", {"virgula", "fecha_parentese"}, flag_return_token=True)
                        ident_rest_node.add_child(child)

                    # Caso haja mais variáveis separadas por vírgula
                    if self.current() and self.current().type == "virgula":
                        ident_rest_node.add_child(self.match_node("virgula", {"identificador", "fecha_parentese"}))

            elif proc_symbol and proc_symbol.name == "write":
                # Trata comandos do tipo write(e1, e2, ...)
                actual_types = []
                while self.current() and self.current().type != "fecha_parentese":
                    # 1. Avalia a expressão (deixa o valor resultante no topo da pilha)
                    expr_node, expr_type = self.expressao()
                    ident_rest_node.add_child(expr_node)
                    actual_types.append(expr_type)
                    
                    # 2. Desempilha e imprime o valor na saída
                    self.generate(label=None, command="IMPR", arg1=None, arg2=None)

                    # Caso haja mais expressões separadas por vírgula
                    if self.current() and self.current().type == "virgula":
                        ident_rest_node.add_child(self.match_node("virgula", {"operador_soma", "numero_inteiro", "identificador", "abre_parentese"}))
                
                # Descomente a linha abaixo caso queira dar quebra de linha (writeln):
                # self.generate(label=None, command="IMPE", arg1=None, arg2=None)

            else:
                # Procedimentos normais criados pelo usuário
                actual_types = []
                if self.current() and self.current().type != "fecha_parentese":
                    list_node, actual_types = self.lista_expressoes()
                    ident_rest_node.add_child(list_node)

                if proc_symbol:
                    expected_types = getattr(proc_symbol, 'params', [])
                    if len(actual_types) != len(expected_types):
                        self.semantic_error(f"Erro Semântico: O procedimento '{ident.lexeme}' esperava {len(expected_types)} parâmetros, mas recebeu {len(actual_types)}.")
                    else:
                        for i, (act_type, exp_type) in enumerate(zip(actual_types, expected_types)):
                            if act_type != exp_type:
                                self.semantic_error(f"Erro Semântico: O parâmetro {i+1} de '{ident.lexeme}' esperava '{exp_type}', mas recebeu '{act_type}'.")

            ident_rest_node.add_child(self.match_node("fecha_parentese", {"ponto_virgula", "end", "else"}))
            
        else:
            if ident:
                symbol = self.sym_table.lookup(ident.lexeme)
                if not symbol:
                    self.semantic_error(f"Erro Semântico: Identificador '{ident.lexeme}' não declarado.")
                else:
                    self.sym_table.mark_used(ident.lexeme)
                    
                    if getattr(symbol, 'category', '') == "procedimento" and symbol.name not in ("read", "write"):
                        
                        expected_params = getattr(symbol, 'params', [])
                        if len(expected_params) > 0:
                            self.semantic_error(f"Erro Semântico: O procedimento '{ident.lexeme}' esperava {len(expected_params)} parâmetros, mas nenhum foi passado.")
                            

                ident_rest_node.add_child(Tree.TreeNode(type="Terminal", value=ident.lexeme))
        
        return ident_rest_node

    def comando_condicional(self):
        sync_symbols_comando_condicional = {"operador_soma", "operador_subtracao", "operador_multiplicacao", "operador_divisao", "and", "numero_inteiro", "identificador_constante", "identificador", "abre_parentese", "fecha_parentese", "not", "or","relacao", "then", "identificador", "identificador_procedimento", "if", "while", "begin", "ponto_virgula", "end", "else"}

        conditional_command_node = Tree.TreeNode(type="<comando_condicional>")
        conditional_command_node.add_child(self.match_node("if", sync_symbols_comando_condicional))

        else_label = self.new_label()
        end_label = self.new_label()

        expr_node, expr_type = self.expressao()
        conditional_command_node.add_child(expr_node)
        
        self.generate(label=None, command="DSVF", arg1=else_label, arg2=None)

        if expr_type != "boolean":
            self.semantic_error("Erro Semântico: A condição do comando 'if' deve resultar em um tipo 'boolean'.")

        conditional_command_node.add_child(self.match_node("then", sync_symbols_comando_condicional - {"then"}))

        conditional_command_node.add_child(self.comando())

        self.generate(label=None, command="DSVS", arg1=end_label, arg2=None)
        if self.current():
            if self.current().type == "else":
                self.generate(label=else_label, command="NADA", arg1=None, arg2=None)
                conditional_command_node.add_child(self.match_node("else", sync_symbols_comando_condicional - {"then"}))
                conditional_command_node.add_child(self.comando())
            else:
                self.generate(label=else_label,command="NADA")
        self.generate(label=end_label, command="NADA", arg1=None, arg2=None)


        return conditional_command_node

    def comando_repetitivo(self):
        sync_symbols_comando_repetitivo = {"do", "operador_soma", "operador_subtracao", "operador_multiplicacao", "operador_divisao", "and", "numero_inteiro", "identificador_constante", "identificador", "abre_parentese", "fecha_parentese", "not", "or", "relacao", "identificador", "identificador_procedimento", "if", "while", "begin", "ponto_virgula", "end", "else"}
        repetitive_command_node = Tree.TreeNode(type="<comando_repetitivo>")
        repetitive_command_node.add_child(self.match_node("while", sync_symbols_comando_repetitivo))

        start_label = self.new_label()
        end_label = self.new_label()
        self.generate(label=start_label, command="NADA", arg1=None, arg2=None)

        expr_node, expr_type = self.expressao()
        repetitive_command_node.add_child(expr_node)
        self.generate(label=None, command="DSVF", arg1=end_label, arg2=None)
        
        if expr_type != "boolean":
            self.semantic_error("Erro Semântico: A condição do comando 'while' deve resultar em um tipo 'boolean'.")

        repetitive_command_node.add_child(self.match_node("do", sync_symbols_comando_repetitivo - {"do"}))
        repetitive_command_node.add_child(self.comando())
        self.generate(label=None, command="DSVS", arg1=start_label, arg2=None)
        self.generate(label=end_label, command="NADA", arg1=None, arg2=None)
        return repetitive_command_node

    def lista_expressoes(self):
        expression_list_node = Tree.TreeNode(type="<lista_expressoes>")
        expr_node, expr_type = self.expressao() 
        expression_list_node.add_child(expr_node)
        actual_types = [expr_type]

        while self.current() and self.current().type == "virgula":
            expression_list_node.add_child(self.match_node("virgula", {"operador_soma", "operador_subtracao", "operador_multiplicacao", "operador_divisao", "and", "numero_inteiro", "identificador_constante", "identificador", "abre_parentese", "fecha_parentese", "not", "or", "relacao", "ponto_virgula", "end", "else"}))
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
            expression_node.add_child(self.match_node("relacao", {"operador_soma", "operador_subtracao", "operador_multiplicacao", "operador_divisao", "and", "numero_inteiro", "identificador_constante", "identificador", "abre_parentese", "fecha_parentese", "not", "or", "ponto_virgula", "end", "else", "then", "do", "fecha_parentese", "fecha_colchete", "virgula"}))

            
            expr_right_node, type_right = self.expressao_simples()
            expression_node.add_child(expr_right_node)
            if relacao_token.lexeme =='=':
                self.generate(label=None, command="CMIG", arg1=None, arg2=None)
            elif relacao_token.lexeme == '<>':
                self.generate(label=None, command="CMDG", arg1=None, arg2=None)
            elif relacao_token.lexeme == '<':
                self.generate(label=None, command="CMME", arg1=None, arg2=None)
            elif relacao_token.lexeme == '<=':
                self.generate(label=None, command="CMEG", arg1=None, arg2=None)
            elif relacao_token.lexeme == '>':
                self.generate(label=None, command="CMMA", arg1=None, arg2=None)
            elif relacao_token.lexeme == '>=':
                self.generate(label=None, command="CMAG", arg1=None, arg2=None)

            if type_actual != type_right:
                self.semantic_error(f"Erro Semântico: Tipos incompatíveis para comparação '{relacao_token.lexeme}'.")

            type_actual = "boolean"
        
        return expression_node, type_actual

    def expressao_simples(self):
        sync_symbols_expressao_simples = {"operador_multiplicacao", "operador_divisao", "and", "numero_inteiro", "identificador_constante", "identificador", "abre_parentese", "fecha_parentese", "not", "operador_soma", "operador_subtracao", "or", "relacao", "ponto_virgula", "end", "else", "then", "do", "fecha_parentese", "fecha_colchete", "virgula"}
        # Lida com o [+|-] opcional no início (Regra 18) 
        simple_expression_node = Tree.TreeNode(type="<expressao_simples>")
        optional_sign = None

        if self.current() and self.current().type in ("operador_soma", "operador_subtracao"):
            optional_sign = self.current()
            simple_expression_node.add_child(self.match_node(self.current().type, sync_symbols_expressao_simples))
            # self.advance()

        termo_left_node, type_actual = self.termo()
        simple_expression_node.add_child(termo_left_node)

        if optional_sign and type_actual != "int":
            self.semantic_error("Erro Semântico: Sinal unário exige operando do tipo 'int'.")

        while self.current() and self.current().type in ("operador_soma", "operador_subtracao", "or"):
            op_token = self.current()
            simple_expression_node.add_child(self.match_node(op_token.type, sync_symbols_expressao_simples - {"operador_soma", "operador_subtracao", "or"}))

            termo_right_node, type_right = self.termo()
            simple_expression_node.add_child(termo_right_node)

            if op_token.type in ("operador_soma", "operador_subtracao"):
                if op_token.type == "operador_soma":
                    self.generate(label=None, command="SOMA", arg1=None, arg2=None)
                elif op_token.type == "operador_subtracao":
                    self.generate(label=None, command="SUBT", arg1=None, arg2=None)
                if type_actual != "int" or type_right != "int":
                    self.semantic_error(f"Erro Semântico: Operador '{op_token.lexeme}' exige operandos do tipo 'int'.")
                type_actual = "int"
            elif op_token.type == "or":
                self.generate(label=None, command="DISJ", arg1=None, arg2=None)
                if type_actual != "boolean" or type_right != "boolean":
                    self.semantic_error("Erro Semântico: Operador 'or' exige operandos do tipo 'boolean'.")
                type_actual = "boolean"

        return simple_expression_node, type_actual

    def termo(self):
        term_node = Tree.TreeNode(type="<termo>")
        factor_left_node, type_actual = self.fator()
        term_node.add_child(factor_left_node)

        while self.current() and self.current().type in ("operador_multiplicacao", "operador_divisao", "and"):
            op_token = self.current()
            term_node.add_child(self.match_node(op_token.type, {"numero_inteiro", "identificador_constante", "identificador", "abre_colchete", "fecha_colchete", "abre_parentese", "fecha_parentese", "not", "operador_soma", "operador_subtracao", "or", "relacao", "ponto_virgula", "end", "else", "then", "do", "fecha_parentese", "fecha_colchete","virgula"}))

            fator_right_node, type_right = self.fator()
            term_node.add_child(fator_right_node)

            if op_token.type in ("operador_multiplicacao", "operador_divisao"):
                if op_token.type == "operador_multiplicacao":
                    self.generate(label=None, command="MULT", arg1=None, arg2=None)
                elif op_token.type == "operador_divisao":
                    self.generate(label=None, command="DIVI", arg1=None, arg2=None)
                if type_actual != "int" or type_right != "int":
                    self.semantic_error(f"Erro Semântico: Operador '{op_token.lexeme}' exige operandos do tipo 'int'.")
                type_actual = "int" 
            elif op_token.type == "and":
                self.generate(label=None, command="CONJ", arg1=None, arg2=None)
                if type_actual != "boolean" or type_right != "boolean":
                    self.semantic_error("Erro Semântico: Operador 'and' exige operandos do tipo 'boolean'.")
                type_actual = "boolean"
        
        return term_node, type_actual
    
    def fator(self):
        sync_symbols_fator = {"operador_multiplicacao", "operador_divisao", "and", "operador_soma", "operador_subtracao", "or", "relacao", "ponto_virgula", "end", "else", "then", "do", "fecha_parentese", "fecha_colchete","virgula"}

        factor_node = Tree.TreeNode(type="<fator>")
        token = self.current()
        factor_type = "error"

        if not token:
            self.error("Fim de arquivo inesperado")
            return factor_node, factor_type
        
        if token.type == "numero_inteiro":
            if not self.sym_table.lookup_current_scope(token.lexeme):
                symbol = self.sym_table.insert(name=token.lexeme, type="int", category="inteiro", value=token.lexeme)

            factor_node.add_child(self.match_node("numero_inteiro", sync_symbols_fator | {"identificador_constante", "identificador", "abre_colchete", "fecha_colchete", "abre_parentese", "fecha_parentese", "not"}))
            factor_type = "int"

            self.generate(label=None, command="CRCT", arg1=int(token.lexeme), arg2=None)

        elif token.type == "identificador_constante":
            ident = self.match_node("identificador_constante", sync_symbols_fator | {"identificador", "abre_colchete", "fecha_colchete", "abre_parentese", "fecha_parentese", "not"}, flag_return_token=True)
            factor_type = "boolean" 
            factor_node.add_child(ident[1] if isinstance(ident, tuple) else ident)

            self.generate(label=None, command="CRCT", arg1=1 if ident[0].lexeme == "true" else 0, arg2=None)
        
        elif token.type == "identificador":
            ident = self.match("identificador", sync_symbols_fator | {"abre_colchete", "fecha_colchete", "abre_parentese", "fecha_parentese", "not"})

            


            if ident:
                symbol = self.sym_table.lookup(ident.lexeme)
                if not symbol:
                    self.semantic_error(f"Erro Semântico: Identificador '{ident.lexeme}' não declarado.")
                else:
                    self.sym_table.add_reference(ident.lexeme)
                    factor_type = symbol.type
                    self.generate(label=None, command="CRVL", arg1=symbol.end_rel, arg2=None)

                factor_node.add_child(Tree.TreeNode(type="Terminal", value=ident.lexeme))
            
            if self.current() and self.current().type == "abre_colchete":
                factor_node.add_child(self.match_node("abre_colchete", sync_symbols_fator | {"fecha_colchete", "abre_parentese", "fecha_parentese", "not"}))
                factor_node.add_child(self.expressao())
                factor_node.add_child(self.match_node("fecha_colchete", sync_symbols_fator | {"abre_parentese", "fecha_parentese", "not"}))

        elif token.type == "abre_parentese":
            factor_node.add_child(self.match_node("abre_parentese", sync_symbols_fator | {"fecha_parentese", "not"}))
            expr_node, expr_type = self.expressao()
            factor_type = expr_type
            factor_node.add_child(expr_node)
            factor_node.add_child(self.match_node("fecha_parentese", sync_symbols_fator | {"not"}))
        
        elif token.type == "not":
            factor_node.add_child(self.match_node("not", sync_symbols_fator))
            factor_child_node, factor_child_type = self.fator()
            factor_node.add_child(factor_child_node)
            self.generate(label=None, command="NEGA", arg1=None, arg2=None)
            
            if factor_child_type != "boolean":
                self.semantic_error("Erro Semântico: O operador 'not' exige um operando do tipo 'boolean'.")
            factor_type = "boolean"

        else:
            self.error(f"Fator inesperado: {token.lexeme} Linha: {token.line}")
            factor_node.add_child(Tree.TreeNode('<ERROR>', f"Fator inesperado: {token.lexeme} Linha: {token.line}"))
            self.advance()
        
        return factor_node, factor_type