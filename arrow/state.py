token_list = {
    "is_lower_or_equal": "<=",
    "is_greater_or_equal": ">=",
    "is_equal": "==",
    "is_not_equal": "!=",
    "is_and": "and",
    "is_or": "or",
    "is_not": "not",
    "is_in": "in",
    
    "dot_equals": ".=",
    "plus_equals": "+=",
    "minus_equals": "-=",
    "mul_equals": "*=",
    "div_equals": "/=",
    "mod_equals": "%=",
    "pow_equals": "^=",
    "bit_shift_left": "<<",
    "bit_shift_right": ">>",
    
    "equals": "=",
    "plus": "+",
    "minus": "-",
    "mul": "*",
    "div": "/",
    "pow": "^",
    "mod": "%",
    "is_lower": "<",
    "is_greater": ">",
    "bit_and": "&",
    "bit_or": "|",
    "bit_not": "~",
    
    "math_group_left": "(",
    "math_group_right": ")",
    
    "def_keyword": "def",
    "def_replace_separator": "=",
    "def_head_start": "(",
    "def_head_separator": ",",
    "def_head_end": ")",
    "def_body_start": "do",
    "def_body_end": "end",
    
    "undef_keyword": "undef",
    
    "return_keyword": "ret",
    
    "fun_keyword": "fun",
    "fun_head_start": "(",
    "fun_head_separator": ",",
    "fun_head_end": ")",
    "fun_body_start": "do",
    "fun_body_end": "end",
    
    "fun_call_start": "(",
    "fun_call_separator": ",",
    "fun_call_end": ")",
    
    "string_keyword": "str",
    "string_separator": "=",
    "string_start": "\"",
    "string_end": "\"",
    "string_escape_start": "\\\"",
    "string_escape_end": "\"",
    "string_inter_start": "\\(",
    "string_inter_end": ")",
    
    "number_keyword": "num",
    "number_separator": "=",
    
    "tuple_start": "(",
    "tuple_separator": ",",
    "tuple_end": ")",
    
    "array_start": "[",
    "array_separator": ",",
    "array_end": "]",
    
    "index_start": "[",
    "index_end": "]",
    
    "dict_start": "{",
    "dict_pair_separator": ":",
    "dict_separator": ",",
    "dict_end": "}",
    
    "attribute_access": ".",
    "early_line_end": ";",
}

non_alnum_tokens = []
def set_non_alnum_tokens():
    for lex in token_list.values():
        if not lex.isalnum():
            non_alnum_tokens.append(lex)

set_non_alnum_tokens()

lexer = None
parser = None
prelude = None
