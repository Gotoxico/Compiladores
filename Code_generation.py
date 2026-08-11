class Instruction:
    def __init__(self, label, command, arg1=None, arg2=None):
        self.label = label
        self.command = command
        self.arg1 = arg1
        self.arg2 = arg2

class CodeGenerator:
    def __init__(self):
        self.instructions = []
        self.label_counter = 1
        self.var_offset = 0
        self.has_procedure = False

    def generate(self, label, command, arg1=None, arg2=None):
        instruction = Instruction(label, command, arg1, arg2)
        self.instructions.append(instruction)

    def new_label(self):
        label = f"L{self.label_counter}"
        self.label_counter += 1
        return label