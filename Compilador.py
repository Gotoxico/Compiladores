import Lexer, Symbol_table, Parser

class Compilador:
    def __init__(self):
        self.lexer = Lexer.lexer()
        self.sym_table = Symbol_table.SymbolTable()
        self.tokens = []
        self.pos = 0
        self.errors = []
        self.semantic_errors = []


    def compile(self, source_code):

        if not self.tokens:
            self.tokens = list(self.lexer.analise(source_code)) # Source of wrong lines on error messages
        #self.tokens = list(self.lexer.analise(source_code)) # Source of wrong lines on error messages

        parser = Parser.Parser(self.tokens, self.sym_table, self.errors, self.semantic_errors)
        
        TreeNode = parser.programa()

        return self.sym_table, self.errors, self.semantic_errors, TreeNode, parser.code