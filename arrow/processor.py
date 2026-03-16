from .lexer import *
from .parser import *
from .prelude import *
from .scope import *
from .error import *
from . import state

# processor
class Processor():
    def __init__(self, text):
        state.lexer = Lexer(text)
        state.parser = Parser(state.lexer)
        state.prelude = Prelude(state.parser)
        state.prelude.register_builtins()
        self.parser = state.parser
        self.GLOBAL: Scope = Scope()

    
    def run(self):
        while True:
            ast = self.parser.parse()
            if len(ast) == 0: return
            
            index = 0
            while index < len(ast):
                # print(ast[index].to_string())
                self.GLOBAL.proc(ast[index])
                index += 1