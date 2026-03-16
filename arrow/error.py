from enum import Enum

class ERR(Enum):
    NOT_BOOL = "NOT_BOOL"
    EARLY_TREE_END = "EARLY_TREE_END"
    NOT_TOKEN = "NOT_TOKEN"
    NOT_VALUE = "NOT_VALUE"
    NOT_TERM = "NOT_TERM"
    NOT_STATEMENT = "NOT_STATEMENT"
    NOT_STATEMENT_VALUE = "NOT_STATEMENT_VALUE"
    MISMATCHED_PARENTHESIS = "MISMATCHED_PARENTHESIS"
    MISMATCHED_QUOTES = "MISMATCHED_QUOTES"
    NOT_VARIABLE = "NOT_VARIABLE"

class Error():
    def __init__(self, message: str, err_type: ERR):
        print(f"{message}\nError code: {err_type.value}")
        exit(1)