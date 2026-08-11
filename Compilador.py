import Lexer, Symbol_table, Parser
from Code_generation import CodeGenerator

class Compilador:
    """
    Classe principal do compilador, responsável por coordenar as etapas de análise léxica, análise sintática, geração de código e gerenciamento da tabela de símbolos.
    """
    def __init__(self):
        self.lexer = Lexer.lexer()
        self.sym_table = Symbol_table.SymbolTable()
        self.tokens = []
        self.pos = 0
        self.errors = []
        self.semantic_errors = []


    def compile(self, source_code):
        code_generator = CodeGenerator()
        parser = Parser.Parser(self.tokens, self.sym_table, self.errors, code_generator, self.semantic_errors)
        
        TreeNode = parser.programa()

        if code_generator.has_procedure:
            code_generator.instructions.clear()
            code_generator.generate(None, "Código não gerado devido a presença de procedimentos no programa LALG.")
            return self.sym_table, self.errors, self.semantic_errors, TreeNode, code_generator

        if self.errors or self.semantic_errors:
            code_generator.instructions.clear()
            code_generator.generate(None, "Código não gerado devido a erros léxicos, sintáticos ou semânticos.")
            return self.sym_table, self.errors, self.semantic_errors, TreeNode, code_generator

        for instruction in code_generator.instructions:
            print(f"{instruction.label}: {instruction.command} {instruction.arg1} {instruction.arg2}")

        return self.sym_table, self.errors, self.semantic_errors, TreeNode, code_generator