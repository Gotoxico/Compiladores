class Interpreter:
    def __init__(self, instructions, input_callback=None, output_callback=None):
        self.C = instructions
        self.D = []
        self.i = 0
        self.labels_map = {}

        self.input_callback = input_callback or self.default_input
        self.output_callback = output_callback or self.default_output

    def default_input(self):
        val = input("Digite o valor da entrada: ")
        return int(val)

    def default_output(self, text):
        print(text)

    def build_label_map(self):
        self.labels_map.clear()
        for index, instruction in enumerate(self.C):
            if instruction.label:
                self.labels_map[instruction.label] = index

    def run(self):
        self.build_label_map()
        self.D.clear()
        self.i = 0

        # Prevenção contra travamento por loop infinito
        max_instructions = 100000 
        executed_count = 0

        while self.i < len(self.C):
            executed_count += 1
            if executed_count > max_instructions:
                raise RuntimeError("Limite de execução excedido (Possível loop infinito no programa LALG).")

            inst = self.C[self.i]
            command = inst.command

            if command == "INPP":
                self.D.clear()
                self.i += 1

            elif command == "PARA":
                self.output_callback("\n[Execução finalizada com sucesso]")
                break  # CRÍTICO: Encerra o loop do interpretador

            elif command == "NADA":
                self.i += 1

            elif command in ("AMEM", "AMEN"):
                qtd = int(inst.arg1) if inst.arg1 is not None else 0
                for _ in range(qtd):
                    self.D.append(0)
                self.i += 1

            elif command == "CRCT":
                self.D.append(int(inst.arg1))
                self.i += 1

            elif command == "CRVL":
                end_rel = int(inst.arg1)
                if end_rel < len(self.D):
                    self.D.append(self.D[end_rel])
                else:
                    self.D.append(0)
                self.i += 1

            elif command == "ARMZ":
                end_rel = int(inst.arg1)
                val = self.D.pop() if self.D else 0
                # Garante que o vetor D tenha tamanho suficiente para a variável
                while len(self.D) <= end_rel:
                    self.D.append(0)
                self.D[end_rel] = val
                self.i += 1

            elif command == "SOMA":
                b = self.D.pop() if self.D else 0
                a = self.D.pop() if self.D else 0
                self.D.append(a + b)
                self.i += 1

            elif command == "SUBT":
                b = self.D.pop() if self.D else 0
                a = self.D.pop() if self.D else 0
                self.D.append(a - b)
                self.i += 1

            elif command == "MULT":
                b = self.D.pop() if self.D else 0
                a = self.D.pop() if self.D else 0
                self.D.append(a * b)
                self.i += 1

            elif command == "DIVI":
                b = self.D.pop() if self.D else 0
                a = self.D.pop() if self.D else 0
                if b == 0:
                    raise ZeroDivisionError("Erro MEPA: Divisão por zero.")
                self.D.append(a // b)
                self.i += 1

            elif command == "INVR":
                a = self.D.pop() if self.D else 0
                self.D.append(-a)
                self.i += 1

            elif command == "CONJ":
                b = self.D.pop() if self.D else 0
                a = self.D.pop() if self.D else 0
                self.D.append(1 if (a == 1 and b == 1) else 0)
                self.i += 1

            elif command == "DISJ":
                b = self.D.pop() if self.D else 0
                a = self.D.pop() if self.D else 0
                self.D.append(1 if (a == 1 or b == 1) else 0)
                self.i += 1

            elif command == "NEGA":
                a = self.D.pop() if self.D else 0
                self.D.append(0 if a == 1 else 1)
                self.i += 1

            elif command == "CMIG":
                b = self.D.pop() if self.D else 0
                a = self.D.pop() if self.D else 0
                self.D.append(1 if a == b else 0)
                self.i += 1

            elif command == "CMDG":
                b = self.D.pop() if self.D else 0
                a = self.D.pop() if self.D else 0
                self.D.append(1 if a != b else 0)
                self.i += 1

            elif command == "CMEG":
                b = self.D.pop() if self.D else 0
                a = self.D.pop() if self.D else 0
                self.D.append(1 if a <= b else 0)
                self.i += 1

            elif command == "CMME":
                b = self.D.pop() if self.D else 0
                a = self.D.pop() if self.D else 0
                self.D.append(1 if a < b else 0)
                self.i += 1

            elif command == "CMMA":
                b = self.D.pop() if self.D else 0
                a = self.D.pop() if self.D else 0
                self.D.append(1 if a > b else 0)
                self.i += 1

            elif command == "CMAG":
                b = self.D.pop() if self.D else 0
                a = self.D.pop() if self.D else 0
                self.D.append(1 if a >= b else 0)
                self.i += 1

            elif command == "DSVS":
                target_label = str(inst.arg1)
                if target_label in self.labels_map:
                    self.i = self.labels_map[target_label]
                else:
                    self.i += 1

            elif command == "DSVF":
                target_label = str(inst.arg1)
                condition = self.D.pop() if self.D else 0
                # Desvia se a condição for Falsa (0)[cite: 8]
                if condition == 0 and target_label in self.labels_map:
                    self.i = self.labels_map[target_label]
                else:
                    self.i += 1 # CRÍTICO: Avança para a próxima instrução se for Verdadeiro[cite: 8]

            elif command == "LEIT":
                input_value = self.input_callback()
                self.D.append(input_value)
                self.i += 1

            elif command == "IMPR":
                output_value = self.D.pop() if self.D else 0
                self.output_callback(output_value)
                self.i += 1

            elif command == "IMPE":
                self.output_callback("")
                self.i += 1

            else:
                self.i += 1