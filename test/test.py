from lexer import Lexer
from token import Token, TOK
from processor import Processor

code = '3.6 + var_name <= 10'
lex = Lexer(code)
print(repr(lex.text))