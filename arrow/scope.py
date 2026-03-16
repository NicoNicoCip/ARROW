from .lexer import *
from .parser import *
from .nodes import *
from .token import *
from .error import *
from . import state

class Scope():
    def __init__(self, parent = None):
        self.nodes = {}
        self.parent = parent
        self.children = []
        
    def evaluate(self, node: Node | NodeGroup):
        if isinstance(node, NodeCall):
            return state.prelude.fun_call_proc(self, node)
        
        if node.token.token_type not in (
            TOK.PLUS, TOK.MINUS, TOK.MUL, TOK.DIV, TOK.POW, TOK.MOD,
            TOK.LT, TOK.GT, TOK.LTE, TOK.GTE, TOK.EQ, TOK.NEQ,
            TOK.AND, TOK.OR, TOK.NOT,
            TOK.BIT_AND, TOK.BIT_OR, TOK.BIT_NOT, TOK.BIT_SH_L, TOK.BIT_SH_R, TOK.DOT
        ):
            if node.token.token_type == TOK.NUM:
                word = node.token.token_word
                if isinstance(word, str) and '.' in word:   return float(node.token.token_word)
                return int(node.token.token_word)
            
            if node.token.token_type == TOK.STR:
                word = node.token.token_word
                if isinstance(word, str) and len(word) >= 2 and word[0] == '"' and word[-1] == '"':
                    word = word[1:-1]  # strip quotes
                    result = ''
                    i = 0
                    while i < len(word):
                        if word[i] == '\\' and i + 1 < len(word) and word[i + 1] == '(':
                            # interpolation
                            i += 2  # \(
                            depth = 1
                            expr = ''
                            
                            while i < len(word) and depth > 0:
                                if word[i] == '(':   depth += 1
                                elif word[i] == ')': depth -= 1
                                if depth > 0:
                                    expr += word[i]
                                i += 1
                            
                            # evaluate
                            mini_lex = Lexer(expr)
                            mini_parser = Parser(mini_lex)
                            
                            for key, handler in state.prelude.parser.definitions.items():
                                mini_parser.add_definition(key, handler)
                            
                            ast = mini_parser.parse()
                            value = self.evaluate(ast[0])
                            result += str(value)
                        else:
                            result += word[i]
                            i += 1
                    result = result.encode().decode('unicode_escape')
                    return result
                elif isinstance(word, str) and len(word) >= 2 and word[0] == "\\" and word[-1] == '"':
                    return word[2:-1]   # strip \ and ""
                return word
            
            if node.token.token_type == TOK.ORD:
                name = node.token.token_word
                scope = self
                while scope is not None:
                    if name in scope.nodes: return self.evaluate(scope.nodes[name])
                    scope = scope.parent
                Error(f"Variable '{node.token.token_word}' is not defined.", ERR.NOT_VARIABLE)
        
        left = self.evaluate(node.left_node)
        right = self.evaluate(node.right_node)
        
        if node.token.token_type == TOK.PLUS:           return left + right
        elif node.token.token_type == TOK.MINUS:        return left - right
        elif node.token.token_type == TOK.MUL:          return left * right
        elif node.token.token_type == TOK.DIV:          return left / right
        elif node.token.token_type == TOK.POW:          return left ** right
        elif node.token.token_type == TOK.MOD:          return left % right
        elif node.token.token_type == TOK.LT:           return left < right
        elif node.token.token_type == TOK.GT:           return left > right
        elif node.token.token_type == TOK.LTE:          return left <= right
        elif node.token.token_type == TOK.GTE:          return left >= right
        elif node.token.token_type == TOK.EQ:           return left == right
        elif node.token.token_type == TOK.NEQ:          return left != right
        elif node.token.token_type == TOK.AND:          return left and right
        elif node.token.token_type == TOK.OR:           return left or right
        elif node.token.token_type == TOK.BIT_AND:      return left & right
        elif node.token.token_type == TOK.BIT_OR:       return left | right
        elif node.token.token_type == TOK.BIT_SH_L:     return left << right
        elif node.token.token_type == TOK.BIT_SH_R:     return left >> right
        
    def proc(self, node: Node | NodeGroup | NodeDeclare):
        # Node calls
        if isinstance(node, NodeCall):
            return state.prelude.fun_call_proc(self, node)
        
        # declarations
        elif node.token.token_type == TOK.ORD:
            process = state.prelude.processes.get(node.token.token_word)
            if process == None: Error(f"Definition {node.token.token_word} does not exist.", ERR.NOT_STATEMENT)
            return process(self, node)
            
        # assignment
        elif node.token.token_type == TOK.EQUALS:
            to_set = self.evaluate(node.args[0])
            name = node.name.token_word
            scope = self
            
            while scope is not None:
                if name in scope.nodes:
                    scope.nodes[name] = Node(Token(to_set, TOK.NUM))
                    return
                scope = scope.parent
            
            Error(f"Variable '{name}' is not defined.", ERR.NOT_VARIABLE)
            
        # compound assignment
        elif node.token.token_type in (
            TOK.PLUS_EQ, TOK.MINUS_EQ, TOK.MUL_EQ, TOK.DIV_EQ, 
            TOK.MOD_EQ, TOK.POW_EQ, TOK.DOT_EQ
        ):
            right_val = self.evaluate(node.args[0])
            name = node.name.token_word
            scope = self
            
            while scope is not None:
                if name in scope.nodes:
                    left_val = self.evaluate(scope.nodes[name])
                    result = 0
                    if node.token.token_type == TOK.PLUS_EQ:    result = left_val + right_val
                    elif node.token.token_type == TOK.MINUS_EQ: result = left_val - right_val
                    elif node.token.token_type == TOK.MUL_EQ:   result = left_val * right_val
                    elif node.token.token_type == TOK.DIV_EQ:   result = left_val / right_val
                    elif node.token.token_type == TOK.MOD_EQ:   result = left_val % right_val
                    elif node.token.token_type == TOK.POW_EQ:   result = left_val ** right_val
                    elif node.token.token_type == TOK.DOT_EQ:   result = left_val.right_val # TODO: right now crashes. 
                    scope.nodes[name] = Node(Token(result, TOK.NUM))
                    return
                scope = scope.parent
                
            Error(f"Variable '{name}' is not defined.", ERR.NOT_VARIABLE)
        
        # number nodes with nothing else
        elif node.token.token_type == TOK.NUM:
            print(self.evaluate(node))
