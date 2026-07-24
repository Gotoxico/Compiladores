class Interpreter:
    def __init__(self, code, input_callback=None, output_callback=None):
        """
        :param code: Lista de strings contendo as instruções MEPA.
        :param input_callback: Função para solicitar entrada do usuário (padrão: input()).
        :param output_callback: Função para exibir saída (padrão: print()).
        """
        self.raw_code = code
        self.input_callback = input_callback if input_callback else self._default_input
        self.output_callback = output_callback if output_callback else print

        self.C = []             
        self.labels = {}        
        self.D = [0] * 10000    
        self.i = 0              
        self.s = -1             
        self.running = False
        self.outputs = []

        # ---- Controle de registros de ativação (um "display" por nível léxico) ----
        # display_base[nivel]    -> endereço absoluto do primeiro parâmetro do
        #                           procedimento atualmente ativo naquele nível
        # display_nparams[nivel] -> quantidade de parâmetros do procedimento
        #                           atualmente ativo naquele nível
        # display_stack[nivel]   -> pilha de (base, nparams) anteriores, usada
        #                           para restaurar o estado ao retornar de uma
        #                           chamada (necessário para chamadas aninhadas
        #                           não recursivas, ex: um procedimento chama outro)
        self.display_base = {}
        self.display_nparams = {}
        self.display_stack = {}

        self._parse_labels()

    def _resolve_address(self, level, addr):
        """Traduz um endereço (nivel, endereco_relativo) gerado pelo compilador
        para um endereço absoluto dentro do vetor D.

        Nível 0 (escopo global) é sempre endereçado de forma absoluta.
        Níveis > 0 (variáveis locais/parâmetros de procedimentos) são
        endereçados em relação à base do registro de ativação corrente
        daquele nível. Como o endereço de retorno (empilhado pelo CHPR)
        fica fisicamente entre os parâmetros e as variáveis locais, os
        endereços relativos >= nparams (variáveis locais) recebem um
        deslocamento extra de +1 para "pular" essa posição.
        """
        if level == 0:
            return addr

        base = self.display_base.get(level, 0)
        nparams = self.display_nparams.get(level, 0)

        if addr < nparams:
            return base + addr
        else:
            return base + addr + 1

    def _default_input(self, prompt="Entre com um inteiro: "):
        val = input(prompt)
        try:
            return int(val)
        except ValueError:
            return 0

    def _parse_labels(self):
        """Remove os rótulos do vetor C e mapeia seus índices exatos."""
        for line in self.raw_code:
            line = line.strip()
            if not line:
                continue

            # Se a linha contiver rótulo (ex: "L1: NADA" ou "L2: NADA")
            if ":" in line:
                parts = line.split(":", 1)
                label_name = parts[0].strip()
                instruction = parts[1].strip()
                
                # Registra a posição atual no vetor de código C
                self.labels[label_name] = len(self.C)
                if instruction:
                    self.C.append(instruction)
            else:
                self.C.append(line)

    def run(self):
        """Executa as instruções MEPA sequencialmente."""
        self.i = 0
        self.s = -1
        self.running = True
        self.outputs = []
        self.display_base = {}
        self.display_nparams = {}
        self.display_stack = {}

        while self.running and self.i < len(self.C):
            line = self.C[self.i]
            parts = line.split(maxsplit=1)
            opcode = parts[0]
            arg = parts[1] if len(parts) > 1 else None

            # ---------------- CONTROL & PROGRAMA ----------------
            if opcode == "INPP":
                self.s = -1
                self.i += 1

            elif opcode == "PARA":
                self.running = False

            elif opcode == "ENPR":
                # Entrada no procedimento: recebe "nivel,nparams".
                # Nesse ponto o CHPR já empilhou o endereço de retorno em D[s]
                # e os nparams argumentos foram empilhados logo antes dele.
                # A base do registro de ativação (endereço do 1o parâmetro)
                # fica, portanto, em s - nparams.
                level_str, nparams_str = arg.split(",")
                level = int(level_str)
                nparams = int(nparams_str)

                self.display_stack.setdefault(level, []).append(
                    (self.display_base.get(level), self.display_nparams.get(level))
                )
                self.display_base[level] = self.s - nparams
                self.display_nparams[level] = nparams
                self.i += 1

            elif opcode == "RTPR":
                # Retorno de procedimento: recebe "nivel,nparams".
                # Usa a base do registro de ativação (e não o topo da pilha,
                # que pode conter variáveis locais ainda alocadas) para achar
                # o endereço de retorno, e descarta de uma vez só parâmetros,
                # endereço de retorno e variáveis locais do procedimento.
                level_str, nparams_str = arg.split(",")
                level = int(level_str)
                nparams = int(nparams_str)

                base = self.display_base.get(level, 0)
                ret_addr = self.D[base + nparams]
                self.s = base - 1

                stack = self.display_stack.get(level, [])
                prev_base, prev_nparams = stack.pop() if stack else (None, None)
                self.display_base[level] = prev_base
                self.display_nparams[level] = prev_nparams

                self.i = ret_addr

            elif opcode == "CHPR":
                # Chamar procedimento: empilha endereço de retorno e desvia
                self.s += 1
                self.D[self.s] = self.i + 1
                if arg in self.labels:
                    self.i = self.labels[arg]
                else:
                    self.i += 1

            # ---------------- ALOCAÇÃO DE MEMÓRIA ----------------
            elif opcode == "AMEM":
                n = int(arg)
                self.s += n
                self.i += 1

            elif opcode == "DMEM":
                n = int(arg)
                self.s -= n
                self.i += 1

            # ---------------- CARGA E ARMAZENAMENTO ----------------
            elif opcode == "CRCT":
                val = int(arg)
                self.s += 1
                self.D[self.s] = val
                self.i += 1

            elif opcode == "CRVL":
                level_str, addr_str = arg.split(",")
                addr = self._resolve_address(int(level_str), int(addr_str))
                self.s += 1
                self.D[self.s] = self.D[addr]
                self.i += 1

            elif opcode == "ARMZ":
                level_str, addr_str = arg.split(",")
                addr = self._resolve_address(int(level_str), int(addr_str))
                self.D[addr] = self.D[self.s]
                self.s -= 1
                self.i += 1

            elif opcode == "CREN":
                level_str, addr_str = arg.split(",")
                addr = self._resolve_address(int(level_str), int(addr_str))
                self.s += 1
                self.D[self.s] = addr  # Empilha o próprio endereço de referência (já absoluto)
                self.i += 1

            elif opcode == "CRVI":
                level_str, addr_str = arg.split(",")
                addr = self._resolve_address(int(level_str), int(addr_str))
                ref_addr = self.D[addr]  # Obtém o endereço apontado
                self.s += 1
                self.D[self.s] = self.D[ref_addr]
                self.i += 1

            elif opcode == "ARMI":
                level_str, addr_str = arg.split(",")
                addr = self._resolve_address(int(level_str), int(addr_str))
                ref_addr = self.D[addr]  # Obtém o endereço apontado
                self.D[ref_addr] = self.D[self.s]
                self.s -= 1
                self.i += 1

            # ---------------- OPERAÇÕES ARITMÉTICAS E LÓGICAS ----------------
            elif opcode == "SOMA":
                self.D[self.s - 1] = self.D[self.s - 1] + self.D[self.s]
                self.s -= 1
                self.i += 1

            elif opcode == "SUBT":
                self.D[self.s - 1] = self.D[self.s - 1] - self.D[self.s]
                self.s -= 1
                self.i += 1

            elif opcode == "MULT":
                self.D[self.s - 1] = self.D[self.s - 1] * self.D[self.s]
                self.s -= 1
                self.i += 1

            elif opcode == "DIVI":
                if self.D[self.s] != 0:
                    self.D[self.s - 1] = self.D[self.s - 1] // self.D[self.s]
                else:
                    self.output_callback("Erro de Execução: Divisão por zero!")
                    self.running = False
                self.s -= 1
                self.i += 1

            elif opcode == "INVR":
                self.D[self.s] = -self.D[self.s]
                self.i += 1

            elif opcode == "CONJ":
                self.D[self.s - 1] = 1 if (self.D[self.s - 1] == 1 and self.D[self.s] == 1) else 0
                self.s -= 1
                self.i += 1

            elif opcode == "DISJ":
                self.D[self.s - 1] = 1 if (self.D[self.s - 1] == 1 or self.D[self.s] == 1) else 0
                self.s -= 1
                self.i += 1

            elif opcode == "NEGA":
                self.D[self.s] = 1 if self.D[self.s] == 0 else 0
                self.i += 1

            # ---------------- OPERAÇÕES RELACIONAIS ----------------
            elif opcode == "CMIG":
                self.D[self.s - 1] = 1 if self.D[self.s - 1] == self.D[self.s] else 0
                self.s -= 1
                self.i += 1

            elif opcode == "CMDG":
                self.D[self.s - 1] = 1 if self.D[self.s - 1] != self.D[self.s] else 0
                self.s -= 1
                self.i += 1

            elif opcode == "CMME":
                self.D[self.s - 1] = 1 if self.D[self.s - 1] < self.D[self.s] else 0
                self.s -= 1
                self.i += 1

            elif opcode == "CMEG":
                self.D[self.s - 1] = 1 if self.D[self.s - 1] <= self.D[self.s] else 0
                self.s -= 1
                self.i += 1

            elif opcode == "CMMA":
                self.D[self.s - 1] = 1 if self.D[self.s - 1] > self.D[self.s] else 0
                self.s -= 1
                self.i += 1

            elif opcode == "CMAG":
                self.D[self.s - 1] = 1 if self.D[self.s - 1] >= self.D[self.s] else 0
                self.s -= 1
                self.i += 1

            # ---------------- DESVIOS ----------------
            elif opcode == "DSVS":
                if arg in self.labels:
                    self.i = self.labels[arg]
                else:
                    self.i += 1

            elif opcode == "DSVF":
                cond = self.D[self.s]
                self.s -= 1
                if cond == 0:  # Se Falso
                    if arg in self.labels:
                        self.i = self.labels[arg]
                    else:
                        self.i += 1
                else:
                    self.i += 1

            elif opcode == "NADA":
                self.i += 1

            # ---------------- ENTRADA E SAÍDA ----------------
            elif opcode == "LEIT":
                val = self.input_callback()
                self.s += 1
                self.D[self.s] = val
                self.i += 1

            elif opcode == "IMPR":
                val = self.D[self.s]
                self.outputs.append(val)
                self.output_callback(str(val))
                self.s -= 1
                self.i += 1

            else:
                self.i += 1

        return self.outputs