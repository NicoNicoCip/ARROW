# Arrow — Use-Case-First Migration Guide

## Goal

Replace all hardcoded strings and symbols across the codebase with lookups into `state.token_list`. Every in-language symbol should be driven by its use-case key, not a raw string.

---

## Phase 1 — Lexer

- `populate_lexems`: each lambda should check against the value from `token_list` instead of a hardcoded string
- `normalize`: the two-char operator list should be built from `token_list` values, not a separate hardcoded tuple

## Phase 2 — Parser

- Replace `"do"` / `"end"` string comparisons with `TOK.DO_K` / `TOK.END_K` token type checks
- Replace synthetic token words (`"set"`, `"tuple"`, `"array"`, `"dict"`) with proper token types or `token_list` lookups
- Keyword definitions now have their own token types — parser can match on type instead of word

## Phase 3 — Prelude

- Handlers: replace all hardcoded `"do"` / `"end"` string comparisons with token type checks
- Extract the shared param-parsing loop (used identically in `fun_handler` and `def_handler`) into a helper
- `register_builtins`: use names directly, not positional index (`def_keys[0]`, `def_keys[1]`, ...)

## Phase 4 — Scope

- `proc`: update definition dispatch — definitions now arrive as specific token types, not all as `TOK.ORD`
- String evaluation: interpolation start/end markers should reference `token_list`

## Phase 5 — Test

- Run `python shell.py test/test.arr` — should output `6`
- REPL tests: `num`, `str`, `ret`, `fun`, string interpolation, raw strings, function calls

---

## Rules

- One phase at a time
- Test after each phase
- If something breaks, fix before moving on
