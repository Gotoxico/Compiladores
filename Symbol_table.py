from dataclasses import dataclass
from typing import Optional

@dataclass
class Symbol:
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
    rel_address: Optional[int] = None


class SymbolTable:
    def __init__(self):
        self.symbols = []
        self.current_level = 0
        self.scope_stack = ["global"]
        self.counter = 1
        
        # Pilha de contadores de endereço relativo para cada nível de escopo
        self.address_stack = [0]
        self._insert_builtins()

    def _insert_builtins(self):
        self.insert(name="read", type="procedure", category="procedimento")
        self.insert(name="write", type="procedure", category="procedimento")
        self.insert(name="true", type="boolean", category="constante", value="true")
        self.insert(name="false", type="boolean", category="constante", value="false")

    def enter_scope(self, scope_name=None):
        self.current_level += 1
        self.scope_stack.append(scope_name)
        # O novo escopo inicia o contador em 0
        self.address_stack.append(0)

    def exit_scope(self):
        for symbol in self.symbols:
            if symbol.lexical_level == self.current_level:
                symbol.active = False

        self.current_level -= 1
        self.scope_stack.pop()
        self.address_stack.pop()

    def current_scope(self):
        return self.scope_stack[-1]

    def get_current_scope_vars_count(self):
        """Retorna quantas variáveis/parâmetros foram alocados no escopo atual."""
        return self.address_stack[-1] if self.address_stack else 0

    def insert(self, name=None, type=None, category=None, value=None, passed_as=None, rel_address=None):
        if category in ("variável", "parâmetro") and rel_address is None:
            # Pega o próximo endereço disponível DENTRO do escopo atual
            rel_address = self.address_stack[-1]
            self.address_stack[-1] += 1

        symbol = Symbol(
            id=self.counter,
            name=name,
            type=type,
            category=category,
            value=value,
            passed_as=passed_as,
            lexical_level=self.current_level,
            scope=self.current_scope(),
            rel_address=rel_address
        )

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
        self.insert(name=name, type=decl.type, category="referência", rel_address=decl.rel_address)
        return True

    def mark_used(self, name):
        symbol = self.lookup(name)
        if symbol:
            symbol.used = True
            self.insert(name=name, type=symbol.type, category="referência", rel_address=symbol.rel_address)