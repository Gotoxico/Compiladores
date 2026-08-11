import Lexer, Symbol_table, Parser
from Code_generation import CodeGenerator

class Compilador:
    def __init__(self):
        self.lexer = Lexer.lexer()
        self.sym_table = Symbol_table.SymbolTable()
        self.tokens = []
        self.pos = 0
        self.errors = []
        self.semantic_errors = []


    def compile(self, source_code):
        #self.tokens = list(self.lexer.analise(source_code)) # Source of wrong lines on error messages
        code_generator = CodeGenerator()
        parser = Parser.Parser(self.tokens, self.sym_table, self.errors, code_generator, self.semantic_errors)
        
        TreeNode = parser.programa()

        if code_generator.has_procedure:
            code_generator.instructions.clear()
            code_generator.generate(None, "Code not generated because procedures are present in the source program.")
            return self.sym_table, self.errors, self.semantic_errors, TreeNode, code_generator

        if self.errors or self.semantic_errors:
            code_generator.instructions.clear()
            code_generator.generate(None, "Code not generated due to errors in the source program.")
            return self.sym_table, self.errors, self.semantic_errors, TreeNode, code_generator

        for instruction in code_generator.instructions:
            print(f"{instruction.label}: {instruction.command} {instruction.arg1} {instruction.arg2}")
            
        return self.sym_table, self.errors, self.semantic_errors, TreeNode, code_generator