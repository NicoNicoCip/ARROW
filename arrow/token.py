from enum import Enum

class TOK(Enum):
    LTE = "LTE"
    GTE = "GTE"
    EQ = "EQ"
    NEQ = "NEQ"
    AND = "AND"
    OR = "OR"
    NOT = "NOT"
    IN = "IN"
    
    DOT_EQ = "DOT_EQ"
    PLUS_EQ = "PLUS_EQ"
    MINUS_EQ = "MINUS_EQ"
    MUL_EQ = "MUL_EQ"
    DIV_EQ = "DIV_EQ"
    MOD_EQ = "MOD_EQ"
    POW_EQ = "POW_EQ"
    BIT_SH_L = "BIT_SH_L"
    BIT_SH_R = "BIT_SH_R"

    EQUALS = "EQUALS"
    PLUS = "PLUS"
    MINUS = "MINUS"
    MUL = "MUL"
    DIV = "DIV"
    POW = "POW"
    MOD = "MOD"
    LT = "LT"
    GT = "GT"
    BIT_AND = "BIT_AND"
    BIT_OR = "BIT_OR"
    BIT_NOT = "BIT_NOT"
    
    COMMA = "COMMA"
    COLON = "COLON"
    SEMI = "SEMI"
    DOT = "DOT"
    
    MATH_GR_L = "MATH_GR_L"
    MATH_GR_R = "MATH_GR_R"
    
    DEF_K = "DEF_K"
    DEF_R_SEP = "DEF_REPL_SEP"
    DEF_H_START = "DEF_H_START"
    DEF_H_SEP = "DEF_H_SEP"
    DEF_H_END = "DEF_H_END"
    DEF_B_START = "DEF_B_START"
    DEF_B_END = "DEF_B_END"
    
    UNDEF_K = "UNDEF_K"
    
    RET_K = "RET_K"
    
    FUN_T = "FUN_T"
    FUN_K = "FUN_K"
    FUN_H_START = "FUN_H_START"
    FUN_H_SEP = "FUN_H_SEP"
    FUN_H_END = "FUN_H_END"
    FUN_B_START = "FUN_B_START"
    FUN_B_END = "FUN_B_END"
    
    FUN_C_START = "FUN_C_START"
    FUN_C_SEP = "FUN_C_SEP"
    FUN_C_END = "FUN_C_END"
    
    STR_T = "STR_T"
    STR_T_ESC = "STR_T_ESC"
    STR_K = "STR_K"
    STR_SEP = "STR_SEP"
    STR_START = "STR_START"
    STR_END = "STR_END"
    STR_ESCAPE = "STR_ESCAPE"
    STR_I_START = "STR_I_START"
    STR_I_END = "STR_I_END"
    
    NUM_T = "NUM_T"
    NUM_K = "NUM_K"
    NUM_SEP = "NUM_SEP"
    
    TUPLE_START = "TUPLE_START"
    TUPLE_SEP = "TUPLE_SEP"
    TUPLE_END = "TUPLE_END"
    
    ARRAY_START = "ARRAY_START"
    ARRAY_SEP = "ARRAY_SEP"
    ARRAY_END = "ARRAY_END"
    
    INDEX_START = "INDEX_START"
    INDEX_END = "INDEX_END"
    
    DICT_START = "DICT_START"
    DICT_P_SEP = "DICT_P_SEP"
    DICT_SEP = "DICT_SEP"
    DICT_END = "DICT_END"
    
    ATTRIB_ACC = "ATTRIB_ACC"
    EARLY_EOL = "EARLY_EOL"
    
    UNK = "UNK"
    
    EOL = "EOL"
    EOF = "EOF"


class Token():
    def __init__(self, token_word, token_type):
        self.token_word = token_word
        self.token_type = token_type
        
    def to_string(self):
        return f"({self.token_word} = {self.token_type})"