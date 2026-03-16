from enum import Enum

class TOK(Enum):
    LT = "LT"
    GT = "GT"
    LTE = "LTE"
    GTE = "GTE"
    EQ = "EQ"
    NEQ = "NEQ"
    
    PLUS = "PLUS"
    MINUS = "MINUS"
    MUL = "MUL"
    DIV = "DIV"
    POW = "POW"
    MOD = "MOD"
    
    COMMA = "COMMA"
    COLON = "COLON"
    SEMI = "SEMI"
    DOT = "DOT"
    
    EQUALS = "EQUALS"
    PLUS_EQ = "PLUS_EQ"
    MINUS_EQ = "MINUS_EQ"
    MUL_EQ = "MUL_EQ"
    DIV_EQ = "DIV_EQ"
    MOD_EQ = "MOD_EQ"
    POW_EQ = "POW_EQ"
    DOT_EQ = "DOT_EQ"
    
    BIT_AND = "BIT_AND"
    BIT_OR = "BIT_OR"
    BIT_NOT = "BIT_NOT"
    BIT_SH_L = "BIT_SH_L"
    BIT_SH_R = "BIT_SH_R"
    
    PARA_L = "PARA_L"
    PARA_R = "PARA_R"
    BRACK_L = "BRACK_L"
    BRACK_R = "BRACK_R"
    BRACE_L = "BRACE_L"
    BRACE_R = "BRACE_R"
    
    ORD = "ORD" # general word representation
    
    NUM = "NUM" # number identifier
    FUN = "FUN" # function declaration identifier
    DEF = "DEF" # definition declaration identifier
    STR = "STR" # strings
    AND = "AND"
    OR = "OR"
    NOT = "NOT"
    IN = "IN"
    
    EOL = "EOL"
    EOF = "EOF"


class Token():
    def __init__(self, token_word, token_type):
        self.token_word = token_word
        self.token_type = token_type
        
    def to_string(self):
        return f"({self.token_word} = {self.token_type})"