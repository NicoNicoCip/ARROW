from .lexer import *
from .token import *
from .nodes import *
from .error import *
from typing import Callable

class Parser():
    def __init__(self, lexer: Lexer):
        self.definitions = {}
        self.lexer = lexer
        self.prec_0 = (TOK.NUM, TOK.STR, TOK.ORD)
        self.prec_1 = (TOK.OR,)
        self.prec_2 = (TOK.AND,)
        self.prec_3 = (TOK.LT, TOK.GT, TOK.LTE, TOK.GTE, TOK.EQ, TOK.NEQ, TOK.IN)
        self.prec_4 = (TOK.BIT_OR,)
        self.prec_5 = (TOK.BIT_AND,)
        self.prec_6 = (TOK.BIT_SH_L, TOK.BIT_SH_R)
        self.prec_7 = (TOK.PLUS, TOK.MINUS)
        self.prec_8 = (TOK.MUL, TOK.DIV, TOK.MOD)
        self.prec_9 = (TOK.POW,)
        self.prec_10 = (TOK.DOT,)
        
        self.all_ops = (
            self.prec_1 + self.prec_2 + self.prec_3 + self.prec_4 +
            self.prec_5 + self.prec_6 + self.prec_7 + self.prec_8 +
            self.prec_9 + self.prec_10
        )
        
        self.right_assoc = (TOK.POW,)
        
        self.unary_ops = self.prec_7 + (TOK.NOT, TOK.BIT_NOT)
        
        self.compound_assign = (
            TOK.PLUS_EQ, TOK.MINUS_EQ, TOK.MUL_EQ, TOK.DIV_EQ,
            TOK.MOD_EQ, TOK.POW_EQ, TOK.DOT_EQ
        )
    
    def add_definition(self, name: str, handler: Callable[[Token, Parser], NodeDeclare]):
        self.definitions[name] = handler

    def get_prec(self, other):
        if other in self.prec_0: return 0
        elif other in self.prec_1: return 1
        elif other in self.prec_2: return 2
        elif other in self.prec_3: return 3
        elif other in self.prec_4: return 4
        elif other in self.prec_5: return 5
        elif other in self.prec_6: return 6
        elif other in self.prec_7: return 7
        elif other in self.prec_8: return 8
        elif other in self.prec_9: return 9
        elif other in self.prec_10: return 10
        else: return -1
    
    def parse(self):
        output = []
        operands = []
        
        token: Token = self.lexer.read_token()
        while token.token_type == TOK.EOL:
            token = self.lexer.read_token()
        last: Token = None
        depth = 0
        while token.token_type != TOK.EOF and (token.token_type != TOK.EOL or depth > 0):
            if token.token_type == TOK.EOL and depth > 0:
                last = token
                token = self.lexer.read_token()
                continue
            
            # unaries
            if ((last == None
                or last.token_type in self.all_ops 
                or last.token_type == TOK.PARA_L
                or last.token_type == TOK.BRACK_L
                or last.token_type == TOK.COMMA
            ) and token.token_type in self.unary_ops):
                op = token
                token = self.lexer.read_token()
                if token.token_type not in self.prec_0:
                    Error("In an unary expression the next token must be a number or variable.", ERR.NOT_VARIABLE)
                
                left = Node(Token("0", TOK.NUM))
                right = Node(token)
                output.append(NodeGroup(op, left, right))
            
            # numbers
            elif token.token_type == TOK.NUM:
                output.append(Node(token))
            
            # strings
            elif token.token_type == TOK.STR:
                output.append(Node(token))
            
            # definitions, function, var reasignment, or var
            elif token.token_type == TOK.ORD:
                if token.token_word in self.definitions:
                    handler = self.definitions[token.token_word]
                    result = handler(token, self)
                    output.append(result)
                    break
                elif self.lexer.peek_token().token_type == TOK.PARA_L:
                    operands.append(Node(token))
                elif self.lexer.peek_token().token_type == TOK.BRACK_L:
                    operands.append(Node(token))
                elif self.lexer.peek_token().token_type == TOK.EQUALS:
                    var = Node(token)
                    self.lexer.read_token() # consume =
                    new_value = self.parse()[0]
                    output.append(NodeDeclare(Token("set", TOK.EQUALS), token, [new_value]))
                    break
                elif self.lexer.peek_token().token_type in self.compound_assign:
                    op_token = self.lexer.read_token()
                    new_value =  self.parse()[0]
                    output.append(NodeDeclare(op_token, token, [new_value]))
                    break
                else:
                    output.append(Node(token))
            
            # functions
            elif token.token_type == TOK.FUN:
                operands.append(Node(token))
                
            # functions
            elif token.token_type == TOK.DEF:
                operands.append(Node(token))
            
            # operators
            elif token.token_type in self.all_ops:
                while (len(operands) > 0 and ((
                    token.token_type in self.right_assoc
                    and self.get_prec(operands[-1].token.token_type) > self.get_prec(token.token_type)
                    ) or (
                    token.token_type not in self.right_assoc
                    and self.get_prec(operands[-1].token.token_type) >= self.get_prec(token.token_type)
                ))):
                    op = operands.pop()
                    right = output.pop()
                    left = output.pop()
                    output.append(NodeGroup(op.token, left, right))
                
                operands.append(Node(token))
            
            # comma
            elif token.token_type == TOK.COMMA:
                while len(operands) > 0 and operands[-1].token.token_type not in (TOK.BRACE_L, TOK.BRACK_L, TOK.PARA_L):
                    op = operands.pop()
                    right = output.pop()
                    left = output.pop()
                    output.append(NodeGroup(op.token, left, right))
                output.append(Node(token))  # comma marker
            
            # colon
            elif token.token_type == TOK.COLON:
                while len(operands) > 0 and operands[-1].token.token_type not in (TOK.BRACE_L, TOK.BRACK_L, TOK.PARA_L):
                    op = operands.pop()
                    right = output.pop()
                    left = output.pop()
                    output.append(NodeGroup(op.token, left, right))
                output.append(Node(token))
            
            # left paranthesis
            elif token.token_type == TOK.PARA_L:
                depth += 1
                operands.append(Node(token))
            
            # left bracket
            elif token.token_type == TOK.BRACK_L:
                depth += 1
                operands.append(Node(token))
            
            # left brace    
            elif token.token_type == TOK.BRACE_L:
                depth += 1
                operands.append(Node(token))
            
            # right parenthesis
            elif token.token_type == TOK.PARA_R:
                depth -= 1
                while len(operands) > 0 and operands[-1].token.token_type != TOK.PARA_L:
                    op = operands.pop()
                    right = output.pop()
                    left = output.pop()
                    output.append(NodeGroup(op.token, left, right))
                
                if len(operands) == 0:
                    Error("Opening parenthesis not found.", ERR.MISMATCHED_PARENTHESIS)
                
                operands.pop() # (
                
                if len(operands) > 0 and operands[-1].token.token_type == TOK.ORD:
                    fun = operands.pop()
                    arguments = []
                    if len(output) > 0:
                        current_arg = output.pop()
                        arguments.append(current_arg)

                        while (len(output) > 0 
                            and isinstance(output[-1], Node) 
                            and output[-1].token.token_type == TOK.COMMA
                        ):
                            output.pop()
                            arguments.append(output.pop())

                        arguments.reverse()
                    output.append(NodeCall(fun.token, arguments))
                else:
                    has_commas = any(isinstance(o, Node) and o.token.token_type == TOK.COMMA for o in output)
                    if has_commas:
                        items = []
                        current_item = output.pop()
                        items.append(current_item)
                        
                        while (len(output) > 0 
                               and isinstance(output[-1], Node) 
                               and output[-1].token.token_type == TOK.COMMA
                            ):
                            output.pop()
                            items.append(output.pop())
                        
                        items.reverse()
                        output.append(NodeTuple(Token("tuple", TOK.PARA_L), items))
            
            # right bracket
            elif token.token_type == TOK.BRACK_R:
                depth -= 1
                while len(operands) > 0 and operands[-1].token.token_type != TOK.BRACK_L:
                    op = operands.pop()
                    right = output.pop()
                    left = output.pop()
                    output.append(NodeGroup(op.token, left, right))
                    
                if len(operands) == 0:
                    Error("Opening bracket not found.", ERR.MISMATCHED_PARENTHESIS)
                    
                operands.pop()
                
                if len(operands) > 0 and operands[-1].token.token_type == TOK.ORD:
                    arr = operands.pop()
                    index_node = output.pop()
                    output.append(NodeIndex(arr.token, index_node))
                else:
                    items = []
                    current_item = output.pop()
                    items.append(current_item)
                    
                    while (len(output) > 0 
                        and isinstance(output[-1], Node) 
                        and output[-1].token.token_type == TOK.COMMA
                    ):
                        output.pop()
                        items.append(output.pop())
                    
                    items.reverse()
                    output.append(NodeArray(Token("array", TOK.BRACK_L), items))
            
            # right brace
            elif token.token_type == TOK.BRACE_R:
                depth -= 1
                while len(operands) > 0 and operands[-1].token.token_type != TOK.BRACE_L:
                    op = operands.pop()
                    right = output.pop()
                    left = output.pop()
                    output.append(NodeGroup(op.token, left, right))
                    
                if len(operands) == 0:
                    Error("Opening brace not found.", ERR.MISMATCHED_PARENTHESIS)
                    
                operands.pop()
                
                keys = []
                values = []
                
                while len(output) > 0:
                    value = output.pop()
                    if len(output) == 0:
                        output.append(value)
                        break
                    
                    maybe_colon = output[-1]
                    if isinstance(maybe_colon, Node) and maybe_colon.token.token_type == TOK.COLON:
                        output.pop()
                        key = output.pop()
                        keys.append(key)
                        values.append(value)
                        
                        if (len(output) > 0 
                            and isinstance(output[-1], Node) 
                            and output[-1].token.token_type == TOK.COMMA
                        ):
                            output.pop()
                    else:
                        output.append(value)
                        break
                
                keys.reverse()
                values.reverse()
                output.append(NodeDict(Token("dict", TOK.BRACE_L), keys, values))
                
            # add whats needed
            last = token
            token = self.lexer.read_token()
        
        while len(operands) > 0:
            if operands[-1].token.token_type == TOK.PARA_L:
                Error("Parenthesis is never closed.", ERR.MISMATCHED_PARENTHESIS)
            
            op = operands.pop()
            right = output.pop()
            left = output.pop()
            output.append(NodeGroup(op.token, left, right))
        
        return output