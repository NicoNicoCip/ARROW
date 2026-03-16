# Arrow Project Restructure Plan

## Context

The Arrow language interpreter is being restructured to better support the meta-language vision. The current approach of using `.mod` files as config files (with `cfg_*` variables) felt awkward. Instead, the user wants to drop that approach and eventually add C-style `#define` functionality but "Arrow style" — as a language feature rather than a config system.

The existing code works (functions, strings, interpolation, escape sequences, raw strings, file execution, REPL). This restructure moves and reorganizes code without changing functionality.

## New Project Structure

```
PyBASIC/
    arrow/
        __init__.py          # exports Processor as main entry point
        token.py             # TOK enum + Token class (moved, unchanged)
        error.py             # Error class + ERR enum (moved, unchanged)
        lexer.py             # Lexer class (moved, unchanged)
        nodes.py             # NEW — all Node classes extracted from parser.py
        parser.py            # Parser class only (moved, nodes extracted out)
        prelude.py           # NEW — built-in handlers + processes extracted from processor.py
        processor.py         # Scope + Processor classes only (moved, handlers extracted out)
    shell.py                 # entry point (stays in root, updated imports)
    test.arr                 # test file (stays in root)
```

**Deleted:** `arrow_base.mod` (the cfg_* approach is dropped)

## Steps

### Step 0 — Update `CODING_GUIDE.md`
- Replace the old content with this restructure plan so it's accessible in the project

### Step 1 — Create `arrow/` package
- Create `arrow/` directory
- Create `arrow/__init__.py`

### Step 2 — Move `error.py` → `arrow/error.py`
- No dependency changes needed, simplest file to move first
- Validates the package import structure works

### Step 3 — Move `token.py` → `arrow/token.py`
- Only depends on stdlib `enum`

### Step 4 — Move `lexer.py` → `arrow/lexer.py`
- Update imports: `from .token import Token, TOK` and `from .error import Error, ERR`

### Step 5 — Create `arrow/nodes.py`
- Extract all Node classes from `parser.py` into this new file:
  - `Node`, `NodeGroup`, `NodeDeclare`, `NodeFunDef`, `NodeCall`
  - `NodeTuple`, `NodeArray`, `NodeDict`, `NodeIndex`, `NodeMember`
- Import: `from .token import Token, TOK`

### Step 6 — Move `parser.py` → `arrow/parser.py`
- Remove Node class definitions (now in nodes.py)
- Update imports:
  - `from .token import Token, TOK`
  - `from .error import Error, ERR`
  - `from .nodes import Node, NodeGroup, NodeDeclare, NodeFunDef, NodeCall, ...`

### Step 7 — Create `arrow/prelude.py`
- Extract from `processor.py`:
  - All handler functions: `num_handler`, `str_handler`, `ret_handler`, `fun_handler`
  - All process functions: `num_proc`, `str_proc`, `ret_proc`, `fun_proc`, `fun_call_proc`
- Imports: `from .nodes import ...`, `from .token import ...`, etc.
- Export a `register_builtins(processor)` function that wires up all handlers and processes

### Step 8 — Move `processor.py` → `arrow/processor.py`
- Keep: `Scope` class, `Processor` class
- Remove: handler functions, process functions (now in prelude.py)
- **Eliminate globals**: move `parser` and `processes` dict into the `Processor` class as instance variables (`self.parser`, `self.processes`)
- Pass processor/processes reference through to handlers that need it
- Update imports to relative
- `Processor.run()` calls `prelude.register_builtins(self)` instead of `populate_definitions()` + `populate_processes()`

### Step 9 — Update `shell.py`
- Remove the `.mod` bootstrap phase (lines 8-12)
- Update imports: `from arrow.processor import Processor`, `from arrow.lexer import Lexer`, etc.
- Keep REPL and file execution logic as-is

### Step 10 — Update `arrow/__init__.py`
- Export `Processor`, `Lexer`, and other commonly used classes

### Step 11 — Delete `arrow_base.mod`

### Step 12 — Test
- Run `python shell.py test.arr` — should output `6`
- Run REPL and test: `num x = 5`, `ret x`, string interpolation, function calls

## Critical Files
- processor.py — most changes: extract handlers, eliminate globals
- parser.py — extract node classes
- shell.py — remove mod bootstrap, update imports

## Key Decisions
| Decision | Choice | Why |
|---|---|---|
| Node classes | Separate `nodes.py` | Biggest readability win, enables adding new node types cleanly |
| Built-in handlers | Separate `prelude.py` | Separates the engine from the language builtins |
| Module-level globals | Eliminate → instance variables | Required for future module imports and define system |
| `arrow_base.mod` | Delete | The cfg_* config approach is dropped |
| `.mod` file meaning | TBD — future Arrow modules | Will be importable Arrow code, not config |

## Verification
1. `python shell.py test.arr` → outputs `6`
2. REPL: `num x = 10` / `ret x` → `10`
3. REPL: `str s = "hello \(1 + 2)"` / `ret s` → `hello 3`
4. REPL: `fun add(num a, num b) do` / `ret a + b` / `end` / `ret add(2, 3)` → `5`
5. REPL: `ret "hello\nworld"` → two lines
6. REPL: `ret \"hello\nworld"` → literal `hello\nworld`

---

## `def` / `undef` — Parse-Time Macro System

### Overview

A parse-time macro system for token substitution, keyword aliasing/replacement, and parameterized macros. This is the foundation for Arrow's meta-language vision — letting users redefine the language itself.

### Syntax

#### Simple substitution
```
def PI 3.14159
def GREETING "hello"
```
Wherever `PI` appears in code after this line, the parser substitutes it with `3.14159`.

#### Alias (both original and alias work)
```
def function fun
def return ret
```
After this, both `function` and `fun` are valid keywords. The more common operation, so it gets the simpler syntax (no extra symbol).

#### Replacement (original stops working)
```
def function = fun
def return = ret
```
After this, only `function` works. `fun` is no longer recognized. The `=` signals "this replaces that." Use when you want to enforce a single syntax.

#### Parameterized macros (block body)
```
def ADD(a, b) do
    a + b
end

ret ADD(2, 3)
```
Parameters are substituted in the body at parse-time. The body uses `do`/`end` like functions — consistent with Arrow's block syntax.

#### Undefine
```
undef function
```
Removes the definition, restoring original meaning.

#### Meta-redefinition
```
def macro def
macro GREETING "hello"
```
`def` itself can be aliased or replaced. After `def macro def`, the word `macro` triggers the same preprocessor logic. Maximum flexibility.

### Rules

1. **Parse-time**: `def` is processed during parsing, before the AST is built. The parser sees expanded tokens.
2. **Forward-only**: A `def` only applies to code written after it, not retroactively.
3. **Scoped**: Top-level `def` is global. Inside a block (function body, etc.), the definition is scoped to that block and disappears when the block ends.
4. **Alias vs Replace**: No symbol = alias (additive). `=` = replacement (destructive).
5. **`undef`**: Removes from current scope, restoring the previous meaning.
6. **Meta**: `def` and `undef` themselves can be aliased or replaced.

### Implementation Order

1. **Simple `def NAME value`** — no params, no alias/replace distinction yet. Register `def` as a definition handler in the parser. When encountered, store the name→value mapping in a definitions table. Modify the parser's token reading to check this table and substitute.
2. **Token expansion** — when the parser reads a token (via `read_token()`), check the definitions table. If the token matches a defined name, substitute with the stored expansion tokens.
3. **Parameterized `def NAME(a, b) do ... end`** — the handler checks for `(` after the name. If found, read parameter names, then read the body between `do`/`end`. Store as a template. On expansion, consume arguments and substitute parameters in the body.
4. **Alias vs Replace** — after reading the name, peek for `=`. If `=`, it's a replacement: store the mapping AND remove the original from the lexem list / definitions. If no `=`, it's an alias: store the mapping, original stays.
5. **Scope stack** — the definitions table becomes a stack of frames. Entering a block (`do`) pushes a new frame. Leaving (`end`) pops it. Lookup walks top-down.
6. **`undef`** — register `undef` as another definition handler. When encountered, remove the entry from the current scope frame.
7. **Meta-redefinition** — the `def` keyword itself is looked up in the definitions table before triggering the handler. If aliased/replaced, the new name triggers the same preprocessor logic.

### Architecture Notes

- The definitions table is separate from the existing `definitions` dict (which maps keywords to parse handlers). The `def` table maps names to token sequences (for substitution).
- Token expansion happens inside the parser's token reading layer — between the lexer producing tokens and the shunting-yard consuming them. This keeps the lexer and expression parser clean.
- For parameterized macros, expansion produces a sequence of tokens that get fed back into the parser's token stream — like C's preprocessor token pasting.
- Scoping ties into the parser's awareness of block depth (tracking `do`/`end` nesting).

### Verification (once implemented)

1. Simple: `def X 42` / `ret X` → `42`
2. Expression: `def PI 3.14159` / `ret PI * 2` → `6.28318`
3. Alias: `def function fun` / `function add(num a, num b) do` / `ret a + b` / `end` / `ret add(1, 2)` → `3`
4. Replace: `def function = fun` / `fun add(num a, num b) do ...` → error (fun no longer valid)
5. Parameterized: `def ADD(a, b) do a + b end` / `ret ADD(3, 4)` → `7`
6. Scoped: `def X 10` inside a function doesn't leak to global scope
7. Undef: `def X 10` / `undef X` / `ret X` → error (X not defined)
8. Meta: `def macro def` / `macro Y 99` / `ret Y` → `99`
