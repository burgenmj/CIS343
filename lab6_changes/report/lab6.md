# Lab06 - Control Flow

This lab adds `if` / `eif` / `else`, `while`, `for` (as syntactic sugar for `while`), and `break`. The logical operators `and` / `or` were already parsed in Lab 3 and are evaluated here.

<!-- start AI code -->
## Statement Grammar

Blocks are indented (Lab 1), so there are no braces and no semicolons. A header line ends at the newline and its body is the indented block on the lines below it.

```
statement   -> letStmt | ifStmt | whileStmt | forStmt | breakStmt | outStmt | block | exprStmt ;
ifStmt      -> "if" expression block ( "eif" expression block )* ( "else" block )? ;
whileStmt   -> "while" expression block ;
forStmt     -> "for" ( letClause | expression )? "," expression? "," expression? block ;
letClause   -> "let" IDENTIFIER ( "=" expression )? ;
breakStmt   -> "break" NEWLINE ;
block       -> NEWLINE INDENT declaration* DEDENT ;
```

`eif` chains are stored as an `if` nested in the `else` branch, so `if a / eif b / else` is `If(a, ..., If(b, ..., ...))`.

## Design Choices Relative to Lox

| Area | Lox | Eezee | Why |
| --- | --- | --- | --- |
| Condition syntax | `if (cond)` | `if cond`, no parentheses needed | Matches the Lab 1 sample program. `(` `)` still work as grouping inside a condition |
| Bodies | any statement, usually `{ }` | always an indented block on the following lines | Same rule as every other block, no ambiguity |
| Declaration as a body | a syntax error (`if (x) var a = 1;`) | an error on the same line, allowed inside the indented body (scoped to it) | See the declaration section below |
| Dangling else | `else` binds to the nearest `if` | `else` binds by indentation | The column of `else` says which `if` it belongs to |
| Else-if | none | `eif` | Lab 1 keyword |
| `for` header | `for (init; cond; incr)` | `for init, cond, incr` | `;` is not part of Eezee and `,` already exists. Each part may be empty |
| `for` | desugared | desugared in the parser to `Block` + `While` | Required by the lab |
| `for x in list` | none | reserved, reports "not supported yet" | Needs list indexing at runtime, which does not exist yet |
| `break` | none | `break` then end of line, a syntax error outside a loop | Extra credit |
| `continue` | none | reserved, reports "not supported yet" | A `continue` in a desugared `for` would skip the increment, so it is left for later |
| `and` / `or` | return an operand and short-circuit | the same | Matches Lab 3 and the midterm |
| Postfix `++` `--` | none | `i++` now runs: it adds or subtracts 1 and gives the old value | Makes `for` headers read naturally |

## if and while

### Running examples

`test/lab6/inputs/eif_chain.ez`

```
let g = 75
if g >= 90
    out "A"
eif g >= 80
    out "B"
eif g >= 70
    out "C"
else
    out "F"
```

```
$ python src/eezee.py test/lab6/inputs/eif_chain.ez
C
```

`test/lab6/inputs/while_count.ez`

```
let i = 0
while i < 3
    out i
    i = i + 1
```

```
$ python src/eezee.py test/lab6/inputs/while_count.ez
0
1
2
```

Conditions use the language's truthiness: `false`, `null`, `0` and empty strings are false, everything else is true.

### A variable declaration as the body of an if

In Eezee the body of an `if` is always an indented block, so there is no unbraced body that a declaration could sneak into. There are two ways to write it:

1. **Inside the indented block (allowed).** The block gets its own scope, so the variable only lives until the block ends.

   `test/lab6/inputs/declaration_inside_if_body.ez`

   ```
   if true
       let a = 1
       out a
   ```

   ```
   $ python src/eezee.py test/lab6/inputs/declaration_inside_if_body.ez
   1
   ```

   `test/lab6/inputs/if_body_variable_gone.ez` shows the scope ending:

   ```
   if true
       let a = 1
   out a
   ```

   ```
   $ python src/eezee.py test/lab6/inputs/if_body_variable_gone.ez
   [line 3, col 5] Runtime error at 'a': Undefined variable 'a'.
   ```

2. **On the same line as the `if` (syntax error).** This is the case Lox rejects. The parser sees `let` where the end of the line should be and reports a specific message.

   `test/lab6/inputs/declaration_body_same_line.ez`

   ```
   if true let a = 1
   ```

   ```
   $ python src/eezee.py test/lab6/inputs/declaration_body_same_line.ez
   [line 1, col 9] Error at 'let': A variable declaration cannot be the body of 'if' on the same line; put it on its own indented line.
   ```

Any other same-line body, such as `while true out 1`, gets the general message `Expected end of line after the 'while' condition: the body must be an indented block on the next line.` This is handled in `_indented_block`:

```python
    def _indented_block(self, word, where):
        # The header line must end here, and the body is the indented block on the next lines.
        token = self._peek()
        
        if not self._match(TT.NEWLINE):
            if token.type == TT.RIGHT_PAREN:
                raise ParseError(token, f"Unexpected ')' after {where}: no matching '('.")
            
            if token.type == TT.LET:
                raise ParseError(token, f"A variable declaration cannot be the body of '{word}' on the same line; put it on its own indented line.")
            
            raise ParseError(token, f"Expected end of line after {where}: the body must be an indented block on the next line.")
        
        if not self._match(TT.INDENT):
            raise ParseError(self._peek(), f"Expected an indented block after {where}.")
        
        return Block(self._block())
```

### Dangling else

Lox solves the dangling else by attaching `else` to the nearest `if`. Eezee does not need that rule, because the indentation already says which `if` an `else` belongs to. The scanner turns indentation into `INDENT` / `DEDENT` tokens. After an `if` body ends, the parser only looks for `eif` / `else` as the very next token, so:

- An `else` at the **inner** indentation comes right after the inner body, so the inner `if` takes it.
- An `else` at the **outer** indentation comes after an extra `DEDENT` that closes the outer body. The inner `if` sees a `DEDENT` instead of `else` and ends without one, and the outer `if` takes the `else`.

`test/lab6/inputs/dangling_else_inner.ez` (`else` indented under the inner `if`)

```
let a = true
let b = false
if a
    if b
        out "a and b"
    else
        out "a but not b"
```

```
$ python src/eezee.py test/lab6/inputs/dangling_else_inner.ez
a but not b
```

`test/lab6/inputs/dangling_else_outer.ez` (`else` at the outer indentation)

```
let a = false
let b = true
if a
    if b
        out "inner"
else
    out "outer else"
```

```
$ python src/eezee.py test/lab6/inputs/dangling_else_outer.ez
outer else
```

An `else` or `eif` with no `if` before it is a syntax error (`else_without_if`, `eif_without_if`).

### Syntax errors involving parentheses

Parentheses are optional in Eezee conditions, so the errors come from unbalanced parentheses inside a header. An `)` left over after the condition gets its own message.

```
$ cat test/lab6/inputs/if_unclosed_paren.ez
if (x > 1
    out 1
$ python src/eezee.py test/lab6/inputs/if_unclosed_paren.ez
[line 1, col 10] Error at end of line: Expected ')' after expression.

$ cat test/lab6/inputs/if_extra_close_paren.ez
if (x > 1))
    out 1
$ python src/eezee.py test/lab6/inputs/if_extra_close_paren.ez
[line 1, col 11] Error at ')': Unexpected ')' after the 'if' condition: no matching '('.

$ cat test/lab6/inputs/while_unclosed_paren.ez
while (n < 3
    out n
$ python src/eezee.py test/lab6/inputs/while_unclosed_paren.ez
[line 1, col 13] Error at end of line: Expected ')' after expression.

$ cat test/lab6/inputs/while_extra_close_paren.ez
while n < 3)
    out n
$ python src/eezee.py test/lab6/inputs/while_extra_close_paren.ez
[line 1, col 12] Error at ')': Unexpected ')' after the 'while' condition: no matching '('.
```

Other header errors: `if` / `while` / `eif` with no condition (`Missing condition after 'if'.`), and a header with no indented body (`Expected an indented block after the 'if' condition.`).

## for statements via desugaring

### Running examples

`test/lab6/inputs/for_basic.ez`

```
for let i = 0, i < 3, i = i + 1
    out i
```

```
$ python src/eezee.py test/lab6/inputs/for_basic.ez
0
1
2
```

`test/lab6/inputs/for_sum.ez`

```
let sum = 0
for let i = 1, i <= 5, i++
    sum = sum + i
out sum
```

```
$ python src/eezee.py test/lab6/inputs/for_sum.ez
15
```

The output above is plain terminal text. To add screenshots, run the commands shown in a terminal from the repository root and capture the window.

The three parts of the header can each be left empty (`for , n < 2, n++`, `for let i = 0, i < 2,`, `for , ,`). An empty condition means `true`.

### Parsing code

```python
    def _for_separator(self, part):
        if self._match(TT.COMMA):
            return
        
        token = self._peek()
        
        if token.type == TT.RIGHT_PAREN:
            raise ParseError(token, f"Unexpected ')' after the for-loop {part}: no matching '('.")
        
        raise ParseError(token, f"Expected ',' after the for-loop {part}.")
    
    def _for_statement(self):
        # for <initializer>, <condition>, <increment>   (any part may be empty)
        if self._check(TT.NEWLINE) or self._check(TT.EOF):
            raise ParseError(self._peek(), "Missing for-loop header: expected 'for initializer, condition, increment'.")
        
        if self._check(TT.IDENTIFIER) and self.tokens[self.current + 1].type == TT.IN:
            raise ParseError(self._peek(), "'for ... in' loops are not supported yet; use 'for initializer, condition, increment'.")
        
        initializer = None
        
        if not self._check(TT.COMMA):
            if self._match(TT.LET):
                initializer = self._var_clause()
            else:
                initializer = Expression(self._expression())
        
        self._for_separator("initializer")
        
        condition = None
        
        if not self._check(TT.COMMA):
            condition = self._expression()
        
        self._for_separator("condition")
        
        increment = None
        
        if not self._check(TT.NEWLINE) and not self._check(TT.EOF):
            increment = self._expression()
        
        body = self._loop_body("for", "the 'for' header")
        
        # Desugar: the for loop becomes a block holding the initializer and a while loop.
        if increment is not None:
            body = Block([body, Expression(increment)])
        
        if condition is None:
            condition = Literal(True)
        
        body = While(condition, body)
        
        if initializer is not None:
            body = Block([initializer, body])
        
        return body
```

### What desugaring is and how it is done here

Desugaring means a convenient syntax (sugar) is rewritten into simpler syntax the language already has, so the interpreter never needs to know the sugar exists. `for` adds no AST node and no interpreter method. After parsing, a `for` is already a `Block` containing a `While`:

```
for <init>, <cond>, <incr>          {
    <body>                              <init>
                                        while <cond>
                                            {
                                                <body>
                                                <incr>
                                            }
                                    }
```

The parser builds it from the inside out: the body is wrapped in a block together with the increment, that block becomes the body of a `While` (a missing condition becomes `Literal(True)`), and the whole `While` is wrapped in a block together with the initializer. The outer block gives the initializer's variable its own scope, so `let i` in a `for` header is not visible after the loop. `--stmts` prints the tree that was built:

```
$ cat test/lab6/inputs/desugar_for_full.ez
for let i = 0, i < 3, i++
    out i
$ python src/eezee.py --stmts test/lab6/inputs/desugar_for_full.ez
(block (var i 0) (while (< i 3) (block (block (print i)) (expression (post++ i)))))
```

### Syntax errors involving parentheses

```
$ cat test/lab6/inputs/for_unclosed_paren.ez
for let i = 0, (i < 3, i++
    out i
$ python src/eezee.py test/lab6/inputs/for_unclosed_paren.ez
[line 1, col 22] Error at ',': Expected ')' after expression.

$ cat test/lab6/inputs/for_extra_close_paren_condition.ez
for let i = 0, i < 3), i++
    out i
$ python src/eezee.py test/lab6/inputs/for_extra_close_paren_condition.ez
[line 1, col 21] Error at ')': Unexpected ')' after the for-loop condition: no matching '('.

$ cat test/lab6/inputs/for_extra_close_paren_header.ez
for let i = 0, i < 3, i++)
    out i
$ python src/eezee.py test/lab6/inputs/for_extra_close_paren_header.ez
[line 1, col 26] Error at ')': Unexpected ')' after the 'for' header: no matching '('.

$ cat test/lab6/inputs/for_lox_style_parentheses.ez
for (let i = 0, i < 3, i++)
    out i
$ python src/eezee.py test/lab6/inputs/for_lox_style_parentheses.ez
[line 1, col 6] Error at 'let': Expect expression.
```

Missing parts of the header are reported too: `Expected ',' after the for-loop initializer.` and `Expected ',' after the for-loop condition.`

## Logical operators

`and` and `or` are `Logical` nodes (Lab 3). `and` binds tighter than `or`, both are left associative, and both short-circuit and return one of their operands, as in Lox.

`test/lab6/inputs/logical_mixed_expression.ez`

```
let a = 5
let b = 0
out a > 3 and b == 0 or a < 0
```

```
$ python src/eezee.py test/lab6/inputs/logical_mixed_expression.ez
true
```

It parses as `(a > 3 and b == 0) or a < 0`. The `and` part is `true and true`, so the `or` is true and its right side is skipped. `logical_short_circuit_and` and `logical_short_circuit_or` prove the skipped side is never evaluated.

## Extra credit: break

`break` exits the nearest enclosing loop, including from inside nested blocks and `if` statements.

- **Syntax error outside a loop.** The parser counts loop bodies it is inside of (`loop_depth`). `break` with a depth of 0 is the error `'break' outside of a loop.` This also holds at the interactive prompt.
- **Runtime.** `break` raises a `BreakSignal` exception that the nearest `while` catches. It passes through any `if` or block on the way, and `execute_block` restores the previous scope in its `finally`, so the outer variables are visible again after the loop.
- **With `for`.** The increment is part of the desugared body, so a `break` skips it.

`test/lab6/inputs/break_in_while.ez`

```
let i = 0
while true
    i++
    if i == 3
        break
    out i
out "done"
```

```
$ python src/eezee.py test/lab6/inputs/break_in_while.ez
1
2
done
```

```
$ cat test/lab6/inputs/break_outside_loop.ez
break
$ python src/eezee.py test/lab6/inputs/break_outside_loop.ez
[line 1, col 1] Error at 'break': 'break' outside of a loop.
```

Tests: `break_in_while`, `break_inner_loop_only`, `break_through_nested_blocks`, `break_restores_scope`, `break_skips_for_increment`, `break_outside_loop`, `break_in_if_outside_loop`, `break_after_loop_ends`, `break_trailing_tokens`, `repl_break_outside_then_ok`, `repl_break_in_paste`.

## Setup and Running

*Running from the repository root.*

```bash
# Run a program
python src/eezee.py path/to/program.ez

# Interactive mode (:paste for indented blocks, :quit / Ctrl-D / Ctrl-C to exit)
python src/eezee.py

# Show how a program parsed, including the desugared for loops
python src/eezee.py --stmts path/to/program.ez

# Run all Lab 6 tests (exit status 0 means everything passed)
python test/lab6/run_tests.py

# Print the "Test Results" section below as Markdown
python test/lab6/run_tests.py --markdown

# Earlier suites still pass
python test/lab1/run_tests.py
python test/lab2/run_tests.py
python test/lab3/run_tests.py
python test/lab5/run_tests.py
```

Exit status: 0 on success, 65 for a lexical, syntax or runtime error, 66 if the file cannot be read, 64 for a usage error.

### Files

| Path | Change in this lab |
| --- | --- |
| `src/stmt.py` | New `If`, `While`, `Break` statements and visitor methods |
| `src/parser.py` | `if` / `eif` / `else`, `while`, `for` (desugared), `break`, header error messages, `loop_depth` |
| `src/interpreter.py` | `visit_if_stmt`, `visit_while_stmt`, `visit_break_stmt`, runtime `++` / `--` on variables, step recording only in expression modes |
| `src/errors.py` | `BreakSignal` |
| `src/stmt_printer.py` | Prints `if`, `while`, `break` for `--stmts` |
| `test/lab6/cases.py`, `test/lab6/run_tests.py` | Test cases and runner |
| `test/lab6/inputs/` | One `.ez` source file per file-mode test (written by the runner) |

The interpreter only records its step-by-step trace (used by `--explain`) when evaluating a single expression. Without that, a long loop would store a text line for every operation it runs.

## Test Results

**All the test cases were written into files by AI for timeliness sake. The `run_tests.py` script was adapted by AI from the Lab 5 runner.**

**89/89 tests passed.**

### 1. `if_true` - PASS

- **Purpose:** Body runs when the condition is true
- **Run as:** source file `test/lab6/inputs/if_true.ez`
- **Input:**
  ```text
  if true
      out "yes"
  ```
- **Expected:**
  ```text
  yes
  [exit status 0]
  ```
- **Actual:**
  ```text
  yes
  [exit status 0]
  ```
- **Matches expectation:** yes

### 2. `if_false_no_else` - PASS

- **Purpose:** Body is skipped when false; the next line still runs
- **Run as:** source file `test/lab6/inputs/if_false_no_else.ez`
- **Input:**
  ```text
  if false
      out "no"
  out "after"
  ```
- **Expected:**
  ```text
  after
  [exit status 0]
  ```
- **Actual:**
  ```text
  after
  [exit status 0]
  ```
- **Matches expectation:** yes

### 3. `if_else` - PASS

- **Purpose:** else runs when the condition is false
- **Run as:** source file `test/lab6/inputs/if_else.ez`
- **Input:**
  ```text
  let x = 5
  if x > 10
      out "big"
  else
      out "small"
  ```
- **Expected:**
  ```text
  small
  [exit status 0]
  ```
- **Actual:**
  ```text
  small
  [exit status 0]
  ```
- **Matches expectation:** yes

### 4. `eif_chain` - PASS

- **Purpose:** if / eif / eif / else picks the first true branch
- **Run as:** source file `test/lab6/inputs/eif_chain.ez`
- **Input:**
  ```text
  let g = 75
  if g >= 90
      out "A"
  eif g >= 80
      out "B"
  eif g >= 70
      out "C"
  else
      out "F"
  ```
- **Expected:**
  ```text
  C
  [exit status 0]
  ```
- **Actual:**
  ```text
  C
  [exit status 0]
  ```
- **Matches expectation:** yes

### 5. `eif_chain_falls_to_else` - PASS

- **Purpose:** No branch is true, so else runs
- **Run as:** source file `test/lab6/inputs/eif_chain_falls_to_else.ez`
- **Input:**
  ```text
  let g = 10
  if g >= 90
      out "A"
  eif g >= 80
      out "B"
  else
      out "F"
  ```
- **Expected:**
  ```text
  F
  [exit status 0]
  ```
- **Actual:**
  ```text
  F
  [exit status 0]
  ```
- **Matches expectation:** yes

### 6. `if_truthiness` - PASS

- **Purpose:** 0, "" and null are false; non-empty strings are true
- **Run as:** source file `test/lab6/inputs/if_truthiness.ez`
- **Input:**
  ```text
  if 0
      out "zero true"
  else
      out "zero false"
  if ""
      out "empty true"
  else
      out "empty false"
  if null
      out "null true"
  else
      out "null false"
  if "text"
      out "text true"
  ```
- **Expected:**
  ```text
  zero false
  empty false
  null false
  text true
  [exit status 0]
  ```
- **Actual:**
  ```text
  zero false
  empty false
  null false
  text true
  [exit status 0]
  ```
- **Matches expectation:** yes

### 7. `if_assigns_outer` - PASS

- **Purpose:** Assignment inside an if body changes the outer variable
- **Run as:** source file `test/lab6/inputs/if_assigns_outer.ez`
- **Input:**
  ```text
  let x = 1
  if true
      x = 2
  out x
  ```
- **Expected:**
  ```text
  2
  [exit status 0]
  ```
- **Actual:**
  ```text
  2
  [exit status 0]
  ```
- **Matches expectation:** yes

### 8. `if_nested` - PASS

- **Purpose:** An if inside an if
- **Run as:** source file `test/lab6/inputs/if_nested.ez`
- **Input:**
  ```text
  let a = 1
  let b = 2
  if a == 1
      if b == 2
          out "both"
  ```
- **Expected:**
  ```text
  both
  [exit status 0]
  ```
- **Actual:**
  ```text
  both
  [exit status 0]
  ```
- **Matches expectation:** yes

### 9. `declaration_inside_if_body` - PASS

- **Purpose:** A declaration in the indented body is allowed and scoped to the body
- **Run as:** source file `test/lab6/inputs/declaration_inside_if_body.ez`
- **Input:**
  ```text
  if true
      let a = 1
      out a
  ```
- **Expected:**
  ```text
  1
  [exit status 0]
  ```
- **Actual:**
  ```text
  1
  [exit status 0]
  ```
- **Matches expectation:** yes

### 10. `declaration_in_body_shadows` - PASS

- **Purpose:** A declaration in an if body shadows without changing the outer variable
- **Run as:** source file `test/lab6/inputs/declaration_in_body_shadows.ez`
- **Input:**
  ```text
  let a = "outer"
  if true
      let a = "inner"
      out a
  out a
  ```
- **Expected:**
  ```text
  inner
  outer
  [exit status 0]
  ```
- **Actual:**
  ```text
  inner
  outer
  [exit status 0]
  ```
- **Matches expectation:** yes

### 11. `dangling_else_inner` - PASS

- **Purpose:** else indented under the inner if belongs to the inner if
- **Run as:** source file `test/lab6/inputs/dangling_else_inner.ez`
- **Input:**
  ```text
  let a = true
  let b = false
  if a
      if b
          out "a and b"
      else
          out "a but not b"
  ```
- **Expected:**
  ```text
  a but not b
  [exit status 0]
  ```
- **Actual:**
  ```text
  a but not b
  [exit status 0]
  ```
- **Matches expectation:** yes

### 12. `dangling_else_inner_outer_false` - PASS

- **Purpose:** With the outer condition false, the inner else does not run
- **Run as:** source file `test/lab6/inputs/dangling_else_inner_outer_false.ez`
- **Input:**
  ```text
  let a = false
  let b = false
  if a
      if b
          out "a and b"
      else
          out "a but not b"
  out "end"
  ```
- **Expected:**
  ```text
  end
  [exit status 0]
  ```
- **Actual:**
  ```text
  end
  [exit status 0]
  ```
- **Matches expectation:** yes

### 13. `dangling_else_outer` - PASS

- **Purpose:** else at the outer indentation belongs to the outer if
- **Run as:** source file `test/lab6/inputs/dangling_else_outer.ez`
- **Input:**
  ```text
  let a = false
  let b = true
  if a
      if b
          out "inner"
  else
      out "outer else"
  ```
- **Expected:**
  ```text
  outer else
  [exit status 0]
  ```
- **Actual:**
  ```text
  outer else
  [exit status 0]
  ```
- **Matches expectation:** yes

### 14. `dangling_else_both` - PASS

- **Purpose:** Inner and outer else in the same program
- **Run as:** source file `test/lab6/inputs/dangling_else_both.ez`
- **Input:**
  ```text
  let a = true
  let b = false
  if a
      if b
          out 1
      else
          out 2
  else
      out 3
  ```
- **Expected:**
  ```text
  2
  [exit status 0]
  ```
- **Actual:**
  ```text
  2
  [exit status 0]
  ```
- **Matches expectation:** yes

### 15. `while_count` - PASS

- **Purpose:** A basic counting loop
- **Run as:** source file `test/lab6/inputs/while_count.ez`
- **Input:**
  ```text
  let i = 0
  while i < 3
      out i
      i = i + 1
  ```
- **Expected:**
  ```text
  0
  1
  2
  [exit status 0]
  ```
- **Actual:**
  ```text
  0
  1
  2
  [exit status 0]
  ```
- **Matches expectation:** yes

### 16. `while_never_runs` - PASS

- **Purpose:** A false condition never runs the body
- **Run as:** source file `test/lab6/inputs/while_never_runs.ez`
- **Input:**
  ```text
  while false
      out "never"
  out "done"
  ```
- **Expected:**
  ```text
  done
  [exit status 0]
  ```
- **Actual:**
  ```text
  done
  [exit status 0]
  ```
- **Matches expectation:** yes

### 17. `while_postfix` - PASS

- **Purpose:** i++ increments the variable
- **Run as:** source file `test/lab6/inputs/while_postfix.ez`
- **Input:**
  ```text
  let i = 0
  while i < 3
      i++
  out i
  ```
- **Expected:**
  ```text
  3
  [exit status 0]
  ```
- **Actual:**
  ```text
  3
  [exit status 0]
  ```
- **Matches expectation:** yes

### 18. `while_nested` - PASS

- **Purpose:** A loop inside a loop (multiplication table)
- **Run as:** source file `test/lab6/inputs/while_nested.ez`
- **Input:**
  ```text
  let i = 1
  while i <= 2
      let j = 1
      while j <= 3
          out i * j
          j++
      i++
  ```
- **Expected:**
  ```text
  1
  2
  3
  2
  4
  6
  [exit status 0]
  ```
- **Actual:**
  ```text
  1
  2
  3
  2
  4
  6
  [exit status 0]
  ```
- **Matches expectation:** yes

### 19. `while_with_logical_condition` - PASS

- **Purpose:** and / not in a loop condition
- **Run as:** source file `test/lab6/inputs/while_with_logical_condition.ez`
- **Input:**
  ```text
  let i = 0
  let found = false
  while i < 10 and not found
      i++
      if i * i > 20
          found = true
  out i
  ```
- **Expected:**
  ```text
  5
  [exit status 0]
  ```
- **Actual:**
  ```text
  5
  [exit status 0]
  ```
- **Matches expectation:** yes

### 20. `while_body_scope` - PASS

- **Purpose:** A variable declared in the body is fresh on every iteration
- **Run as:** source file `test/lab6/inputs/while_body_scope.ez`
- **Input:**
  ```text
  let i = 0
  while i < 3
      let t = i * 2
      out t
      i++
  ```
- **Expected:**
  ```text
  0
  2
  4
  [exit status 0]
  ```
- **Actual:**
  ```text
  0
  2
  4
  [exit status 0]
  ```
- **Matches expectation:** yes

### 21. `long_loop` - PASS

- **Purpose:** 20000 iterations run without trouble
- **Run as:** source file `test/lab6/inputs/long_loop.ez`
- **Input:**
  ```text
  let i = 0
  let s = 0
  while i < 20000
      s = s + i
      i++
  out s
  ```
- **Expected:**
  ```text
  199990000
  [exit status 0]
  ```
- **Actual:**
  ```text
  199990000
  [exit status 0]
  ```
- **Matches expectation:** yes

### 22. `for_basic` - PASS

- **Purpose:** for with initializer, condition and increment
- **Run as:** source file `test/lab6/inputs/for_basic.ez`
- **Input:**
  ```text
  for let i = 0, i < 3, i = i + 1
      out i
  ```
- **Expected:**
  ```text
  0
  1
  2
  [exit status 0]
  ```
- **Actual:**
  ```text
  0
  1
  2
  [exit status 0]
  ```
- **Matches expectation:** yes

### 23. `for_postfix_increment` - PASS

- **Purpose:** for with i++
- **Run as:** source file `test/lab6/inputs/for_postfix_increment.ez`
- **Input:**
  ```text
  for let i = 1, i <= 3, i++
      out i * 10
  ```
- **Expected:**
  ```text
  10
  20
  30
  [exit status 0]
  ```
- **Actual:**
  ```text
  10
  20
  30
  [exit status 0]
  ```
- **Matches expectation:** yes

### 24. `for_sum` - PASS

- **Purpose:** Accumulate into an outer variable
- **Run as:** source file `test/lab6/inputs/for_sum.ez`
- **Input:**
  ```text
  let sum = 0
  for let i = 1, i <= 5, i++
      sum = sum + i
  out sum
  ```
- **Expected:**
  ```text
  15
  [exit status 0]
  ```
- **Actual:**
  ```text
  15
  [exit status 0]
  ```
- **Matches expectation:** yes

### 25. `for_existing_variable` - PASS

- **Purpose:** The initializer can be an assignment to an existing variable
- **Run as:** source file `test/lab6/inputs/for_existing_variable.ez`
- **Input:**
  ```text
  let k = 0
  for k = 1, k < 4, k++
      out k
  out k
  ```
- **Expected:**
  ```text
  1
  2
  3
  4
  [exit status 0]
  ```
- **Actual:**
  ```text
  1
  2
  3
  4
  [exit status 0]
  ```
- **Matches expectation:** yes

### 26. `for_empty_initializer` - PASS

- **Purpose:** An empty initializer
- **Run as:** source file `test/lab6/inputs/for_empty_initializer.ez`
- **Input:**
  ```text
  let n = 0
  for , n < 2, n++
      out n
  ```
- **Expected:**
  ```text
  0
  1
  [exit status 0]
  ```
- **Actual:**
  ```text
  0
  1
  [exit status 0]
  ```
- **Matches expectation:** yes

### 27. `for_empty_increment` - PASS

- **Purpose:** An empty increment (the body changes the variable)
- **Run as:** source file `test/lab6/inputs/for_empty_increment.ez`
- **Input:**
  ```text
  for let i = 0, i < 2,
      out i
      i++
  ```
- **Expected:**
  ```text
  0
  1
  [exit status 0]
  ```
- **Actual:**
  ```text
  0
  1
  [exit status 0]
  ```
- **Matches expectation:** yes

### 28. `for_empty_condition_with_break` - PASS

- **Purpose:** An empty condition loops until break
- **Run as:** source file `test/lab6/inputs/for_empty_condition_with_break.ez`
- **Input:**
  ```text
  for let i = 0, , i++
      if i == 3
          break
      out i
  ```
- **Expected:**
  ```text
  0
  1
  2
  [exit status 0]
  ```
- **Actual:**
  ```text
  0
  1
  2
  [exit status 0]
  ```
- **Matches expectation:** yes

### 29. `for_empty_header` - PASS

- **Purpose:** for , , is an infinite loop (left with break)
- **Run as:** source file `test/lab6/inputs/for_empty_header.ez`
- **Input:**
  ```text
  for , ,
      out "once"
      break
  ```
- **Expected:**
  ```text
  once
  [exit status 0]
  ```
- **Actual:**
  ```text
  once
  [exit status 0]
  ```
- **Matches expectation:** yes

### 30. `for_nested` - PASS

- **Purpose:** A for inside a for
- **Run as:** source file `test/lab6/inputs/for_nested.ez`
- **Input:**
  ```text
  for let i = 1, i <= 2, i++
      for let j = 1, j <= 2, j++
          out i * 10 + j
  ```
- **Expected:**
  ```text
  11
  12
  21
  22
  [exit status 0]
  ```
- **Actual:**
  ```text
  11
  12
  21
  22
  [exit status 0]
  ```
- **Matches expectation:** yes

### 31. `for_body_declaration` - PASS

- **Purpose:** A declaration in the for body is fresh each iteration
- **Run as:** source file `test/lab6/inputs/for_body_declaration.ez`
- **Input:**
  ```text
  for let i = 0, i < 2, i++
      let sq = i * i
      out sq
  ```
- **Expected:**
  ```text
  0
  1
  [exit status 0]
  ```
- **Actual:**
  ```text
  0
  1
  [exit status 0]
  ```
- **Matches expectation:** yes

### 32. `desugar_for_full` - PASS

- **Purpose:** --stmts shows the for loop as a block with a while
- **Run as:** source file `test/lab6/inputs/desugar_for_full.ez` with `--stmts`
- **Input:**
  ```text
  for let i = 0, i < 3, i++
      out i
  ```
- **Expected:**
  ```text
  (block (var i 0) (while (< i 3) (block (block (print i)) (expression (post++ i)))))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (block (var i 0) (while (< i 3) (block (block (print i)) (expression (post++ i)))))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 33. `desugar_for_no_increment` - PASS

- **Purpose:** No increment: no extra expression statement
- **Run as:** source file `test/lab6/inputs/desugar_for_no_increment.ez` with `--stmts`
- **Input:**
  ```text
  for let i = 0, i < 3,
      out i
  ```
- **Expected:**
  ```text
  (block (var i 0) (while (< i 3) (block (print i))))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (block (var i 0) (while (< i 3) (block (print i))))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 34. `desugar_for_no_initializer` - PASS

- **Purpose:** No initializer: no outer block
- **Run as:** source file `test/lab6/inputs/desugar_for_no_initializer.ez` with `--stmts`
- **Input:**
  ```text
  for , n < 3, n++
      out n
  ```
- **Expected:**
  ```text
  (while (< n 3) (block (block (print n)) (expression (post++ n))))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (while (< n 3) (block (block (print n)) (expression (post++ n))))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 35. `desugar_for_empty` - PASS

- **Purpose:** No condition becomes while true
- **Run as:** source file `test/lab6/inputs/desugar_for_empty.ez` with `--stmts`
- **Input:**
  ```text
  for , ,
      break
  ```
- **Expected:**
  ```text
  (while true (block (break)))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (while true (block (break)))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 36. `stmts_if_chain` - PASS

- **Purpose:** --stmts shows eif as an if nested in the else branch
- **Run as:** source file `test/lab6/inputs/stmts_if_chain.ez` with `--stmts`
- **Input:**
  ```text
  if a
      out 1
  eif b
      out 2
  else
      out 3
  ```
- **Expected:**
  ```text
  (if a (block (print 1)) (if b (block (print 2)) (block (print 3))))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (if a (block (print 1)) (if b (block (print 2)) (block (print 3))))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 37. `stmts_while` - PASS

- **Purpose:** --stmts shows while
- **Run as:** source file `test/lab6/inputs/stmts_while.ez` with `--stmts`
- **Input:**
  ```text
  while a
      break
  ```
- **Expected:**
  ```text
  (while a (block (break)))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (while a (block (break)))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 38. `logical_values` - PASS

- **Purpose:** and / or return one of their operands
- **Run as:** source file `test/lab6/inputs/logical_values.ez`
- **Input:**
  ```text
  out 1 and 2
  out 0 or 3
  out null or "x"
  out false and 1
  ```
- **Expected:**
  ```text
  2
  3
  x
  false
  [exit status 0]
  ```
- **Actual:**
  ```text
  2
  3
  x
  false
  [exit status 0]
  ```
- **Matches expectation:** yes

### 39. `logical_mixed_expression` - PASS

- **Purpose:** One expression using both and and or
- **Run as:** source file `test/lab6/inputs/logical_mixed_expression.ez`
- **Input:**
  ```text
  let a = 5
  let b = 0
  out a > 3 and b == 0 or a < 0
  ```
- **Expected:**
  ```text
  true
  [exit status 0]
  ```
- **Actual:**
  ```text
  true
  [exit status 0]
  ```
- **Matches expectation:** yes

### 40. `logical_precedence` - PASS

- **Purpose:** and binds tighter than or; parentheses override
- **Run as:** source file `test/lab6/inputs/logical_precedence.ez`
- **Input:**
  ```text
  out true or false and false
  out (true or false) and false
  ```
- **Expected:**
  ```text
  true
  false
  [exit status 0]
  ```
- **Actual:**
  ```text
  true
  false
  [exit status 0]
  ```
- **Matches expectation:** yes

### 41. `logical_short_circuit_and` - PASS

- **Purpose:** The right side of and is skipped when the left is false
- **Run as:** source file `test/lab6/inputs/logical_short_circuit_and.ez`
- **Input:**
  ```text
  let n = 0
  false and (n = 1)
  out n
  true and (n = 2)
  out n
  ```
- **Expected:**
  ```text
  0
  2
  [exit status 0]
  ```
- **Actual:**
  ```text
  0
  2
  [exit status 0]
  ```
- **Matches expectation:** yes

### 42. `logical_short_circuit_or` - PASS

- **Purpose:** The right side of or is skipped when the left is true
- **Run as:** source file `test/lab6/inputs/logical_short_circuit_or.ez`
- **Input:**
  ```text
  let n = 0
  true or (n = 1)
  out n
  false or (n = 2)
  out n
  ```
- **Expected:**
  ```text
  0
  2
  [exit status 0]
  ```
- **Actual:**
  ```text
  0
  2
  [exit status 0]
  ```
- **Matches expectation:** yes

### 43. `logical_in_if` - PASS

- **Purpose:** and / or in an if condition
- **Run as:** source file `test/lab6/inputs/logical_in_if.ez`
- **Input:**
  ```text
  let a = 5
  if a > 1 and a < 10
      out "in range"
  if a < 0 or a > 100
      out "out of range"
  else
      out "not extreme"
  ```
- **Expected:**
  ```text
  in range
  not extreme
  [exit status 0]
  ```
- **Actual:**
  ```text
  in range
  not extreme
  [exit status 0]
  ```
- **Matches expectation:** yes

### 44. `break_in_while` - PASS

- **Purpose:** break leaves the loop; the next statement runs
- **Run as:** source file `test/lab6/inputs/break_in_while.ez`
- **Input:**
  ```text
  let i = 0
  while true
      i++
      if i == 3
          break
      out i
  out "done"
  ```
- **Expected:**
  ```text
  1
  2
  done
  [exit status 0]
  ```
- **Actual:**
  ```text
  1
  2
  done
  [exit status 0]
  ```
- **Matches expectation:** yes

### 45. `break_inner_loop_only` - PASS

- **Purpose:** break only leaves the nearest loop
- **Run as:** source file `test/lab6/inputs/break_inner_loop_only.ez`
- **Input:**
  ```text
  for let i = 0, i < 2, i++
      for let j = 0, j < 5, j++
          if j == 1
              break
          out i * 10 + j
      out "end inner"
  ```
- **Expected:**
  ```text
  0
  end inner
  10
  end inner
  [exit status 0]
  ```
- **Actual:**
  ```text
  0
  end inner
  10
  end inner
  [exit status 0]
  ```
- **Matches expectation:** yes

### 46. `break_through_nested_blocks` - PASS

- **Purpose:** break exits several nested if blocks at once
- **Run as:** source file `test/lab6/inputs/break_through_nested_blocks.ez`
- **Input:**
  ```text
  let n = 0
  while true
      n++
      if n > 1
          if n == 3
              break
      out n
  out n
  ```
- **Expected:**
  ```text
  1
  2
  3
  [exit status 0]
  ```
- **Actual:**
  ```text
  1
  2
  3
  [exit status 0]
  ```
- **Matches expectation:** yes

### 47. `break_restores_scope` - PASS

- **Purpose:** After break the outer scope is active again
- **Run as:** source file `test/lab6/inputs/break_restores_scope.ez`
- **Input:**
  ```text
  let x = "outer"
  while true
      let x = "inner"
      break
  out x
  ```
- **Expected:**
  ```text
  outer
  [exit status 0]
  ```
- **Actual:**
  ```text
  outer
  [exit status 0]
  ```
- **Matches expectation:** yes

### 48. `break_skips_for_increment` - PASS

- **Purpose:** break in a for loop skips the increment
- **Run as:** source file `test/lab6/inputs/break_skips_for_increment.ez`
- **Input:**
  ```text
  let i = 0
  for , i < 10, i++
      if i == 2
          break
  out i
  ```
- **Expected:**
  ```text
  2
  [exit status 0]
  ```
- **Actual:**
  ```text
  2
  [exit status 0]
  ```
- **Matches expectation:** yes

### 49. `break_outside_loop` - PASS

- **Purpose:** break with no loop
- **Run as:** source file `test/lab6/inputs/break_outside_loop.ez`
- **Input:**
  ```text
  break
  ```
- **Expected:**
  ```text
  [line 1, col 1] Error at 'break': 'break' outside of a loop.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 1] Error at 'break': 'break' outside of a loop.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 50. `break_in_if_outside_loop` - PASS

- **Purpose:** break inside an if, but no loop
- **Run as:** source file `test/lab6/inputs/break_in_if_outside_loop.ez`
- **Input:**
  ```text
  if true
      break
  ```
- **Expected:**
  ```text
  [line 2, col 5] Error at 'break': 'break' outside of a loop.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 5] Error at 'break': 'break' outside of a loop.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 51. `break_after_loop_ends` - PASS

- **Purpose:** break after the loop body has ended
- **Run as:** source file `test/lab6/inputs/break_after_loop_ends.ez`
- **Input:**
  ```text
  while false
      out 1
  break
  ```
- **Expected:**
  ```text
  [line 3, col 1] Error at 'break': 'break' outside of a loop.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 3, col 1] Error at 'break': 'break' outside of a loop.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 52. `break_trailing_tokens` - PASS

- **Purpose:** Junk after break
- **Run as:** source file `test/lab6/inputs/break_trailing_tokens.ez`
- **Input:**
  ```text
  while true
      break 1
  ```
- **Expected:**
  ```text
  [line 2, col 11] Error at '1': Expected end of line after 'break'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 11] Error at '1': Expected end of line after 'break'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 53. `continue_not_supported` - PASS

- **Purpose:** continue is reserved but not implemented
- **Run as:** source file `test/lab6/inputs/continue_not_supported.ez`
- **Input:**
  ```text
  while true
      continue
  ```
- **Expected:**
  ```text
  [line 2, col 5] Error at 'continue': 'continue' is not supported yet.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 5] Error at 'continue': 'continue' is not supported yet.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 54. `if_missing_condition` - PASS

- **Purpose:** if with no condition
- **Run as:** source file `test/lab6/inputs/if_missing_condition.ez`
- **Input:**
  ```text
  if
      out 1
  ```
- **Expected:**
  ```text
  [line 1, col 3] Error at end of line: Missing condition after 'if'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 3] Error at end of line: Missing condition after 'if'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 55. `while_missing_condition` - PASS

- **Purpose:** while with no condition
- **Run as:** source file `test/lab6/inputs/while_missing_condition.ez`
- **Input:**
  ```text
  while
      out 1
  ```
- **Expected:**
  ```text
  [line 1, col 6] Error at end of line: Missing condition after 'while'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 6] Error at end of line: Missing condition after 'while'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 56. `eif_missing_condition` - PASS

- **Purpose:** eif with no condition
- **Run as:** source file `test/lab6/inputs/eif_missing_condition.ez`
- **Input:**
  ```text
  if true
      out 1
  eif
      out 2
  ```
- **Expected:**
  ```text
  [line 3, col 4] Error at end of line: Missing condition after 'eif'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 3, col 4] Error at end of line: Missing condition after 'eif'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 57. `if_unclosed_paren` - PASS

- **Purpose:** ( in an if condition is never closed
- **Run as:** source file `test/lab6/inputs/if_unclosed_paren.ez`
- **Input:**
  ```text
  if (x > 1
      out 1
  ```
- **Expected:**
  ```text
  [line 1, col 10] Error at end of line: Expected ')' after expression.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 10] Error at end of line: Expected ')' after expression.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 58. `if_extra_close_paren` - PASS

- **Purpose:** One ) too many after an if condition
- **Run as:** source file `test/lab6/inputs/if_extra_close_paren.ez`
- **Input:**
  ```text
  if (x > 1))
      out 1
  ```
- **Expected:**
  ```text
  [line 1, col 11] Error at ')': Unexpected ')' after the 'if' condition: no matching '('.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 11] Error at ')': Unexpected ')' after the 'if' condition: no matching '('.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 59. `while_unclosed_paren` - PASS

- **Purpose:** ( in a while condition is never closed
- **Run as:** source file `test/lab6/inputs/while_unclosed_paren.ez`
- **Input:**
  ```text
  while (n < 3
      out n
  ```
- **Expected:**
  ```text
  [line 1, col 13] Error at end of line: Expected ')' after expression.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 13] Error at end of line: Expected ')' after expression.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 60. `while_extra_close_paren` - PASS

- **Purpose:** A ) with no ( after a while condition
- **Run as:** source file `test/lab6/inputs/while_extra_close_paren.ez`
- **Input:**
  ```text
  while n < 3)
      out n
  ```
- **Expected:**
  ```text
  [line 1, col 12] Error at ')': Unexpected ')' after the 'while' condition: no matching '('.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 12] Error at ')': Unexpected ')' after the 'while' condition: no matching '('.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 61. `if_missing_block` - PASS

- **Purpose:** No indented body after if
- **Run as:** source file `test/lab6/inputs/if_missing_block.ez`
- **Input:**
  ```text
  if true
  out 1
  ```
- **Expected:**
  ```text
  [line 2, col 1] Error at 'out': Expected an indented block after the 'if' condition.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 1] Error at 'out': Expected an indented block after the 'if' condition.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 62. `while_missing_block_at_eof` - PASS

- **Purpose:** The file ends right after a while header
- **Run as:** source file `test/lab6/inputs/while_missing_block_at_eof.ez`
- **Input:**
  ```text
  while true
  ```
- **Expected:**
  ```text
  [line 2, col 1] Error at end of input: Expected an indented block after the 'while' condition.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 1] Error at end of input: Expected an indented block after the 'while' condition.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 63. `declaration_body_same_line` - PASS

- **Purpose:** A declaration as an unbraced one-line if body
- **Run as:** source file `test/lab6/inputs/declaration_body_same_line.ez`
- **Input:**
  ```text
  if true let a = 1
  ```
- **Expected:**
  ```text
  [line 1, col 9] Error at 'let': A variable declaration cannot be the body of 'if' on the same line; put it on its own indented line.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 9] Error at 'let': A variable declaration cannot be the body of 'if' on the same line; put it on its own indented line.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 64. `statement_body_same_line` - PASS

- **Purpose:** Any same-line body is rejected
- **Run as:** source file `test/lab6/inputs/statement_body_same_line.ez`
- **Input:**
  ```text
  while true out 1
  ```
- **Expected:**
  ```text
  [line 1, col 12] Error at 'out': Expected end of line after the 'while' condition: the body must be an indented block on the next line.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 12] Error at 'out': Expected end of line after the 'while' condition: the body must be an indented block on the next line.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 65. `else_without_if` - PASS

- **Purpose:** else with no if
- **Run as:** source file `test/lab6/inputs/else_without_if.ez`
- **Input:**
  ```text
  else
      out 1
  ```
- **Expected:**
  ```text
  [line 1, col 1] Error at 'else': 'else' without a matching 'if' at this indentation.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 1] Error at 'else': 'else' without a matching 'if' at this indentation.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 66. `eif_without_if` - PASS

- **Purpose:** eif with no if
- **Run as:** source file `test/lab6/inputs/eif_without_if.ez`
- **Input:**
  ```text
  eif true
      out 1
  ```
- **Expected:**
  ```text
  [line 1, col 1] Error at 'eif': 'eif' without a matching 'if' at this indentation.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 1] Error at 'eif': 'eif' without a matching 'if' at this indentation.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 67. `else_with_condition` - PASS

- **Purpose:** else takes no condition
- **Run as:** source file `test/lab6/inputs/else_with_condition.ez`
- **Input:**
  ```text
  if true
      out 1
  else true
      out 2
  ```
- **Expected:**
  ```text
  [line 3, col 6] Error at 'true': Expected end of line after 'else': the body must be an indented block on the next line.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 3, col 6] Error at 'true': Expected end of line after 'else': the body must be an indented block on the next line.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 68. `errors_in_two_headers` - PASS

- **Purpose:** Both bad headers are reported
- **Run as:** source file `test/lab6/inputs/errors_in_two_headers.ez`
- **Input:**
  ```text
  if
      out 1
  while
      out 2
  ```
- **Expected:**
  ```text
  [line 1, col 3] Error at end of line: Missing condition after 'if'.
  [line 3, col 6] Error at end of line: Missing condition after 'while'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 3] Error at end of line: Missing condition after 'if'.
  [line 3, col 6] Error at end of line: Missing condition after 'while'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 69. `error_inside_loop_body` - PASS

- **Purpose:** A bad statement inside a loop body
- **Run as:** source file `test/lab6/inputs/error_inside_loop_body.ez`
- **Input:**
  ```text
  while true
      let
  ```
- **Expected:**
  ```text
  [line 2, col 8] Error at end of line: Expect variable name after 'let'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 8] Error at end of line: Expect variable name after 'let'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 70. `for_missing_header` - PASS

- **Purpose:** for with nothing after it
- **Run as:** source file `test/lab6/inputs/for_missing_header.ez`
- **Input:**
  ```text
  for
      out 1
  ```
- **Expected:**
  ```text
  [line 1, col 4] Error at end of line: Missing for-loop header: expected 'for initializer, condition, increment'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 4] Error at end of line: Missing for-loop header: expected 'for initializer, condition, increment'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 71. `for_missing_first_comma` - PASS

- **Purpose:** Only an initializer
- **Run as:** source file `test/lab6/inputs/for_missing_first_comma.ez`
- **Input:**
  ```text
  for let i = 0
      out i
  ```
- **Expected:**
  ```text
  [line 1, col 14] Error at end of line: Expected ',' after the for-loop initializer.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 14] Error at end of line: Expected ',' after the for-loop initializer.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 72. `for_missing_second_comma` - PASS

- **Purpose:** Initializer and condition only
- **Run as:** source file `test/lab6/inputs/for_missing_second_comma.ez`
- **Input:**
  ```text
  for let i = 0, i < 3
      out i
  ```
- **Expected:**
  ```text
  [line 1, col 21] Error at end of line: Expected ',' after the for-loop condition.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 21] Error at end of line: Expected ',' after the for-loop condition.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 73. `for_unclosed_paren` - PASS

- **Purpose:** ( in the for condition is never closed
- **Run as:** source file `test/lab6/inputs/for_unclosed_paren.ez`
- **Input:**
  ```text
  for let i = 0, (i < 3, i++
      out i
  ```
- **Expected:**
  ```text
  [line 1, col 22] Error at ',': Expected ')' after expression.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 22] Error at ',': Expected ')' after expression.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 74. `for_extra_close_paren_condition` - PASS

- **Purpose:** A ) with no ( after the for condition
- **Run as:** source file `test/lab6/inputs/for_extra_close_paren_condition.ez`
- **Input:**
  ```text
  for let i = 0, i < 3), i++
      out i
  ```
- **Expected:**
  ```text
  [line 1, col 21] Error at ')': Unexpected ')' after the for-loop condition: no matching '('.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 21] Error at ')': Unexpected ')' after the for-loop condition: no matching '('.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 75. `for_extra_close_paren_header` - PASS

- **Purpose:** A ) with no ( after the for increment
- **Run as:** source file `test/lab6/inputs/for_extra_close_paren_header.ez`
- **Input:**
  ```text
  for let i = 0, i < 3, i++)
      out i
  ```
- **Expected:**
  ```text
  [line 1, col 26] Error at ')': Unexpected ')' after the 'for' header: no matching '('.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 26] Error at ')': Unexpected ')' after the 'for' header: no matching '('.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 76. `for_lox_style_parentheses` - PASS

- **Purpose:** A Lox-style parenthesized header is not Eezee syntax
- **Run as:** source file `test/lab6/inputs/for_lox_style_parentheses.ez`
- **Input:**
  ```text
  for (let i = 0, i < 3, i++)
      out i
  ```
- **Expected:**
  ```text
  [line 1, col 6] Error at 'let': Expect expression.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 6] Error at 'let': Expect expression.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 77. `for_in_not_supported` - PASS

- **Purpose:** for ... in is reserved but not implemented
- **Run as:** source file `test/lab6/inputs/for_in_not_supported.ez`
- **Input:**
  ```text
  for x in nums
      out x
  ```
- **Expected:**
  ```text
  [line 1, col 5] Error at 'x': 'for ... in' loops are not supported yet; use 'for initializer, condition, increment'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 5] Error at 'x': 'for ... in' loops are not supported yet; use 'for initializer, condition, increment'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 78. `for_missing_block` - PASS

- **Purpose:** No indented body after for
- **Run as:** source file `test/lab6/inputs/for_missing_block.ez`
- **Input:**
  ```text
  for let i = 0, i < 3, i++
  out i
  ```
- **Expected:**
  ```text
  [line 2, col 1] Error at 'out': Expected an indented block after the 'for' header.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 1] Error at 'out': Expected an indented block after the 'for' header.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 79. `while_runtime_error_in_body` - PASS

- **Purpose:** Output before the error still appears; the loop stops
- **Run as:** source file `test/lab6/inputs/while_runtime_error_in_body.ez`
- **Input:**
  ```text
  let i = 0
  while i < 3
      out i
      out nope
  ```
- **Expected:**
  ```text
  0
  [line 4, col 9] Runtime error at 'nope': Undefined variable 'nope'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  0
  [line 4, col 9] Runtime error at 'nope': Undefined variable 'nope'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 80. `for_variable_scoped_to_loop` - PASS

- **Purpose:** The for variable is not visible after the loop
- **Run as:** source file `test/lab6/inputs/for_variable_scoped_to_loop.ez`
- **Input:**
  ```text
  for let i = 0, i < 2, i++
      out i
  out i
  ```
- **Expected:**
  ```text
  0
  1
  [line 3, col 5] Runtime error at 'i': Undefined variable 'i'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  0
  1
  [line 3, col 5] Runtime error at 'i': Undefined variable 'i'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 81. `if_body_variable_gone` - PASS

- **Purpose:** A variable declared in an if body is gone after it
- **Run as:** source file `test/lab6/inputs/if_body_variable_gone.ez`
- **Input:**
  ```text
  if true
      let a = 1
  out a
  ```
- **Expected:**
  ```text
  [line 3, col 5] Runtime error at 'a': Undefined variable 'a'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 3, col 5] Runtime error at 'a': Undefined variable 'a'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 82. `while_condition_runtime_error` - PASS

- **Purpose:** The condition itself fails
- **Run as:** source file `test/lab6/inputs/while_condition_runtime_error.ez`
- **Input:**
  ```text
  while nope
      out 1
  ```
- **Expected:**
  ```text
  [line 1, col 7] Runtime error at 'nope': Undefined variable 'nope'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 7] Runtime error at 'nope': Undefined variable 'nope'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 83. `postfix_on_string` - PASS

- **Purpose:** ++ needs a number
- **Run as:** source file `test/lab6/inputs/postfix_on_string.ez`
- **Input:**
  ```text
  let s = "a"
  s++
  ```
- **Expected:**
  ```text
  [line 2, col 2] Runtime error at '++': Operands must be numbers (true and false count as 1 and 0).
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 2] Runtime error at '++': Operands must be numbers (true and false count as 1 and 0).
  [exit status 65]
  ```
- **Matches expectation:** yes

### 84. `repl_if_else_paste` - PASS

- **Purpose:** :paste runs an if / else block
- **Run as:** interactive
- **Input:**
  ```text
  :paste
  if true
      out "yes"
  else
      out "no"
  ```
- **Expected:**
  ```text
  stdout: yes
  ```
- **Actual:**
  ```text
  stdout: yes
  ```
- **Matches expectation:** yes

### 85. `repl_while_paste` - PASS

- **Purpose:** A while loop updates a variable from an earlier line
- **Run as:** interactive
- **Input:**
  ```text
  let n = 0
  :paste
  while n < 3
      n++
  
  out n
  ```
- **Expected:**
  ```text
  stdout: 3
  ```
- **Actual:**
  ```text
  stdout: 3
  ```
- **Matches expectation:** yes

### 86. `repl_for_paste` - PASS

- **Purpose:** :paste runs a for loop
- **Run as:** interactive
- **Input:**
  ```text
  :paste
  for let i = 0, i < 3, i++
      out i
  ```
- **Expected:**
  ```text
  stdout: 0 | 1 | 2
  ```
- **Actual:**
  ```text
  stdout: 0 | 1 | 2
  ```
- **Matches expectation:** yes

### 87. `repl_break_outside_then_ok` - PASS

- **Purpose:** break at the prompt is an error; the session continues
- **Run as:** interactive
- **Input:**
  ```text
  break
  out 1
  ```
- **Expected:**
  ```text
  stdout: 1
  stderr: [line 1, col 1] Error at 'break': 'break' outside of a loop.
  ```
- **Actual:**
  ```text
  stdout: 1
  stderr: [line 1, col 1] Error at 'break': 'break' outside of a loop.
  ```
- **Matches expectation:** yes

### 88. `repl_header_without_block` - PASS

- **Purpose:** A one-line if header is an error; the session continues
- **Run as:** interactive
- **Input:**
  ```text
  if true
  out 2
  ```
- **Expected:**
  ```text
  stdout: 2
  stderr: [line 1, col 8] Error at end of input: Expected an indented block after the 'if' condition.
  ```
- **Actual:**
  ```text
  stdout: 2
  stderr: [line 1, col 8] Error at end of input: Expected an indented block after the 'if' condition.
  ```
- **Matches expectation:** yes

### 89. `repl_break_in_paste` - PASS

- **Purpose:** break inside a pasted loop works
- **Run as:** interactive
- **Input:**
  ```text
  :paste
  while true
      out 5
      break
  
  out 6
  ```
- **Expected:**
  ```text
  stdout: 5 | 6
  ```
- **Actual:**
  ```text
  stdout: 5 | 6
  ```
- **Matches expectation:** yes

## Known Limitations

- `for x in list` and `continue` are reserved words but report "not supported yet". Both depend on features Eezee does not have yet (list indexing at runtime, and a way for `continue` to still run a desugared `for` increment).
- `i++` works on variables only. On a list element it reports "not supported yet", because indexing does not run yet.
- `if` and `while` conditions may contain assignment (`if x = 1`), because Lab 5 made assignment an expression.
- After a syntax error in a header, the indented body below it is still parsed as a plain block, and so an `else` below it can add a second, follow-on error.
- Numbers are exact fractions (midterm), so `out 7 / 2` prints `7/2`.
- No tests are failing.
<!-- end AI code -->

## Extra Credit Request

I am requesting extra credit for the following feature:

1. `break` statements. Syntax error when used outside a loop, exits the nearest enclosing loop at runtime through nested blocks and `if` statements, and skips the increment of a desugared `for`

Tests:

> break_in_while, break_inner_loop_only, break_through_nested_blocks, break_restores_scope, break_skips_for_increment, break_outside_loop, break_in_if_outside_loop, break_after_loop_ends, break_trailing_tokens, repl_break_outside_then_ok, repl_break_in_paste 