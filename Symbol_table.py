from dataclasses import dataclass
from typing import Optional

@dataclass
class Symbol:
    """
        Classe que representa um símbolo na tabela de símbolos do compilador.
"""
    id: int
    name: Optional[str] = None
    type: Optional[str] = None
    category: Optional[str] = None
    value: Optional[str] = None
    passed_as: Optional[str] = None
    used: bool = False
    lexical_level: int = 0
    scope: Optional[str] = None
    active: bool = True
    end_rel: int = None



class SymbolTable:
    """
    Classe responsável por gerenciar a tabela de símbolos do compilador.
    Ela mantém informações sobre variáveis, procedimentos, constantes e referências,
    """
    def __init__(self):
        self.symbols = []
        self.current_level = 0
        self.scope_stack = ["global"]
        self.counter = 1
        self.end_counter = -1

        self._insert_builtins()

    def _insert_builtins(self):
        self.insert(name="read", type="procedure", category="procedimento")
        self.insert(name="write", type="procedure", category="procedimento")

        self.insert(name="true", type="boolean", category="constante", value="true")
        self.insert(name="false", type="boolean", category="constante", value="false")

    def enter_scope(self, scope_name=None):
        self.current_level += 1
        self.scope_stack.append(scope_name)

    def exit_scope(self):
        for symbol in self.symbols:
            if symbol.lexical_level == self.current_level:
                symbol.active = False

        self.current_level -= 1
        self.scope_stack.pop()

    def current_scope(self):
        return self.scope_stack[-1]

    def insert(self, name=None, type=None, category=None, value=None, passed_as=None, end_rel=None):

        if category == "variável":
            for symbol in self.symbols:
                if symbol.name == name and symbol.lexical_level == self.current_level and symbol.active:
                    return None  
            end_rel = self.end_counter
            self.end_counter += 1
        else:
            end_rel = None
                
        symbol = Symbol(id=self.counter, name=name, type=type, category=category, value=value, passed_as=passed_as, lexical_level=self.current_level, scope=self.current_scope(), end_rel=end_rel)

        self.symbols.append(symbol)
        self.counter += 1

        return symbol
    
    def lookup_current_scope(self, name):
        for symbol in reversed(self.symbols):
            if symbol.name == name and symbol.lexical_level == self.current_level and symbol.active and symbol.category != "referência":
                return symbol
        return None
    
    def lookup(self, name):
        for symbol in reversed(self.symbols):
            if symbol.name == name and symbol.active and symbol.category != "referência":
                return symbol
        return None
    
    def add_reference(self, name):
        decl = self.lookup(name)

        if not decl:
            return False

        decl.used = True

        self.insert(name=name, type=decl.type, category="referência")
        return True

    def mark_used(self, name):

        symbol = self.lookup(name)

        if symbol:
            symbol.used = True
            self.insert(name=name, type=symbol.type, category="referência")

    def print_table(self):

        print("ID | símbolo | tipo | categoria | valor | passada | usada | nível | escopo")

        for s in self.symbols:
            print(s.id, s.name, s.type, s.category, s.value, s.passed_as, s.used, s.lexical_level, s.scope)