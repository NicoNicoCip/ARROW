from .token import *
from .parser import *
from .nodes import *
from .error import *
from .scope import *

class Prelude():
    def __init__(self, parser):
        self.processes = {}
        self.parser = parser
    
    def add_process(self, name: str, process):
        self.processes[name] = process
    
    
    def register_builtins(self):
        self.parser.add_definition("num", self.num_handler)
        self.parser.add_definition("str", self.str_handler)
        self.parser.add_definition("ret", self.ret_handler)
        self.parser.add_definition("fun", self.fun_handler)
        self.parser.add_definition("def", self.def_handler)
        
        def_keys = list(self.parser.definitions.keys())
        self.add_process(def_keys[0], self.num_proc)
        self.add_process(def_keys[1], self.str_proc)
        self.add_process(def_keys[2], self.ret_proc)
        self.add_process(def_keys[3], self.fun_proc)
        self.add_process(def_keys[4], self.def_proc)

    # handlers 
    def num_handler(self, token, parser):
        name = parser.lexer.read_token() # name
        eq = parser.lexer.read_token()   # =
        value = parser.parse()           # VAR
        return NodeDeclare(token, name, value) # num name = value

    def str_handler(self, token, parser):
        name = parser.lexer.read_token() # name
        eq = parser.lexer.read_token()   # =
        value = parser.parse()           # VAR
        return NodeDeclare(token, name, value) # num name = value

    def ret_handler(self, token, parser):
        value = parser.parse() # ANY
        return NodeDeclare(token, None, value) # ret value

    def fun_handler(self, token: Token, parser: Parser):
        name = parser.lexer.read_token() # name
        parser.lexer.read_token()        # (
        parameters = []
        current = None
        def_keys = list(parser.definitions.keys())
        
        while True:
            current = parser.lexer.read_token() # ) or TYPE
            
            if current.token_type == TOK.PARA_R:
                break
            
            if current.token_word not in def_keys:
                Error(f"Expected variable type in function definition, got {current.token_type}.", ERR.NOT_VARIABLE)
            
            parameters.append(current) # TYPE
            
            if parser.lexer.peek_token().token_type == TOK.COMMA: 
                Error(f"Expected variabe name, got comma.", ERR.NOT_VARIABLE)
            
            parameters.append(parser.lexer.read_token()) # VAR
                
            if parser.lexer.peek_token().token_type == TOK.COMMA:
                parser.lexer.read_token()
            
            elif parser.lexer.peek_token().token_type != TOK.PARA_R:
                Error(f"Expected comma or parenthesis.", ERR.MISMATCHED_PARENTHESIS)

        current = parser.lexer.read_token() # do
        if current.token_word != "do":
            Error(f"Expected word 'do' at the end of the function head, after parenthesis", ERR.MISMATCHED_PARENTHESIS)
        
        lines = []
        line = None
        while parser.lexer.peek_token().token_word != "end":
            line = parser.parse()
            lines.append(line)
        
        parser.lexer.read_token() # end
        
        return NodeFunDef(token, name, parameters, lines) # fun name (parameters) do lines end
    
    def def_handler(self, token, parser):
        pass

    # processes
    def num_proc(self, scope, node):
        to_set = scope.evaluate(node.args[0])
        scope.nodes[node.name.token_word] = Node(Token(to_set, TOK.NUM))
        
    def str_proc(self, scope, node):
        to_set = scope.evaluate(node.args[0])
        scope.nodes[node.name.token_word] = Node(Token(to_set, TOK.STR))
        
    def ret_proc(self, scope, node):
        to_return = None
        if len(node.args) != 0:
            to_return = scope.evaluate(node.args[0])
        
        if scope.parent == None:
            print('' if to_return == None else to_return)
            return
        
        return to_return

    def fun_proc(self, scope, node):
        scope.nodes[node.name.token_word] = node
        
    def fun_call_proc(self, scope: Scope, node: NodeCall):
        to_run = None
        name = node.token.token_word
        scope_lookup = scope
        while scope_lookup is not None:
            if name in scope_lookup.nodes:
                to_run = scope_lookup.nodes[name]
                break
            scope_lookup = scope_lookup.parent
            
        if to_run is None:
            Error(f"{node.token.token_word} does not exist.", ERR.NOT_VARIABLE)
        
        if not isinstance(to_run, NodeFunDef):
            Error(f"Variable {to_run} declared as function, that is not defined in the scope.", ERR.NOT_STATEMENT)
        
        fun_scope = Scope(scope)
        for ind, a in enumerate(node.args):
            type_name = to_run.args[ind * 2].token_word
            param_name = to_run.args[ind * 2 + 1]
            value = scope.evaluate(a)
            
            if isinstance(value, (int, float)):   tok_type = TOK.NUM
            elif isinstance(value, str):          tok_type = TOK.STR
            else:
                Error(f"Unknown value type for parameter '{param_name.token_word}'.", ERR.NOT_VARIABLE)
            
            fake_node = NodeDeclare(
                to_run.args[ind * 2],
                param_name,
                [Node(Token(value, tok_type))]
            )
            
            process = self.processes.get(type_name)
            process(fun_scope, fake_node)


            
        for line in to_run.body:
            for statement in line:
                result = fun_scope.proc(statement)
                if result is not None:
                    return result
                
    def def_proc():
        pass
    
    def def_call_proc():
        pass
