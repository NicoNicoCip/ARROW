from arrow.processor import Processor
from arrow.error import Error, ERR
import sys

if len(sys.argv) > 1:
    if not sys.argv[1].endswith(".arr"):
        Error("The file specified is not a valid arrow code file.", ERR.EARLY_TREE_END)
    
    with open(sys.argv[1], 'r') as f:
        code = f.read()
    Processor(code).run()
else:
    # REPL mode
    code = ''
    while True:
        text = input(">> " if not code else ".. ")
        if text == "exit": break
        if text == "run":
            Processor(code).run()
            code = ''
            continue
        code += text + '\n'

