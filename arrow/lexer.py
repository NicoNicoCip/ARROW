from .error import *
from .token import *
from .state import *
from typing import Callable

class Lexer():        
    def add_lexem(self, lexem_sot: Callable[[str], bool], token: TOK):
        result = lexem_sot("test")
        
        if not isinstance(result, bool):
            Error("Lexem source of truth must return a bool.", ERR.NOT_BOOL)
        
        self.lexems.append((lexem_sot, token))
        
    def populate_lexems(self):
        self.add_lexem(lambda w: w == token_list["is_lower_or_equal"], TOK.LTE)
        self.add_lexem(lambda w: w == token_list["is_greater_or_equal"], TOK.GTE)
        self.add_lexem(lambda w: w == token_list["is_equal"], TOK.EQ)
        self.add_lexem(lambda w: w == token_list["is_not_equal"], TOK.NEQ)
        self.add_lexem(lambda w: w == token_list["is_and"], TOK.AND)
        self.add_lexem(lambda w: w == token_list["is_or"], TOK.OR)
        self.add_lexem(lambda w: w == token_list["is_not"], TOK.NOT)
        self.add_lexem(lambda w: w == token_list["is_in"], TOK.IN)
        
        self.add_lexem(lambda w: w == token_list["dot_equals"], TOK.DOT_EQ)
        self.add_lexem(lambda w: w == token_list["plus_equals"], TOK.PLUS_EQ)
        self.add_lexem(lambda w: w == token_list["minus_equals"], TOK.MINUS_EQ)
        self.add_lexem(lambda w: w == token_list["mul_equals"], TOK.MUL_EQ)
        self.add_lexem(lambda w: w == token_list["div_equals"], TOK.DIV_EQ)
        self.add_lexem(lambda w: w == token_list["mod_equals"], TOK.MOD_EQ)
        self.add_lexem(lambda w: w == token_list["pow_equals"], TOK.POW_EQ)
        self.add_lexem(lambda w: w == token_list["bit_shift_left"], TOK.BIT_SH_L)
        self.add_lexem(lambda w: w == token_list["bit_shift_right"], TOK.BIT_SH_R)
        
        self.add_lexem(lambda w: w == token_list["equals"], TOK.EQUALS)
        self.add_lexem(lambda w: w == token_list["plus"], TOK.PLUS)
        self.add_lexem(lambda w: w == token_list["minus"], TOK.MINUS)
        self.add_lexem(lambda w: w == token_list["mul"], TOK.MUL)
        self.add_lexem(lambda w: w == token_list["div"], TOK.DIV)
        self.add_lexem(lambda w: w == token_list["pow"], TOK.POW)
        self.add_lexem(lambda w: w == token_list["mod"], TOK.MOD)
        self.add_lexem(lambda w: w == token_list["is_lower"], TOK.LT)
        self.add_lexem(lambda w: w == token_list["is_greater"], TOK.GT)
        self.add_lexem(lambda w: w == token_list["bit_and"], TOK.BIT_AND)
        self.add_lexem(lambda w: w == token_list["bit_or"], TOK.BIT_OR)
        self.add_lexem(lambda w: w == token_list["bit_not"], TOK.BIT_NOT)
        
        self.add_lexem(lambda w: 
            len(w) >= len(token_list["string_escape_start"]) + len(token_list["string_escape_end"])
            and w[:len(token_list["string_escape_start"])] == token_list["string_escape_start"]
            and w[-len(token_list["string_escape_end"]):] == token_list["string_escape_end"]
            , TOK.STR_T_ESC
        )
        
        self.add_lexem(lambda w: 
            len(w) >= len(token_list["string_start"]) + len(token_list["string_end"])
            and w[:len(token_list["string_start"])] == token_list["string_start"]
            and w[-len(token_list["string_end"]):] == token_list["string_end"]
            , TOK.STR_T
        )
        
        self.add_lexem(lambda w: len(w) > 0 and w.replace('.', '', 1).isdigit(), TOK.NUM_T)
        
        self.add_lexem(lambda w: len(w) > 0 and w[0].isalpha() and all(c.isalnum() or c == '_' for c in w), TOK.UNK)
        
        self.add_lexem(lambda w: w == "\\n", TOK.EOL)
        self.add_lexem(lambda w: w == "\\0", TOK.EOF)
    
    
    def __init__(self, text: str):
        self.string = False
        self.escape = False
        self.text: str = self.normalize(text)
        self.index: int = -1
        self.line: int = 0
        self.glide: int = -1
        self.curr_char: str = ''
        self.curr_word: str = ''
        self.lexems = []
        self.populate_lexems()
        self.advance()
    
    def normalize(self, text):
        fin_text = ''
        ind = 0
        while ind < len(text):
            l = text[ind]
            if l == ' ' and not self.string:
                if len(fin_text) > 0 and fin_text[-1] != ' ':
                    fin_text += ' '
            
            elif (
                text[ind + len(token_list["string_escape_start"])] == token_list["string_escape_start"] 
                and not self.escape
            ):
                fin_text += l
                self.escape = True
            
            elif (
                fin_text[ind][:-token_list["string_escape_end"]] == token_list["string_escape_end"] 
                and self.escape
            ):
                fin_text += l
                self.escape = False
            
            elif (
                text[ind + len(token_list["string_start"])] == token_list["string_start"]
                and not self.string
            ):
                fin_text += l
                self.string = True
                
            elif (
                fin_text[ind][:-token_list["string_end"]] == token_list["string_end"] 
                and self.string
            ):
                fin_text += l
                self.string = False
            
            elif self.string:
                fin_text += l
                    
            elif l == '\t' and not self.string:
                if len(fin_text) > 0 and fin_text[-1] not in (' ', '\t'):
                    fin_text += ' '
            
            elif l == '.':
                if len(fin_text) > 0 and fin_text[-1].isdigit() and ind + 1 < len(text) and text[ind + 1].isdigit():
                    fin_text += l
                    
            elif not l.isalnum() and l != "_":
                if ind + 1 < len(text) and (l + text[ind + 1]) in non_alnum_tokens:
                    if len(fin_text) > 0 and fin_text[-1] != ' ':
                        fin_text += ' '
                    fin_text += l + text[ind + 1]
                    fin_text += ' '
                    ind += 1
                
                else:
                    if len(fin_text) > 0 and fin_text[-1] != ' ':
                        fin_text += ' '
                    fin_text += l
                    fin_text += ' '
            
            else:
                fin_text += l
            
            ind += 1

        return fin_text
    
    def advance(self):
        self.index += 1
        self.glide += 1
        
        if self.curr_char == '\n':
            self.line += 1
            self.glide = 0
        
        if self.index == len(self.text):
            self.curr_char = "\0"
            return
            
        self.curr_char = self.text[self.index]
    
    
    def read_one(self):
        self.curr_word = ''
        
        while self.curr_char == " ":
            self.advance()
        
        if self.curr_char == '\n':
            self.curr_word = '\\n'
            self.advance()
            return self.curr_word
        
        if self.curr_char == '\0':
            self.curr_word = '\\0'
            return self.curr_word

        while self.curr_char != ' ' and self.curr_char != '\n' and self.curr_char != "\0":
            if (
                self.curr_word[:-token_list["string_start"]] == token_list["string_start"] 
                or self.curr_word[:-token_list["string_escape_start"]] == token_list["string_escape_start"]
            ):
                self.curr_word += self.curr_char
                self.advance()
                while ((
                        self.curr_word[:-token_list["string_end"]] == token_list["string_end"] 
                        or self.curr_word[:-token_list["string_escape_end"]] == token_list["string_escape_end"]
                    )and self.curr_char != '\0'
                ):
                    self.curr_word += self.curr_char
                    self.advance()
                
                if (self.curr_word[:-token_list["string_start"]] == token_list["string_start"] 
                    or self.curr_word[:-token_list["string_escape_start"]] == token_list["string_escape_start"]
                ):
                    self.curr_word += self.curr_char
                    self.advance()
                break
            self.curr_word += self.curr_char
            self.advance()

        
        return self.curr_word
    
    def read_token(self):
        word = self.read_one()
        
        for check, tok_type in self.lexems:
            if check(word): 
                return Token(word, tok_type)

        Error(f"Token {word} is not a valid, known token.", ERR.NOT_TOKEN)
    
    def peek_one(self):
        curr_word = ''
        index = self.index
        if index >= len(self.text):
            return '\\0'
        curr_char = self.text[index]

        
        while curr_char == " ":
            index += 1
            if index >= len(self.text):
                break
            curr_char = self.text[index]
        
        if index >= len(self.text):
            return '\\0'

        if curr_char == '\n':
            curr_word = '\\n'
            return curr_word
        
        while curr_char != ' ' and curr_char != '\n' and curr_char != "\0":
            if curr_char == '"':
                curr_word += curr_char
                index += 1
            
                if index >= len(self.text):
                    break
                
                curr_char = self.text[index]
            
                while curr_char != '"' and curr_char != '\0':
                    curr_word += curr_char
                    index += 1
            
                    if index >= len(self.text):
                        break
                    
                    curr_char = self.text[index]
                if curr_char == '"':
                    curr_word += curr_char
                    index += 1
            
                    if index >= len(self.text):
                        break
                    
                    curr_char = self.text[index]
                break
            curr_word += curr_char
            index += 1
            curr_char = self.text[index]
            
            if index >= len(self.text):
                break
            
            curr_char = self.text[index]
        
        return curr_word
        
    def peek_token(self):
        word = self.peek_one()
        
        for check, tok_type in self.lexems:
            if check(word): 
                return Token(word, tok_type)

        Error(f"Token {word} is not a valid, known token.", ERR.NOT_TOKEN)
