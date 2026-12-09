# Lab05 - Variables

Adds variable declaration, access and assignemnt, block scope, and error handling.

## Syntax 

```
program -> declaration* EOF ;
declaration -> var_decl | statement ;
var_decl -> "let" IDENTIFIER ( "=" expression )? NEWLINE ;
statement -> "out" expression NEWLINE | block | expression NEWLINE ;
block -> INDENT declaration* DEDENT ;
expression -> assignment ;
assignment -> INDENTIFIER "=" assignemnt | logic_or ;
```

- **Declaration:** `let x = 5` or `let x`.
- **Access:**  A bare name, like `x`, is a `Variable` expression.
- **Assignment:** `x = 6`. Its an expression so it returns the assigned value and chains right to left. 
- **Block:** No braces, so a block is a group of lines indented deeper then the line before it, like Python. The scanner already produces `INDENT` and `DEDENT`, the parser returns them into a `Block`, and each block gets its own scope. 

## Scope Example

Rewritten textbook program ([test/lab5/inputs/textbook_scope.ez](../test/lab5/inputs/textbook_scope.ez)):

`textbook_scope.ez`
```
let a = "global a"
let b = "global b"
let c = "global c"
    let a = "outer a"
    let b = "outer b"
        let a = "inner a"
        out a
        out b
        out c
    out a
    out b
    out c
out a
out b
out c
```

```
$ python src/eezee.py test/lab5/inputs/textbook_scope.ez
inner a
outer b
global c
outer a
outer b
global c
global a
global b
global c
```

The three scopes are the global scope (`a b c`), the outer block (its own `a b`), and the inner block (its own `a`). Each `let` writes only to the scopoe its in, so the inner `a` and outer `a` shadow the names outside and never change them. It searches the current scope, then moves to the parent scope.

- Starting at the inner block, `a` is found in the inner scope, so it prints `inner a`. `b` is not in the inner scope, so it goes outward and finds the outer blocks `b` (`outer b`). `c` is only global, so `global c` is found. 
- After inner block ends its enviroment, it is thrown away. In the outer block, `a` is `outer a`, `b` is `outer b`, and `c` is still `global c`.
- After the outer block ends only the globals are left: `global a`, `global b`, and `global c`. The shadowing never touched them.

```python
let a = "global a"
let b = "global b"
let c = "global c"
    let a = "outer a"
    let b = "outer b"
        let a = "inner a"
        out a               # finds "inner a" inside block
        out b               # no b inside block, goes outward and finds "outer b"
        out c               # no c inside block, no c inside outer block, finds "global c"
    out a                   # finds "outer a" inside block
    out b                   # finds "outer b" inside block
    out c                   # no c inside block, goes outward and finds "global c" 
out a                       # finds "global a" inside block
out b                       # finds "global b" inside block
out c                       # finds "global c" inside block
```

<!--- start AI code --->
## Design Choices

| Question | Choice | Why |
| --- | --- | --- |
| Access before declaration | Runtime error: `Undefined variable 'x'.` | The name does not exist in any scope yet. It is a runtime error (not a syntax error) so that later function bodies can refer to names declared after them |
| Missing initializer | Allowed: `let x` sets `x` to `null` | Matches Lox, and `null` already exists in the language. A variable always has a value, so there is no "uninitialized" state to track |
| Redeclaration | Runtime error in the same scope: `Variable 'x' is already declared in this scope.` Shadowing in an inner block is fine | Catches typos and accidental overwrites. To change a variable, assign with `x = ...`. The same rule applies in the interactive prompt |
| Assignment to an undeclared name | Runtime error: `Undefined variable 'x'. Declare it with 'let' first.` | Assignment never creates a variable, so a typo can't silently make a new one |
| Initializer scope | The initializer runs before the new name exists, so `let a = a` reads an outer `a` (or fails if there is none) | Same as Lox |
| Scope | Lexical, block level. A block makes a new `Environment` whose parent is the surrounding one. Lookup and assignment walk outward; `let` only ever writes to the current scope | Required by the lab |
| Leaving a block | The environment is restored in a `finally`, even after a runtime error | The interactive prompt keeps working in the outer scope after an error in a block |
| Interactive mode | One interpreter lives for the whole session, so variables stay between lines | Otherwise `let x = 1` then `out x` could never work |
| Assignment target | Only a plain variable name | The lab requires it. `a[0] = 1` is not supported yet (indexing is not evaluated yet either) |
<!--- end AI code --->

## Demonstrations

### Declaration, Access, Assignment

```
let a = 1
let b = a + 2
out b
b = b * 2
out b
let c
out c
```

```
$ python src/eezee.py test/lab5/demo.ez
3
6
null
```

```
$ python src/eezee.py --stmts test/lab5/demo.ez
(var a 1)
(var b (+ a 2))
(print b)
(expression (assign b (* b 2)))
(print b)
(var c)
(print c)
```

Other examples in testing results: `assign_is_expression`, `assign_chain_right_assoc`, `assign_changes_type`, `shadow_does_not_change_outer`, `block_assigns_outer`, `nested_blocks`, `repl_variables_persist`.

<!-- start AI code -->

## Setup and Running

*Running from the repository root.*

```bash
# Run a program
python src/eezee.py path/to/program.ez

# Interactive mode (variables stay between lines; :paste for an indented block)
python src/eezee.py

# Show how a program parsed
python src/eezee.py --stmts path/to/program.ez

# Lab 5 tests (exit status 0 means everything passed)
python test/lab5/run_tests.py

# Print the "Test Results" section below as Markdown
python test/lab5/run_tests.py --markdown

# Earlier suites still pass
python test/lab1/run_tests.py
python test/lab2/run_tests.py
python test/lab3/run_tests.py

# Regenerate the AST node classes (now includes Assign)
python src/ast_generate.py
```

## Test Results

**51/51 tests passed.**

### 1. `declare_and_access` - PASS

- **Purpose:** Declare with an initializer, then read it
- **Run as:** source file `test/lab5/inputs/declare_and_access.ez`
- **Input:**
  ```text
  let x = 5
  out x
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

### 2. `declare_expression` - PASS

- **Purpose:** Initializer can be any expression
- **Run as:** source file `test/lab5/inputs/declare_expression.ez`
- **Input:**
  ```text
  let x = 1 + 2 * 3
  out x
  ```
- **Expected:**
  ```text
  7
  [exit status 0]
  ```
- **Actual:**
  ```text
  7
  [exit status 0]
  ```
- **Matches expectation:** yes

### 3. `missing_initializer_is_null` - PASS

- **Purpose:** `let x` with no initializer defaults to null
- **Run as:** source file `test/lab5/inputs/missing_initializer_is_null.ez`
- **Input:**
  ```text
  let x
  out x
  ```
- **Expected:**
  ```text
  null
  [exit status 0]
  ```
- **Actual:**
  ```text
  null
  [exit status 0]
  ```
- **Matches expectation:** yes

### 4. `assign_changes_value` - PASS

- **Purpose:** Assignment replaces the value
- **Run as:** source file `test/lab5/inputs/assign_changes_value.ez`
- **Input:**
  ```text
  let x = 1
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

### 5. `assign_uses_old_value` - PASS

- **Purpose:** Right side sees the old value
- **Run as:** source file `test/lab5/inputs/assign_uses_old_value.ez`
- **Input:**
  ```text
  let x = 1
  x = x + 10
  out x
  ```
- **Expected:**
  ```text
  11
  [exit status 0]
  ```
- **Actual:**
  ```text
  11
  [exit status 0]
  ```
- **Matches expectation:** yes

### 6. `assign_is_expression` - PASS

- **Purpose:** Assignment yields the assigned value
- **Run as:** source file `test/lab5/inputs/assign_is_expression.ez`
- **Input:**
  ```text
  let x = 0
  out (x = 4)
  out x
  ```
- **Expected:**
  ```text
  4
  4
  [exit status 0]
  ```
- **Actual:**
  ```text
  4
  4
  [exit status 0]
  ```
- **Matches expectation:** yes

### 7. `assign_chain_right_assoc` - PASS

- **Purpose:** a = b = 3 assigns right to left
- **Run as:** source file `test/lab5/inputs/assign_chain_right_assoc.ez`
- **Input:**
  ```text
  let a
  let b
  a = b = 3
  out a
  out b
  ```
- **Expected:**
  ```text
  3
  3
  [exit status 0]
  ```
- **Actual:**
  ```text
  3
  3
  [exit status 0]
  ```
- **Matches expectation:** yes

### 8. `assign_changes_type` - PASS

- **Purpose:** Variables are dynamically typed
- **Run as:** source file `test/lab5/inputs/assign_changes_type.ez`
- **Input:**
  ```text
  let x = 1
  x = "hi"
  out x
  ```
- **Expected:**
  ```text
  hi
  [exit status 0]
  ```
- **Actual:**
  ```text
  hi
  [exit status 0]
  ```
- **Matches expectation:** yes

### 9. `variable_in_expression` - PASS

- **Purpose:** Variables work inside larger expressions
- **Run as:** source file `test/lab5/inputs/variable_in_expression.ez`
- **Input:**
  ```text
  let a = 2
  let b = 3
  out a * b + 1
  ```
- **Expected:**
  ```text
  7
  [exit status 0]
  ```
- **Actual:**
  ```text
  7
  [exit status 0]
  ```
- **Matches expectation:** yes

### 10. `initializer_sees_outer` - PASS

- **Purpose:** `let a = a` reads the OUTER a, not the new one
- **Run as:** source file `test/lab5/inputs/initializer_sees_outer.ez`
- **Input:**
  ```text
  let a = "outer"
      let a = a
      out a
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

### 11. `expression_statement_assign` - PASS

- **Purpose:** A bare assignment is a statement
- **Run as:** source file `test/lab5/inputs/expression_statement_assign.ez`
- **Input:**
  ```text
  let x = 1
  x = 2
  ```
- **Expected:**
  ```text
  [exit status 0]
  ```
- **Actual:**
  ```text
  [exit status 0]
  ```
- **Matches expectation:** yes

### 12. `textbook_scope` - PASS

- **Purpose:** The textbook block scope program
- **Run as:** source file `test/lab5/inputs/textbook_scope.ez`
- **Input:**
  ```text
  let a = "global a"
  let b = "global b"
  let c = "global c"
      let a = "outer a"
      let b = "outer b"
          let a = "inner a"
          out a
          out b
          out c
      out a
      out b
      out c
  out a
  out b
  out c
  ```
- **Expected:**
  ```text
  inner a
  outer b
  global c
  outer a
  outer b
  global c
  global a
  global b
  global c
  [exit status 0]
  ```
- **Actual:**
  ```text
  inner a
  outer b
  global c
  outer a
  outer b
  global c
  global a
  global b
  global c
  [exit status 0]
  ```
- **Matches expectation:** yes

### 13. `block_sees_outer` - PASS

- **Purpose:** A block can read outer variables
- **Run as:** source file `test/lab5/inputs/block_sees_outer.ez`
- **Input:**
  ```text
  let x = 1
      out x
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

### 14. `block_assigns_outer` - PASS

- **Purpose:** Assignment in a block changes the outer variable
- **Run as:** source file `test/lab5/inputs/block_assigns_outer.ez`
- **Input:**
  ```text
  let x = 1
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

### 15. `shadow_does_not_change_outer` - PASS

- **Purpose:** A shadowing let leaves the outer variable alone
- **Run as:** source file `test/lab5/inputs/shadow_does_not_change_outer.ez`
- **Input:**
  ```text
  let x = 1
      let x = 2
      out x
  out x
  ```
- **Expected:**
  ```text
  2
  1
  [exit status 0]
  ```
- **Actual:**
  ```text
  2
  1
  [exit status 0]
  ```
- **Matches expectation:** yes

### 16. `nested_blocks` - PASS

- **Purpose:** Three levels deep
- **Run as:** source file `test/lab5/inputs/nested_blocks.ez`
- **Input:**
  ```text
  let x = 1
      let y = 2
          let z = 3
          out x + y + z
  ```
- **Expected:**
  ```text
  6
  [exit status 0]
  ```
- **Actual:**
  ```text
  6
  [exit status 0]
  ```
- **Matches expectation:** yes

### 17. `sibling_blocks_independent` - PASS

- **Purpose:** Two blocks in a row each get a fresh scope
- **Run as:** source file `test/lab5/inputs/sibling_blocks_independent.ez`
- **Input:**
  ```text
      let x = 1
      out x
      let y = 5
      out y
  ```
- **Expected:**
  ```text
  1
  5
  [exit status 0]
  ```
- **Actual:**
  ```text
  1
  5
  [exit status 0]
  ```
- **Matches expectation:** yes

### 18. `block_then_redeclare_outside` - PASS

- **Purpose:** A name declared in a block can be declared again after it ends
- **Run as:** source file `test/lab5/inputs/block_then_redeclare_outside.ez`
- **Input:**
  ```text
      let x = 1
  let x = 2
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

### 19. `indent_tabs_and_comments` - PASS

- **Purpose:** Tab-indented block with a comment line inside
- **Run as:** source file `test/lab5/inputs/indent_tabs_and_comments.ez`
- **Input:**
  ```text
  let x = 1
  	// note
  	x = x + 1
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

### 20. `undefined_variable_read` - PASS

- **Purpose:** Reading a name that was never declared
- **Run as:** source file `test/lab5/inputs/undefined_variable_read.ez`
- **Input:**
  ```text
  out y
  ```
- **Expected:**
  ```text
  [line 1, col 5] Runtime error at 'y': Undefined variable 'y'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 5] Runtime error at 'y': Undefined variable 'y'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 21. `use_before_declaration` - PASS

- **Purpose:** Using a variable on a line before its let
- **Run as:** source file `test/lab5/inputs/use_before_declaration.ez`
- **Input:**
  ```text
  out x
  let x = 1
  ```
- **Expected:**
  ```text
  [line 1, col 5] Runtime error at 'x': Undefined variable 'x'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 5] Runtime error at 'x': Undefined variable 'x'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 22. `assign_undeclared` - PASS

- **Purpose:** Assigning to a name that was never declared
- **Run as:** source file `test/lab5/inputs/assign_undeclared.ez`
- **Input:**
  ```text
  z = 1
  ```
- **Expected:**
  ```text
  [line 1, col 1] Runtime error at 'z': Undefined variable 'z'. Declare it with 'let' first.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 1] Runtime error at 'z': Undefined variable 'z'. Declare it with 'let' first.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 23. `redeclaration_same_scope` - PASS

- **Purpose:** let twice in the same scope
- **Run as:** source file `test/lab5/inputs/redeclaration_same_scope.ez`
- **Input:**
  ```text
  let x = 1
  let x = 2
  ```
- **Expected:**
  ```text
  [line 2, col 5] Runtime error at 'x': Variable 'x' is already declared in this scope.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 5] Runtime error at 'x': Variable 'x' is already declared in this scope.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 24. `redeclaration_in_block` - PASS

- **Purpose:** let twice in the same block
- **Run as:** source file `test/lab5/inputs/redeclaration_in_block.ez`
- **Input:**
  ```text
      let y = 1
      let y = 2
  ```
- **Expected:**
  ```text
  [line 2, col 9] Runtime error at 'y': Variable 'y' is already declared in this scope.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 9] Runtime error at 'y': Variable 'y' is already declared in this scope.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 25. `block_variable_gone_after_block` - PASS

- **Purpose:** A block variable is not visible after the block
- **Run as:** source file `test/lab5/inputs/block_variable_gone_after_block.ez`
- **Input:**
  ```text
      let t = 1
  out t
  ```
- **Expected:**
  ```text
  [line 2, col 5] Runtime error at 't': Undefined variable 't'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 5] Runtime error at 't': Undefined variable 't'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 26. `self_reference_in_initializer` - PASS

- **Purpose:** let a = a with no outer a
- **Run as:** source file `test/lab5/inputs/self_reference_in_initializer.ez`
- **Input:**
  ```text
  let a = a
  ```
- **Expected:**
  ```text
  [line 1, col 9] Runtime error at 'a': Undefined variable 'a'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 9] Runtime error at 'a': Undefined variable 'a'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 27. `output_before_runtime_error` - PASS

- **Purpose:** Output printed before the error still appears
- **Run as:** source file `test/lab5/inputs/output_before_runtime_error.ez`
- **Input:**
  ```text
  out 1
  out nope
  ```
- **Expected:**
  ```text
  1
  [line 2, col 5] Runtime error at 'nope': Undefined variable 'nope'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  1
  [line 2, col 5] Runtime error at 'nope': Undefined variable 'nope'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 28. `invalid_target_literal` - PASS

- **Purpose:** Assigning to a literal
- **Run as:** source file `test/lab5/inputs/invalid_target_literal.ez`
- **Input:**
  ```text
  1 = 2
  ```
- **Expected:**
  ```text
  [line 1, col 3] Error at '=': Invalid assignment target: only a variable can be assigned to.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 3] Error at '=': Invalid assignment target: only a variable can be assigned to.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 29. `invalid_target_binary` - PASS

- **Purpose:** Assigning to an expression
- **Run as:** source file `test/lab5/inputs/invalid_target_binary.ez`
- **Input:**
  ```text
  let a
  let b
  a + b = 3
  ```
- **Expected:**
  ```text
  [line 3, col 7] Error at '=': Invalid assignment target: only a variable can be assigned to.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 3, col 7] Error at '=': Invalid assignment target: only a variable can be assigned to.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 30. `invalid_target_group` - PASS

- **Purpose:** A parenthesized variable is not a target
- **Run as:** source file `test/lab5/inputs/invalid_target_group.ez`
- **Input:**
  ```text
  let a
  (a) = 1
  ```
- **Expected:**
  ```text
  [line 2, col 5] Error at '=': Invalid assignment target: only a variable can be assigned to.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 5] Error at '=': Invalid assignment target: only a variable can be assigned to.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 31. `invalid_target_call` - PASS

- **Purpose:** Assigning to a call
- **Run as:** source file `test/lab5/inputs/invalid_target_call.ez`
- **Input:**
  ```text
  f() = 1
  ```
- **Expected:**
  ```text
  [line 1, col 5] Error at '=': Invalid assignment target: only a variable can be assigned to.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 5] Error at '=': Invalid assignment target: only a variable can be assigned to.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 32. `invalid_target_unary` - PASS

- **Purpose:** Assigning to -a
- **Run as:** source file `test/lab5/inputs/invalid_target_unary.ez`
- **Input:**
  ```text
  let a
  -a = 1
  ```
- **Expected:**
  ```text
  [line 2, col 4] Error at '=': Invalid assignment target: only a variable can be assigned to.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 4] Error at '=': Invalid assignment target: only a variable can be assigned to.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 33. `invalid_target_postfix` - PASS

- **Purpose:** Assigning to a++
- **Run as:** source file `test/lab5/inputs/invalid_target_postfix.ez`
- **Input:**
  ```text
  let a
  a++ = 1
  ```
- **Expected:**
  ```text
  [line 2, col 5] Error at '=': Invalid assignment target: only a variable can be assigned to.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 5] Error at '=': Invalid assignment target: only a variable can be assigned to.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 34. `missing_assign_value` - PASS

- **Purpose:** Assignment with nothing on the right
- **Run as:** source file `test/lab5/inputs/missing_assign_value.ez`
- **Input:**
  ```text
  let a
  a =
  ```
- **Expected:**
  ```text
  [line 2, col 4] Error at end of line: Missing right operand for '='.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 4] Error at end of line: Missing right operand for '='.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 35. `let_missing_name` - PASS

- **Purpose:** let with no name
- **Run as:** source file `test/lab5/inputs/let_missing_name.ez`
- **Input:**
  ```text
  let
  ```
- **Expected:**
  ```text
  [line 1, col 4] Error at end of line: Expect variable name after 'let'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 4] Error at end of line: Expect variable name after 'let'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 36. `let_name_is_number` - PASS

- **Purpose:** let followed by a number
- **Run as:** source file `test/lab5/inputs/let_name_is_number.ez`
- **Input:**
  ```text
  let 1 = 2
  ```
- **Expected:**
  ```text
  [line 1, col 5] Error at '1': Expect variable name after 'let'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 5] Error at '1': Expect variable name after 'let'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 37. `let_name_is_keyword` - PASS

- **Purpose:** A keyword cannot be a variable name
- **Run as:** source file `test/lab5/inputs/let_name_is_keyword.ez`
- **Input:**
  ```text
  let out = 1
  ```
- **Expected:**
  ```text
  [line 1, col 5] Error at 'out': Expect variable name after 'let'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 5] Error at 'out': Expect variable name after 'let'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 38. `let_missing_value` - PASS

- **Purpose:** let x = with nothing after it
- **Run as:** source file `test/lab5/inputs/let_missing_value.ez`
- **Input:**
  ```text
  let x =
  ```
- **Expected:**
  ```text
  [line 1, col 8] Error at end of line: Missing right operand for '='.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 8] Error at end of line: Missing right operand for '='.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 39. `let_trailing_tokens` - PASS

- **Purpose:** Junk after a declaration
- **Run as:** source file `test/lab5/inputs/let_trailing_tokens.ez`
- **Input:**
  ```text
  let x = 1 2
  ```
- **Expected:**
  ```text
  [line 1, col 11] Error at '2': Expected end of line after variable declaration.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 11] Error at '2': Expected end of line after variable declaration.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 40. `let_without_equals` - PASS

- **Purpose:** A value without '='
- **Run as:** source file `test/lab5/inputs/let_without_equals.ez`
- **Input:**
  ```text
  let x 5
  ```
- **Expected:**
  ```text
  [line 1, col 7] Error at '5': Expected end of line after variable declaration.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 7] Error at '5': Expected end of line after variable declaration.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 41. `errors_inside_block_recover` - PASS

- **Purpose:** Two errors in one block are both reported and nothing runs
- **Run as:** source file `test/lab5/inputs/errors_inside_block_recover.ez`
- **Input:**
  ```text
  let a
      1 = 2
      let
  out a
  ```
- **Expected:**
  ```text
  [line 2, col 7] Error at '=': Invalid assignment target: only a variable can be assigned to.
  [line 3, col 8] Error at end of line: Expect variable name after 'let'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 7] Error at '=': Invalid assignment target: only a variable can be assigned to.
  [line 3, col 8] Error at end of line: Expect variable name after 'let'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 42. `syntax_error_stops_all_output` - PASS

- **Purpose:** A syntax error anywhere means nothing is executed
- **Run as:** source file `test/lab5/inputs/syntax_error_stops_all_output.ez`
- **Input:**
  ```text
  out 1
  let
  ```
- **Expected:**
  ```text
  [line 2, col 4] Error at end of line: Expect variable name after 'let'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 4] Error at end of line: Expect variable name after 'let'.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 43. `block_error_in_nested_expression` - PASS

- **Purpose:** Unmatched ')' inside a block
- **Run as:** source file `test/lab5/inputs/block_error_in_nested_expression.ez`
- **Input:**
  ```text
      out (1 + 2
  ```
- **Expected:**
  ```text
  [line 1, col 15] Error at end of line: Expected ')' after expression.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 15] Error at end of line: Expected ')' after expression.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 44. `inconsistent_dedent` - PASS

- **Purpose:** Dedent that matches no open block (the 'unmatched brace' case)
- **Run as:** source file `test/lab5/inputs/inconsistent_dedent.ez`
- **Input:**
  ```text
      let a = 1
          let b = 2
        out a
  ```
- **Expected:**
  ```text
  [line 3] Error: Inconsistent indentation: this line does not match any outer block.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 3] Error: Inconsistent indentation: this line does not match any outer block.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 45. `inconsistent_dedent_after_nested` - PASS

- **Purpose:** Same error after a nested block
- **Run as:** source file `test/lab5/inputs/inconsistent_dedent_after_nested.ez`
- **Input:**
  ```text
  let x = 1
      let y = 2
    out y
  ```
- **Expected:**
  ```text
  [line 3] Error: Inconsistent indentation: this line does not match any outer block.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 3] Error: Inconsistent indentation: this line does not match any outer block.
  [exit status 65]
  ```
- **Matches expectation:** yes

### 46. `repl_variables_persist` - PASS

- **Purpose:** A variable declared on one line is visible on the next
- **Run as:** interactive
- **Input:**
  ```text
  let x = 4
  out x
  x = x + 1
  out x
  ```
- **Expected:**
  ```text
  stdout: 4 | 5
  ```
- **Actual:**
  ```text
  stdout: 4 | 5
  ```
- **Matches expectation:** yes

### 47. `repl_recovers_after_undefined` - PASS

- **Purpose:** Runtime error, then the session keeps working
- **Run as:** interactive
- **Input:**
  ```text
  out q
  let q = 1
  out q
  ```
- **Expected:**
  ```text
  stdout: 1
  stderr: [line 1, col 5] Runtime error at 'q': Undefined variable 'q'.
  ```
- **Actual:**
  ```text
  stdout: 1
  stderr: [line 1, col 5] Runtime error at 'q': Undefined variable 'q'.
  ```
- **Matches expectation:** yes

### 48. `repl_redeclaration_error` - PASS

- **Purpose:** Redeclaring at the prompt is an error; assignment is the way to change it
- **Run as:** interactive
- **Input:**
  ```text
  let n = 1
  let n = 2
  n = 3
  out n
  ```
- **Expected:**
  ```text
  stdout: 3
  stderr: [line 1, col 5] Runtime error at 'n': Variable 'n' is already declared in this scope.
  ```
- **Actual:**
  ```text
  stdout: 3
  stderr: [line 1, col 5] Runtime error at 'n': Variable 'n' is already declared in this scope.
  ```
- **Matches expectation:** yes

### 49. `repl_invalid_target` - PASS

- **Purpose:** Invalid target at the prompt, then success
- **Run as:** interactive
- **Input:**
  ```text
  1 = 2
  out 7
  ```
- **Expected:**
  ```text
  stdout: 7
  stderr: [line 1, col 3] Error at '=': Invalid assignment target: only a variable can be assigned to.
  ```
- **Actual:**
  ```text
  stdout: 7
  stderr: [line 1, col 3] Error at '=': Invalid assignment target: only a variable can be assigned to.
  ```
- **Matches expectation:** yes

### 50. `repl_error_inside_block_keeps_scope` - PASS

- **Purpose:** A runtime error inside a block does not leave the REPL in the inner scope
- **Run as:** interactive
- **Input:**
  ```text
  let g = 1
  :paste
      let h = 2
      out nope
  
  out g
  out h
  ```
- **Expected:**
  ```text
  stdout: 1
  stderr: [line 2, col 9] Runtime error at 'nope': Undefined variable 'nope'.
  stderr: [line 1, col 5] Runtime error at 'h': Undefined variable 'h'.
  ```
- **Actual:**
  ```text
  stdout: 1
  stderr: [line 2, col 9] Runtime error at 'nope': Undefined variable 'nope'.
  stderr: [line 1, col 5] Runtime error at 'h': Undefined variable 'h'.
  ```
- **Matches expectation:** yes

### 51. `repl_paste_block` - PASS

- **Purpose:** :paste runs an indented block with its own scope
- **Run as:** interactive
- **Input:**
  ```text
  let a = 1
  :paste
      let a = 2
      out a
  
  out a
  ```
- **Expected:**
  ```text
  stdout: 2 | 1
  ```
- **Actual:**
  ```text
  stdout: 2 | 1
  ```
- **Matches expectation:** yes

<!-- end AI code -->