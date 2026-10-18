# Lab03 - Parser

## Expression Grammar

Added new rule `input`, otherwise the same as Lab02. An input is exactly one expression. 

```
input -> expression EOF ;
expression -> logic_or ;
logic_or -> logic_and ( "or" logic_and )* ;
logic_and -> equality ( "and" equality )* ;
equality -> comparison ( ( "!=" | "==" ) comparison )* ;
comparison -> term ( ( ">" | ">=" | "<" | "<=" ) term )* ;
term -> factor ( ( "-" | "+" ) factor )* ;
factor -> unary ( ( "/" | "*" | "%" ) unary )* ;
unary -> ( "!" | "not" | "-" ) unary | postfix ; 
postfix -> call ( "++" | "--" )? ;
call -> primary ( "(" arguments? ")" | "[" expression "]" )* ;
arguments -> expression ( "," expression )* ;
primary -> NUMBER | STRING | "true" | "false" | "null" | "read" | IDENTIFIER | "(" expression ")" | "[" arguments? "]" ; 
```

## Precedence and Associativity Rules

| Level (low to high) | Operators | Associativity | AST class | Parser method | 
| --- | --- | --- | --- | --- |
| 1 | `or` | left | `Logical` | `_logic_or` |
| 2 | `and` | left | `Logical` | `_logic_and` |
| 3 | `==` `!=` | left | `Binary` | `_equality` |
| 4 | `>` `>=` `<` `<=` | left | `Binary` | `_comparison` |
| 5 | `+` `-` | left | `Binary` | `_term` |
| 6 | `*` `/` `%` | left | `Binary` | `_factor` | 
| 7 | `!` `not` `-` (prefix) | right | `Unary` | `_unary` |
| 8 | `++` `--` (postfix) | none | `Postfix` | `_postfix` |
| 9 | `f(...)` `a[i]` | left | `Call`, `Index` | `_call` |
| 10 | literals, names, `read`, `( )`, `[ ]` | n/a | `Literal`, `Variable`, `Grouping`, `Read`, `List_literal` | `_primary` |

## Design Choices Relative to Lox

| Area | Lox | Eezee | Why |
| --- | --- | --- | --- |
| Left associative levels | one near-identical method per level | one helper (`_left_assoc`) used by all | Less repeated code and each level is still one method named after its rule |
| Logical operators | `Logical` node for `and`/`or` | the same | Matches the ast |
| Trailing tokens | parser stops after one expression and ignores the rest | anything after expression is an error | Lab requirement |
| Error recovery | `synchronize()` skips to the next statement and keeps parsing | the first syntax error ends the parse | An input is one expression, so there is no place to resume. | 
| Error reporting | `Lox.error` and a global `hadError` flag | errors are stored in `parser.errors` as a `ParseError` that contains token, message, line, and column information | Caller decides what to do |
| Error location | line only | line and column (added optional `column` to `Token`) | Need to know when most inputs are one line | 
| Error messages | `Expect expression` for most operand problems | added messages like `Missing right operand for '+'.`, `Missing left operand for '*'.`, `Unexpected ')' after expression...` | Much more descriptive |
| Line breaks | newlines are whitespace | `NEWLINE` ends the expression, so an expression must fit on one line | Line-based structure of the langauge |
| Postfix `++` `--` | none | checks the target is a `Variable` or `Index` | Completes a lab02 limitation |
| Lexical errors | scanner reports and parsing still runs | if the scanner reports anything, the parser is not run and no AST prints | Lab requirement |
| Deep nesting | no limit, relies on Java stack overflow | `RecursionError` catches and reports | No unhandled exception from Python |  
| Assignment | `Assign` expression | n/a | Still left for statements |

## Syntax Tree

Expression: `1 + 2 * 3`

![alt text](syntax_tree.png)

### Printed AST
```
python src/eezee.py test/lab3/inputs/precedence_mul_over_add.ez 
(+ 1 (* 2 3))
```

### Correspondence

- Tree is built from top rule down (`expression > logic_or > logic_and > equality > comparison > term`). None of these have an operator, so each have one child.
- `term` is the first rule that matches an op. It has 3 children: `factor`, the token `+`, and `factor`. This becomes the root (`Binary(left, +, right)` printed as `(+ ... ...)`).
- Left factor goes `unary > postfix > call > primary > NUMBER 1`. Every rule on this path has one child, they add no AST node, last step survives as `Literal(1)`.
- Right factor has its own op: `unary * unary`. It becomes `Binary(Literal(2), *, Literal(3))`, printed `(* 2 3)`, is right child of the `+` node.
- Precedence is visible in the diagram. `*` is matched bu `factor`, it sits below `term` so multiplication sits deeper in the tree than the addition and is grouped first. 
- The image tree has one node per grammer rule applied, the AST only keeps the nodes that carry meaning (ops and leaves) and drops chain of single child rules.

## Setup and Running

*Running from the repository root.*

```bash
# Parse one expression from a source file and print its AST
python src/eezee.py path/to/file.ez

# Interactive mode: type one expression per line (:quit, Ctrl-D or Ctrl-C to exit)
python src/eezee.py

# Run all Lab 3 tests (exit status 0 means everything passed)
python test/lab3/run_tests.py

# Print the "Test Results" section below as Markdown
python test/lab3/run_tests.py --markdown

# Lab 1: print the token stream instead of parsing
python src/eezee.py --tokens path/to/file.ez
```

### Files

| Path | Purpose |
| --- | --- |
| `src/tokens.py`, `src/scanner.py` | Lab 1. `Token` and the scanner gained a column number |
| `src/ast_generate.py`, `src/expr.py` | Lab 2 AST classes, unchanged |
| `src/ast_printer.py` | Lab 2 printer, unchanged |
| `src/parser.py` | `Parser` and `ParseError` |
| `src/eezee.py` | Main program: scan, parse, print; file and interactive modes |
| `test/lab3/cases.py` | Test cases with hand-written expected output |
| `test/lab3/run_tests.py` | Test runner (runs the real program as a subprocess) |
| `test/lab3/inputs/` | One `.ez` source file per file-mode test (written by the runner) |
| `report/syntax_tree.png` | Syntax tree diagram used below |

Lab 1's tests still pass: `python test/lab1/run_tests.py` (its runner now passes `--tokens`).

## Test Results

**All the test cases were written into files by AI for timeliness sake. The `run_tests.py` script was re-written by AI to ensure proper and more efficient testing.**

<!-- start AI code -->
**92/92 tests passed.**

### 1. `lab2_handout_example` - PASS

- **Purpose:** The Lab 2 handout tree, now produced by the parser
- **Run as:** source file `test/lab3/inputs/lab2_handout_example.ez`
- **Input:**
  ```text
  -123 * (45.67)
  ```
- **Expected:**
  ```text
  (* (- 123) (group 45.67))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (* (- 123) (group 45.67))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 2. `integer_literal` - PASS

- **Purpose:** Integer literal
- **Run as:** source file `test/lab3/inputs/integer_literal.ez`
- **Input:**
  ```text
  123
  ```
- **Expected:**
  ```text
  123
  [exit status 0]
  ```
- **Actual:**
  ```text
  123
  [exit status 0]
  ```
- **Matches expectation:** yes

### 3. `float_literal` - PASS

- **Purpose:** Float literal
- **Run as:** source file `test/lab3/inputs/float_literal.ez`
- **Input:**
  ```text
  45.67
  ```
- **Expected:**
  ```text
  45.67
  [exit status 0]
  ```
- **Actual:**
  ```text
  45.67
  [exit status 0]
  ```
- **Matches expectation:** yes

### 4. `scientific_literal` - PASS

- **Purpose:** Scientific notation scans as a float
- **Run as:** source file `test/lab3/inputs/scientific_literal.ez`
- **Input:**
  ```text
  1e3
  ```
- **Expected:**
  ```text
  1000.0
  [exit status 0]
  ```
- **Actual:**
  ```text
  1000.0
  [exit status 0]
  ```
- **Matches expectation:** yes

### 5. `string_literal` - PASS

- **Purpose:** String literal prints quoted
- **Run as:** source file `test/lab3/inputs/string_literal.ez`
- **Input:**
  ```text
  "hi there"
  ```
- **Expected:**
  ```text
  "hi there"
  [exit status 0]
  ```
- **Actual:**
  ```text
  "hi there"
  [exit status 0]
  ```
- **Matches expectation:** yes

### 6. `string_escapes` - PASS

- **Purpose:** Escapes are decoded by the scanner and re-escaped by the printer
- **Run as:** source file `test/lab3/inputs/string_escapes.ez`
- **Input:**
  ```text
  "say \"hi\"\n"
  ```
- **Expected:**
  ```text
  "say \"hi\"\n"
  [exit status 0]
  ```
- **Actual:**
  ```text
  "say \"hi\"\n"
  [exit status 0]
  ```
- **Matches expectation:** yes

### 7. `bool_and_null_literals` - PASS

- **Purpose:** true, false and null (inside a list)
- **Run as:** source file `test/lab3/inputs/bool_and_null_literals.ez`
- **Input:**
  ```text
  [true, false, null]
  ```
- **Expected:**
  ```text
  (list true false null)
  [exit status 0]
  ```
- **Actual:**
  ```text
  (list true false null)
  [exit status 0]
  ```
- **Matches expectation:** yes

### 8. `variable` - PASS

- **Purpose:** Identifier becomes a Variable
- **Run as:** source file `test/lab3/inputs/variable.ez`
- **Input:**
  ```text
  count
  ```
- **Expected:**
  ```text
  count
  [exit status 0]
  ```
- **Actual:**
  ```text
  count
  [exit status 0]
  ```
- **Matches expectation:** yes

### 9. `read_expression` - PASS

- **Purpose:** `read` is a primary expression
- **Run as:** source file `test/lab3/inputs/read_expression.ez`
- **Input:**
  ```text
  "n: " + read
  ```
- **Expected:**
  ```text
  (+ "n: " (read))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (+ "n: " (read))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 10. `unary_operators` - PASS

- **Purpose:** All three prefix operators: -, ! and not
- **Run as:** source file `test/lab3/inputs/unary_operators.ez`
- **Input:**
  ```text
  [-5, !flag, not flag]
  ```
- **Expected:**
  ```text
  (list (- 5) (! flag) (not flag))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (list (- 5) (! flag) (not flag))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 11. `unary_nesting` - PASS

- **Purpose:** A unary operator applied to a unary operator (right associative)
- **Run as:** source file `test/lab3/inputs/unary_nesting.ez`
- **Input:**
  ```text
  - -5
  ```
- **Expected:**
  ```text
  (- (- 5))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (- (- 5))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 12. `unary_over_binary` - PASS

- **Purpose:** Unary minus binds tighter than *
- **Run as:** source file `test/lab3/inputs/unary_over_binary.ez`
- **Input:**
  ```text
  -2 * 3
  ```
- **Expected:**
  ```text
  (* (- 2) 3)
  [exit status 0]
  ```
- **Actual:**
  ```text
  (* (- 2) 3)
  [exit status 0]
  ```
- **Matches expectation:** yes

### 13. `not_binds_tighter_than_equality` - PASS

- **Purpose:** `not a == b` means (not a) == b
- **Run as:** source file `test/lab3/inputs/not_binds_tighter_than_equality.ez`
- **Input:**
  ```text
  not a == b
  ```
- **Expected:**
  ```text
  (== (not a) b)
  [exit status 0]
  ```
- **Actual:**
  ```text
  (== (not a) b)
  [exit status 0]
  ```
- **Matches expectation:** yes

### 14. `precedence_mul_over_add` - PASS

- **Purpose:** * binds tighter than +
- **Run as:** source file `test/lab3/inputs/precedence_mul_over_add.ez`
- **Input:**
  ```text
  1 + 2 * 3
  ```
- **Expected:**
  ```text
  (+ 1 (* 2 3))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (+ 1 (* 2 3))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 15. `precedence_all_arithmetic` - PASS

- **Purpose:** + - * / % mixed in one expression
- **Run as:** source file `test/lab3/inputs/precedence_all_arithmetic.ez`
- **Input:**
  ```text
  1 + 2 * 3 - 4 / 5 % 6
  ```
- **Expected:**
  ```text
  (- (+ 1 (* 2 3)) (% (/ 4 5) 6))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (- (+ 1 (* 2 3)) (% (/ 4 5) 6))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 16. `left_assoc_subtraction` - PASS

- **Purpose:** Subtraction is left associative
- **Run as:** source file `test/lab3/inputs/left_assoc_subtraction.ez`
- **Input:**
  ```text
  10 - 4 - 3
  ```
- **Expected:**
  ```text
  (- (- 10 4) 3)
  [exit status 0]
  ```
- **Actual:**
  ```text
  (- (- 10 4) 3)
  [exit status 0]
  ```
- **Matches expectation:** yes

### 17. `left_assoc_division_modulo` - PASS

- **Purpose:** / and % are left associative at the same level
- **Run as:** source file `test/lab3/inputs/left_assoc_division_modulo.ez`
- **Input:**
  ```text
  100 / 5 / 2 % 3
  ```
- **Expected:**
  ```text
  (% (/ (/ 100 5) 2) 3)
  [exit status 0]
  ```
- **Actual:**
  ```text
  (% (/ (/ 100 5) 2) 3)
  [exit status 0]
  ```
- **Matches expectation:** yes

### 18. `comparison_operators` - PASS

- **Purpose:** > >= < <=
- **Run as:** source file `test/lab3/inputs/comparison_operators.ez`
- **Input:**
  ```text
  [x > 1, x >= 2, x < 3, x <= 4]
  ```
- **Expected:**
  ```text
  (list (> x 1) (>= x 2) (< x 3) (<= x 4))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (list (> x 1) (>= x 2) (< x 3) (<= x 4))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 19. `equality_operators` - PASS

- **Purpose:** == and !=
- **Run as:** source file `test/lab3/inputs/equality_operators.ez`
- **Input:**
  ```text
  [x == 5, x != 6]
  ```
- **Expected:**
  ```text
  (list (== x 5) (!= x 6))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (list (== x 5) (!= x 6))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 20. `comparison_binds_tighter_than_equality` - PASS

- **Purpose:** < binds tighter than ==
- **Run as:** source file `test/lab3/inputs/comparison_binds_tighter_than_equality.ez`
- **Input:**
  ```text
  a == b < c
  ```
- **Expected:**
  ```text
  (== a (< b c))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (== a (< b c))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 21. `equality_left_assoc` - PASS

- **Purpose:** == and != are left associative
- **Run as:** source file `test/lab3/inputs/equality_left_assoc.ez`
- **Input:**
  ```text
  a == b != c
  ```
- **Expected:**
  ```text
  (!= (== a b) c)
  [exit status 0]
  ```
- **Actual:**
  ```text
  (!= (== a b) c)
  [exit status 0]
  ```
- **Matches expectation:** yes

### 22. `logical_precedence` - PASS

- **Purpose:** `and` binds tighter than `or`; `not` binds tighter than both
- **Run as:** source file `test/lab3/inputs/logical_precedence.ez`
- **Input:**
  ```text
  a or b and not c
  ```
- **Expected:**
  ```text
  (or a (and b (not c)))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (or a (and b (not c)))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 23. `or_left_assoc` - PASS

- **Purpose:** `or` is left associative
- **Run as:** source file `test/lab3/inputs/or_left_assoc.ez`
- **Input:**
  ```text
  a or b or c
  ```
- **Expected:**
  ```text
  (or (or a b) c)
  [exit status 0]
  ```
- **Actual:**
  ```text
  (or (or a b) c)
  [exit status 0]
  ```
- **Matches expectation:** yes

### 24. `and_left_assoc` - PASS

- **Purpose:** `and` is left associative
- **Run as:** source file `test/lab3/inputs/and_left_assoc.ez`
- **Input:**
  ```text
  a and b and c
  ```
- **Expected:**
  ```text
  (and (and a b) c)
  [exit status 0]
  ```
- **Actual:**
  ```text
  (and (and a b) c)
  [exit status 0]
  ```
- **Matches expectation:** yes

### 25. `grouping_overrides_precedence` - PASS

- **Purpose:** Parentheses override precedence
- **Run as:** source file `test/lab3/inputs/grouping_overrides_precedence.ez`
- **Input:**
  ```text
  (1 + 2) * 3
  ```
- **Expected:**
  ```text
  (* (group (+ 1 2)) 3)
  [exit status 0]
  ```
- **Actual:**
  ```text
  (* (group (+ 1 2)) 3)
  [exit status 0]
  ```
- **Matches expectation:** yes

### 26. `nested_grouping` - PASS

- **Purpose:** Groups inside groups
- **Run as:** source file `test/lab3/inputs/nested_grouping.ez`
- **Input:**
  ```text
  ((1 + 2) * (3 - 4))
  ```
- **Expected:**
  ```text
  (group (* (group (+ 1 2)) (group (- 3 4))))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (group (* (group (+ 1 2)) (group (- 3 4))))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 27. `postfix_operators` - PASS

- **Purpose:** Postfix ++ and -- on variables
- **Run as:** source file `test/lab3/inputs/postfix_operators.ez`
- **Input:**
  ```text
  [i++, j--]
  ```
- **Expected:**
  ```text
  (list (post++ i) (post-- j))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (list (post++ i) (post-- j))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 28. `postfix_on_index` - PASS

- **Purpose:** Postfix applies to a list element
- **Run as:** source file `test/lab3/inputs/postfix_on_index.ez`
- **Input:**
  ```text
  nums[0]--
  ```
- **Expected:**
  ```text
  (post-- (index nums 0))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (post-- (index nums 0))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 29. `postfix_binds_tighter_than_unary` - PASS

- **Purpose:** -i++ means -(i++)
- **Run as:** source file `test/lab3/inputs/postfix_binds_tighter_than_unary.ez`
- **Input:**
  ```text
  -i++
  ```
- **Expected:**
  ```text
  (- (post++ i))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (- (post++ i))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 30. `call_with_arguments` - PASS

- **Purpose:** Call with a literal and an expression argument
- **Run as:** source file `test/lab3/inputs/call_with_arguments.ez`
- **Input:**
  ```text
  add(1, x * 2)
  ```
- **Expected:**
  ```text
  (call add 1 (* x 2))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (call add 1 (* x 2))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 31. `call_no_arguments` - PASS

- **Purpose:** Call with an empty argument list
- **Run as:** source file `test/lab3/inputs/call_no_arguments.ez`
- **Input:**
  ```text
  ret()
  ```
- **Expected:**
  ```text
  (call ret)
  [exit status 0]
  ```
- **Actual:**
  ```text
  (call ret)
  [exit status 0]
  ```
- **Matches expectation:** yes

### 32. `call_index_chain` - PASS

- **Purpose:** Chained call/index/call
- **Run as:** source file `test/lab3/inputs/call_index_chain.ez`
- **Input:**
  ```text
  f(1)[0](2)
  ```
- **Expected:**
  ```text
  (call (index (call f 1) 0) 2)
  [exit status 0]
  ```
- **Actual:**
  ```text
  (call (index (call f 1) 0) 2)
  [exit status 0]
  ```
- **Matches expectation:** yes

### 33. `list_and_index` - PASS

- **Purpose:** Nested list, empty list, index with an expression
- **Run as:** source file `test/lab3/inputs/list_and_index.ez`
- **Input:**
  ```text
  [[1, 2], [], nums[i + 1]]
  ```
- **Expected:**
  ```text
  (list (list 1 2) (list) (index nums (+ i 1)))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (list (list 1 2) (list) (index nums (+ i 1)))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 34. `mixed_deeply_nested` - PASS

- **Purpose:** Every kind of node in one expression
- **Run as:** source file `test/lab3/inputs/mixed_deeply_nested.ez`
- **Input:**
  ```text
  variable > 10 and not (boo == true or nums[0] != null)
  ```
- **Expected:**
  ```text
  (and (> variable 10) (not (group (or (== boo true) (!= (index nums 0) null)))))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (and (> variable 10) (not (group (or (== boo true) (!= (index nums 0) null)))))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 35. `leading_indent_and_comment` - PASS

- **Purpose:** Leading spaces and a trailing comment are ignored
- **Run as:** source file `test/lab3/inputs/leading_indent_and_comment.ez`
- **Input:**
  ```text
      1 +   2   // adds
  ```
- **Expected:**
  ```text
  (+ 1 2)
  [exit status 0]
  ```
- **Actual:**
  ```text
  (+ 1 2)
  [exit status 0]
  ```
- **Matches expectation:** yes

### 36. `comment_line_before_expression` - PASS

- **Purpose:** A comment line before the expression
- **Run as:** source file `test/lab3/inputs/comment_line_before_expression.ez`
- **Input:**
  ```text
  // header
  1 + 2
  ```
- **Expected:**
  ```text
  (+ 1 2)
  [exit status 0]
  ```
- **Actual:**
  ```text
  (+ 1 2)
  [exit status 0]
  ```
- **Matches expectation:** yes

### 37. `trailing_blank_lines` - PASS

- **Purpose:** Blank lines after the expression
- **Run as:** source file `test/lab3/inputs/trailing_blank_lines.ez`
- **Input:**
  ```text
  1 + 2
  ```
- **Expected:**
  ```text
  (+ 1 2)
  [exit status 0]
  ```
- **Actual:**
  ```text
  (+ 1 2)
  [exit status 0]
  ```
- **Matches expectation:** yes

### 38. `no_trailing_newline` - PASS

- **Purpose:** File that does not end in a newline
- **Run as:** source file `test/lab3/inputs/no_trailing_newline.ez`
- **Input:**
  ```text
  1 + 2
  ```
- **Expected:**
  ```text
  (+ 1 2)
  [exit status 0]
  ```
- **Actual:**
  ```text
  (+ 1 2)
  [exit status 0]
  ```
- **Matches expectation:** yes

### 39. `deep_valid_nesting` - PASS

- **Purpose:** 100 nested groups still parse and print
- **Run as:** source file `test/lab3/inputs/deep_valid_nesting.ez`
- **Input:**
  ```text
  (((((((((((((((((((((((((((((((((((((((((((((((((((((((((((( ... [203 characters] ... ))))))))))))))))))))))))))))\n
  ```
- **Expected:**
  ```text
  (group (group (group (group (group (group (group (group (gro ... [817 characters] ... ))))))))))))))
  [exit status 0]
  ```
- **Actual:**
  ```text
  (group (group (group (group (group (group (group (group (gro ... [817 characters] ... ))))))))))))))
  [exit status 0]
  ```
- **Matches expectation:** yes

### 40. `long_left_chain` - PASS

- **Purpose:** 1000 chained additions (deep tree, no crash)
- **Run as:** source file `test/lab3/inputs/long_left_chain.ez`
- **Input:**
  ```text
  1 + 1 + 1 + 1 + 1 + 1 + 1 + 1 + 1 + 1 + 1 + 1 + 1 + 1 + 1 +  ... [3999 characters] ...  + 1 + 1 + 1 + 1 + 1 + 1 + 1\n
  ```
- **Expected:**
  ```text
  (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+  ... [6011 characters] ... 1) 1) 1) 1) 1)
  [exit status 0]
  ```
- **Actual:**
  ```text
  (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+ (+  ... [6011 characters] ... 1) 1) 1) 1) 1)
  [exit status 0]
  ```
- **Matches expectation:** yes

### 41. `unmatched_open_paren` - PASS

- **Purpose:** A '(' is never closed
- **Run as:** source file `test/lab3/inputs/unmatched_open_paren.ez`
- **Input:**
  ```text
  (1 + 2
  ```
- **Expected:**
  ```text
  [line 1, col 7] Error at end of line: Expected ')' after expression.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 7] Error at end of line: Expected ')' after expression.
  [exit status 65]
  ```
- **Cause:** The group's expression ends at the end of the line, but the parser needs a ')'.
- **Matches expectation:** yes

### 42. `unmatched_nested_open_paren` - PASS

- **Purpose:** Only one of two '(' is closed
- **Run as:** source file `test/lab3/inputs/unmatched_nested_open_paren.ez`
- **Input:**
  ```text
  ((1 + 2)
  ```
- **Expected:**
  ```text
  [line 1, col 9] Error at end of line: Expected ')' after expression.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 9] Error at end of line: Expected ')' after expression.
  [exit status 65]
  ```
- **Cause:** The inner group closes, but the outer group is still waiting for its ')'.
- **Matches expectation:** yes

### 43. `unmatched_close_paren` - PASS

- **Purpose:** A ')' with no '('
- **Run as:** source file `test/lab3/inputs/unmatched_close_paren.ez`
- **Input:**
  ```text
  1 + 2)
  ```
- **Expected:**
  ```text
  [line 1, col 6] Error at ')': Unexpected ')' after expression: no matching '('.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 6] Error at ')': Unexpected ')' after expression: no matching '('.
  [exit status 65]
  ```
- **Cause:** The expression 1 + 2 is complete, so the ')' that follows has nothing to close.
- **Matches expectation:** yes

### 44. `extra_close_after_group` - PASS

- **Purpose:** One ')' too many after a group
- **Run as:** source file `test/lab3/inputs/extra_close_after_group.ez`
- **Input:**
  ```text
  (1 + 2))
  ```
- **Expected:**
  ```text
  [line 1, col 8] Error at ')': Unexpected ')' after expression: no matching '('.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 8] Error at ')': Unexpected ')' after expression: no matching '('.
  [exit status 65]
  ```
- **Cause:** The group is complete after the first ')'; the second one is unmatched.
- **Matches expectation:** yes

### 45. `missing_right_operand` - PASS

- **Purpose:** Binary operator at the end of the input
- **Run as:** source file `test/lab3/inputs/missing_right_operand.ez`
- **Input:**
  ```text
  1 +
  ```
- **Expected:**
  ```text
  [line 1, col 4] Error at end of line: Missing right operand for '+'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 4] Error at end of line: Missing right operand for '+'.
  [exit status 65]
  ```
- **Cause:** After '+' the parser needs a right operand but the line ends.
- **Matches expectation:** yes

### 46. `missing_operand_unary_minus` - PASS

- **Purpose:** Unary minus with nothing after it
- **Run as:** source file `test/lab3/inputs/missing_operand_unary_minus.ez`
- **Input:**
  ```text
  -
  ```
- **Expected:**
  ```text
  [line 1, col 2] Error at end of line: Missing right operand for '-'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 2] Error at end of line: Missing right operand for '-'.
  [exit status 65]
  ```
- **Cause:** A unary operator must be followed by an operand.
- **Matches expectation:** yes

### 47. `missing_operand_not` - PASS

- **Purpose:** `not` with nothing after it
- **Run as:** source file `test/lab3/inputs/missing_operand_not.ez`
- **Input:**
  ```text
  not
  ```
- **Expected:**
  ```text
  [line 1, col 4] Error at end of line: Missing right operand for 'not'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 4] Error at end of line: Missing right operand for 'not'.
  [exit status 65]
  ```
- **Cause:** A unary operator must be followed by an operand.
- **Matches expectation:** yes

### 48. `missing_operand_before_close` - PASS

- **Purpose:** Right operand missing before a ')'
- **Run as:** source file `test/lab3/inputs/missing_operand_before_close.ez`
- **Input:**
  ```text
  (1 + )
  ```
- **Expected:**
  ```text
  [line 1, col 6] Error at ')': Missing right operand for '+'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 6] Error at ')': Missing right operand for '+'.
  [exit status 65]
  ```
- **Cause:** The ')' appears where the right operand of '+' should be.
- **Matches expectation:** yes

### 49. `operator_after_operator` - PASS

- **Purpose:** Two binary operators in a row
- **Run as:** source file `test/lab3/inputs/operator_after_operator.ez`
- **Input:**
  ```text
  1 + * 2
  ```
- **Expected:**
  ```text
  [line 1, col 5] Error at '*': Missing right operand for '+'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 5] Error at '*': Missing right operand for '+'.
  [exit status 65]
  ```
- **Cause:** '*' cannot start an operand, so '+' is missing its right operand.
- **Matches expectation:** yes

### 50. `empty_group` - PASS

- **Purpose:** Parentheses with nothing inside
- **Run as:** source file `test/lab3/inputs/empty_group.ez`
- **Input:**
  ```text
  ()
  ```
- **Expected:**
  ```text
  [line 1, col 2] Error at ')': Expect expression.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 2] Error at ')': Expect expression.
  [exit status 65]
  ```
- **Cause:** A group must contain an expression.
- **Matches expectation:** yes

### 51. `missing_left_operand` - PASS

- **Purpose:** Binary operator with no left operand (extra credit)
- **Run as:** source file `test/lab3/inputs/missing_left_operand.ez`
- **Input:**
  ```text
  * 3
  ```
- **Expected:**
  ```text
  [line 1, col 1] Error at '*': Missing left operand for '*'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 1] Error at '*': Missing left operand for '*'.
  [exit status 65]
  ```
- **Cause:** '*' needs an expression on its left, but the input starts with it.
- **Matches expectation:** yes

### 52. `missing_left_operand_in_group` - PASS

- **Purpose:** Missing left operand just after '('  (extra credit)
- **Run as:** source file `test/lab3/inputs/missing_left_operand_in_group.ez`
- **Input:**
  ```text
  (== 2)
  ```
- **Expected:**
  ```text
  [line 1, col 2] Error at '==': Missing left operand for '=='.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 2] Error at '==': Missing left operand for '=='.
  [exit status 65]
  ```
- **Cause:** Inside the group, '==' has nothing on its left.
- **Matches expectation:** yes

### 53. `missing_left_operand_logical` - PASS

- **Purpose:** Missing left operand of a logical operator (extra credit)
- **Run as:** source file `test/lab3/inputs/missing_left_operand_logical.ez`
- **Input:**
  ```text
  and x
  ```
- **Expected:**
  ```text
  [line 1, col 1] Error at 'and': Missing left operand for 'and'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 1] Error at 'and': Missing left operand for 'and'.
  [exit status 65]
  ```
- **Cause:** 'and' needs an expression on its left, but the input starts with it.
- **Matches expectation:** yes

### 54. `trailing_tokens` - PASS

- **Purpose:** Two expressions in a row
- **Run as:** source file `test/lab3/inputs/trailing_tokens.ez`
- **Input:**
  ```text
  1 2
  ```
- **Expected:**
  ```text
  [line 1, col 3] Error at '2': Unexpected token after expression. (only one expression is allowed per input).
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 3] Error at '2': Unexpected token after expression. (only one expression is allowed per input).
  [exit status 65]
  ```
- **Cause:** 1 is a complete expression; the parser must see the end of the input next, not 2.
- **Matches expectation:** yes

### 55. `trailing_identifier` - PASS

- **Purpose:** A complete expression followed by a name
- **Run as:** source file `test/lab3/inputs/trailing_identifier.ez`
- **Input:**
  ```text
  1 + 2 abc
  ```
- **Expected:**
  ```text
  [line 1, col 7] Error at 'abc': Unexpected token after expression. (only one expression is allowed per input).
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 7] Error at 'abc': Unexpected token after expression. (only one expression is allowed per input).
  [exit status 65]
  ```
- **Cause:** 1 + 2 is complete, then 'abc' has no operator joining it.
- **Matches expectation:** yes

### 56. `second_line_is_trailing` - PASS

- **Purpose:** A second expression on the next line
- **Run as:** source file `test/lab3/inputs/second_line_is_trailing.ez`
- **Input:**
  ```text
  1 + 2
  3 + 4
  ```
- **Expected:**
  ```text
  [line 2, col 1] Error at '3': Unexpected token after expression. (only one expression is allowed per input).
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 1] Error at '3': Unexpected token after expression. (only one expression is allowed per input).
  [exit status 65]
  ```
- **Cause:** Only one expression is allowed per input, so anything on line 2 is left over.
- **Matches expectation:** yes

### 57. `expression_split_across_lines` - PASS

- **Purpose:** Operator at the end of a line
- **Run as:** source file `test/lab3/inputs/expression_split_across_lines.ez`
- **Input:**
  ```text
  1 +
  2
  ```
- **Expected:**
  ```text
  [line 1, col 4] Error at end of line: Missing right operand for '+'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 4] Error at end of line: Missing right operand for '+'.
  [exit status 65]
  ```
- **Cause:** A line break ends the expression; Eezee does not continue it on the next line.
- **Matches expectation:** yes

### 58. `unexpected_keyword_operand` - PASS

- **Purpose:** A keyword where an operand should be
- **Run as:** source file `test/lab3/inputs/unexpected_keyword_operand.ez`
- **Input:**
  ```text
  1 + let
  ```
- **Expected:**
  ```text
  [line 1, col 5] Error at 'let': Missing right operand for '+'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 5] Error at 'let': Missing right operand for '+'.
  [exit status 65]
  ```
- **Cause:** 'let' cannot start an expression, so '+' has no right operand.
- **Matches expectation:** yes

### 59. `keyword_at_start` - PASS

- **Purpose:** A statement keyword at the start
- **Run as:** source file `test/lab3/inputs/keyword_at_start.ez`
- **Input:**
  ```text
  let x
  ```
- **Expected:**
  ```text
  [line 1, col 1] Error at 'let': Expect expression.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 1] Error at 'let': Expect expression.
  [exit status 65]
  ```
- **Cause:** 'let' begins a statement, not an expression.
- **Matches expectation:** yes

### 60. `assignment_is_not_expression` - PASS

- **Purpose:** '=' is not an expression operator
- **Run as:** source file `test/lab3/inputs/assignment_is_not_expression.ez`
- **Input:**
  ```text
  a = 1
  ```
- **Expected:**
  ```text
  [line 1, col 3] Error at '=': Unexpected token after expression. (only one expression is allowed per input).
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 3] Error at '=': Unexpected token after expression. (only one expression is allowed per input).
  [exit status 65]
  ```
- **Cause:** a is a complete expression; '=' cannot continue it.
- **Matches expectation:** yes

### 61. `double_minus_is_one_token` - PASS

- **Purpose:** '--' scans as the decrement token, not two minuses
- **Run as:** source file `test/lab3/inputs/double_minus_is_one_token.ez`
- **Input:**
  ```text
  --5
  ```
- **Expected:**
  ```text
  [line 1, col 1] Error at '--': Expect expression.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 1] Error at '--': Expect expression.
  [exit status 65]
  ```
- **Cause:** '--' is postfix-only, so it cannot start an expression.
- **Matches expectation:** yes

### 62. `unterminated_list` - PASS

- **Purpose:** A '[' is never closed
- **Run as:** source file `test/lab3/inputs/unterminated_list.ez`
- **Input:**
  ```text
  [1, 2
  ```
- **Expected:**
  ```text
  [line 1, col 6] Error at end of line: Expected ']' after list elements.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 6] Error at end of line: Expected ']' after list elements.
  [exit status 65]
  ```
- **Cause:** The list elements end at the end of the line but the parser needs a ']'.
- **Matches expectation:** yes

### 63. `trailing_comma_in_list` - PASS

- **Purpose:** Comma with no element after it
- **Run as:** source file `test/lab3/inputs/trailing_comma_in_list.ez`
- **Input:**
  ```text
  [1, 2,]
  ```
- **Expected:**
  ```text
  [line 1, col 7] Error at ']': Expect expression.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 7] Error at ']': Expect expression.
  [exit status 65]
  ```
- **Cause:** After a ',' another element is required.
- **Matches expectation:** yes

### 64. `unterminated_index` - PASS

- **Purpose:** An index '[' is never closed
- **Run as:** source file `test/lab3/inputs/unterminated_index.ez`
- **Input:**
  ```text
  nums[1
  ```
- **Expected:**
  ```text
  [line 1, col 7] Error at end of line: Expected ']' after index.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 7] Error at end of line: Expected ']' after index.
  [exit status 65]
  ```
- **Cause:** The index expression ends at the end of the line but the parser needs a ']'.
- **Matches expectation:** yes

### 65. `empty_index` - PASS

- **Purpose:** Index with nothing inside
- **Run as:** source file `test/lab3/inputs/empty_index.ez`
- **Input:**
  ```text
  nums[]
  ```
- **Expected:**
  ```text
  [line 1, col 6] Error at ']': Expect expression.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 6] Error at ']': Expect expression.
  [exit status 65]
  ```
- **Cause:** An index must contain an expression.
- **Matches expectation:** yes

### 66. `unterminated_call` - PASS

- **Purpose:** A call '(' is never closed
- **Run as:** source file `test/lab3/inputs/unterminated_call.ez`
- **Input:**
  ```text
  f(1, 2
  ```
- **Expected:**
  ```text
  [line 1, col 7] Error at end of line: Expected ')' after arguments.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 7] Error at end of line: Expected ')' after arguments.
  [exit status 65]
  ```
- **Cause:** The argument list ends at the end of the line but the parser needs a ')'.
- **Matches expectation:** yes

### 67. `trailing_comma_in_call` - PASS

- **Purpose:** Comma with no argument after it
- **Run as:** source file `test/lab3/inputs/trailing_comma_in_call.ez`
- **Input:**
  ```text
  f(1,)
  ```
- **Expected:**
  ```text
  [line 1, col 5] Error at ')': Expect expression.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 5] Error at ')': Expect expression.
  [exit status 65]
  ```
- **Cause:** After a ',' another argument is required.
- **Matches expectation:** yes

### 68. `mismatched_brackets` - PASS

- **Purpose:** Call opened with '(' but closed with ']'
- **Run as:** source file `test/lab3/inputs/mismatched_brackets.ez`
- **Input:**
  ```text
  f(1]
  ```
- **Expected:**
  ```text
  [line 1, col 4] Error at ']': Expected ')' after arguments.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 4] Error at ']': Expected ')' after arguments.
  [exit status 65]
  ```
- **Cause:** The argument list must be closed by ')'.
- **Matches expectation:** yes

### 69. `unmatched_close_bracket` - PASS

- **Purpose:** A ']' with no '['
- **Run as:** source file `test/lab3/inputs/unmatched_close_bracket.ez`
- **Input:**
  ```text
  1]
  ```
- **Expected:**
  ```text
  [line 1, col 2] Error at ']': Unexpected ']' after expression: no matching '['.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 2] Error at ']': Unexpected ']' after expression: no matching '['.
  [exit status 65]
  ```
- **Cause:** 1 is complete, so the ']' that follows has nothing to close.
- **Matches expectation:** yes

### 70. `invalid_postfix_target_literal` - PASS

- **Purpose:** ++ applied to a literal
- **Run as:** source file `test/lab3/inputs/invalid_postfix_target_literal.ez`
- **Input:**
  ```text
  5++
  ```
- **Expected:**
  ```text
  [line 1, col 2] Error at '++': Invalid target for '++': expected a variable or list element.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 2] Error at '++': Invalid target for '++': expected a variable or list element.
  [exit status 65]
  ```
- **Cause:** Only a variable or a list element can be incremented.
- **Matches expectation:** yes

### 71. `invalid_postfix_target_group` - PASS

- **Purpose:** -- applied to a parenthesized variable
- **Run as:** source file `test/lab3/inputs/invalid_postfix_target_group.ez`
- **Input:**
  ```text
  (i)--
  ```
- **Expected:**
  ```text
  [line 1, col 4] Error at '--': Invalid target for '--': expected a variable or list element.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 4] Error at '--': Invalid target for '--': expected a variable or list element.
  [exit status 65]
  ```
- **Cause:** A group is not a variable or list element, even if it contains one.
- **Matches expectation:** yes

### 72. `double_postfix` - PASS

- **Purpose:** Two postfix operators in a row
- **Run as:** source file `test/lab3/inputs/double_postfix.ez`
- **Input:**
  ```text
  i++ ++
  ```
- **Expected:**
  ```text
  [line 1, col 5] Error at '++': Unexpected token after expression. (only one expression is allowed per input).
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 5] Error at '++': Unexpected token after expression. (only one expression is allowed per input).
  [exit status 65]
  ```
- **Cause:** The grammar allows at most one postfix operator.
- **Matches expectation:** yes

### 73. `empty_source` - PASS

- **Purpose:** A file with no expression at all
- **Run as:** source file `test/lab3/inputs/empty_source.ez`
- **Input:**
  ```text
  (empty)
  ```
- **Expected:**
  ```text
  [line 1, col 1] Error at end of input: Expect expression.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 1] Error at end of input: Expect expression.
  [exit status 65]
  ```
- **Cause:** There is nothing to parse; exactly one expression is required.
- **Matches expectation:** yes

### 74. `comment_only_source` - PASS

- **Purpose:** A file containing only a comment
- **Run as:** source file `test/lab3/inputs/comment_only_source.ez`
- **Input:**
  ```text
  // nothing here
  ```
- **Expected:**
  ```text
  [line 2, col 1] Error at end of input: Expect expression.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 2, col 1] Error at end of input: Expect expression.
  [exit status 65]
  ```
- **Cause:** Comments are skipped, leaving no expression.
- **Matches expectation:** yes

### 75. `deep_nesting_error` - PASS

- **Purpose:** 500 nested groups are reported, not crashed on
- **Run as:** source file `test/lab3/inputs/deep_nesting_error.ez`
- **Input:**
  ```text
  (((((((((((((((((((((((((((((((((((((((((((((((((((((((((((( ... [1003 characters] ... ))))))))))))))))))))))))))))\n
  ```
- **Expected:**
  ```text
  stderr contains: Expression is nested too deeply
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1, col 235] Error at '(': Expression is nested too deeply: recursion limit of 4000 exceeded.
  [exit status 65]
  ```
- **Cause:** Nesting this deep exceeds the parser's recursion budget; it is reported as an error.
- **Matches expectation:** yes

### 76. `lexical_unexpected_character` - PASS

- **Purpose:** Scanner error: unknown character
- **Run as:** source file `test/lab3/inputs/lexical_unexpected_character.ez`
- **Input:**
  ```text
  1 + @
  ```
- **Expected:**
  ```text
  [line 1] Error: Unexpected character '@'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1] Error: Unexpected character '@'.
  [exit status 65]
  ```
- **Cause:** '@' is not part of the language.
- **Matches expectation:** yes

### 77. `lexical_unterminated_string` - PASS

- **Purpose:** Scanner error: string never closed
- **Run as:** source file `test/lab3/inputs/lexical_unterminated_string.ez`
- **Input:**
  ```text
  "abc
  ```
- **Expected:**
  ```text
  [line 1] Error: Unterminated string.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1] Error: Unterminated string.
  [exit status 65]
  ```
- **Cause:** The closing quote is missing.
- **Matches expectation:** yes

### 78. `lexical_invalid_number` - PASS

- **Purpose:** Scanner error: letters glued to a number
- **Run as:** source file `test/lab3/inputs/lexical_invalid_number.ez`
- **Input:**
  ```text
  12abc
  ```
- **Expected:**
  ```text
  [line 1] Error: Invalid number literal '12abc'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1] Error: Invalid number literal '12abc'.
  [exit status 65]
  ```
- **Cause:** A number cannot be followed by letters.
- **Matches expectation:** yes

### 79. `lexical_error_after_valid_expression` - PASS

- **Purpose:** A valid expression plus a bad character: no AST
- **Run as:** source file `test/lab3/inputs/lexical_error_after_valid_expression.ez`
- **Input:**
  ```text
  (1 + 2) $
  ```
- **Expected:**
  ```text
  [line 1] Error: Unexpected character '$'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1] Error: Unexpected character '$'.
  [exit status 65]
  ```
- **Cause:** The scanner error stops the pipeline, so the valid part is not printed.
- **Matches expectation:** yes

### 80. `lexical_error_hides_syntax_error` - PASS

- **Purpose:** Lexical errors are reported instead of parsing
- **Run as:** source file `test/lab3/inputs/lexical_error_hides_syntax_error.ez`
- **Input:**
  ```text
  (1 + @
  ```
- **Expected:**
  ```text
  [line 1] Error: Unexpected character '@'.
  [exit status 65]
  ```
- **Actual:**
  ```text
  [line 1] Error: Unexpected character '@'.
  [exit status 65]
  ```
- **Cause:** Only the lexical error is reported; the missing ')' is not looked at.
- **Matches expectation:** yes

### 81. `repl_single_expression` - PASS

- **Purpose:** One expression typed at the prompt
- **Run as:** interactive
- **Input:**
  ```text
  1 + 2 * 3
  ```
- **Expected:**
  ```text
  stdout: (+ 1 (* 2 3))
  ```
- **Actual:**
  ```text
  stdout: (+ 1 (* 2 3))
  ```
- **Matches expectation:** yes

### 82. `repl_several_expressions` - PASS

- **Purpose:** Several expressions in one session
- **Run as:** interactive
- **Input:**
  ```text
  1
  -2
  (3)
  ```
- **Expected:**
  ```text
  stdout: 1 | (- 2) | (group 3)
  ```
- **Actual:**
  ```text
  stdout: 1 | (- 2) | (group 3)
  ```
- **Matches expectation:** yes

### 83. `repl_indented_expression` - PASS

- **Purpose:** Leading spaces are accepted
- **Run as:** interactive
- **Input:**
  ```text
     1 + 2
  ```
- **Expected:**
  ```text
  stdout: (+ 1 2)
  ```
- **Actual:**
  ```text
  stdout: (+ 1 2)
  ```
- **Matches expectation:** yes

### 84. `repl_blank_lines_ignored` - PASS

- **Purpose:** Empty and whitespace-only lines do nothing
- **Run as:** interactive
- **Input:**
  ```text
  
     
  5
  ```
- **Expected:**
  ```text
  stdout: 5
  ```
- **Actual:**
  ```text
  stdout: 5
  ```
- **Matches expectation:** yes

### 85. `repl_quit_stops_session` - PASS

- **Purpose:** :quit ends the session; later lines are not run
- **Run as:** interactive
- **Input:**
  ```text
  1
  :quit
  2
  ```
- **Expected:**
  ```text
  stdout: 1
  ```
- **Actual:**
  ```text
  stdout: 1
  ```
- **Matches expectation:** yes

### 86. `repl_recovers_after_syntax_error` - PASS

- **Purpose:** Syntax error, then a valid expression
- **Run as:** interactive
- **Input:**
  ```text
  (1 + 2
  3 * 4
  ```
- **Expected:**
  ```text
  stdout: (* 3 4)
  stderr: [line 1, col 7] Error at end of line: Expected ')' after expression.
  ```
- **Actual:**
  ```text
  stdout: (* 3 4)
  stderr: [line 1, col 7] Error at end of line: Expected ')' after expression.
  ```
- **Matches expectation:** yes

### 87. `repl_recovers_after_lexical_error` - PASS

- **Purpose:** Lexical error, then a valid expression
- **Run as:** interactive
- **Input:**
  ```text
  1 + @
  2 + 3
  ```
- **Expected:**
  ```text
  stdout: (+ 2 3)
  stderr: [line 1] Error: Unexpected character '@'.
  ```
- **Actual:**
  ```text
  stdout: (+ 2 3)
  stderr: [line 1] Error: Unexpected character '@'.
  ```
- **Matches expectation:** yes

### 88. `repl_recovers_after_trailing_tokens` - PASS

- **Purpose:** Trailing token, then a valid expression
- **Run as:** interactive
- **Input:**
  ```text
  1 2
  7
  ```
- **Expected:**
  ```text
  stdout: 7
  stderr: [line 1, col 3] Error at '2': Unexpected token after expression. (only one expression is allowed per input).
  ```
- **Actual:**
  ```text
  stdout: 7
  stderr: [line 1, col 3] Error at '2': Unexpected token after expression. (only one expression is allowed per input).
  ```
- **Matches expectation:** yes

### 89. `repl_several_errors_then_success` - PASS

- **Purpose:** Three different errors in a row, then success
- **Run as:** interactive
- **Input:**
  ```text
  * 3
  1 +
  )
  42
  ```
- **Expected:**
  ```text
  stdout: 42
  stderr: [line 1, col 1] Error at '*': Missing left operand for '*'.
          [line 1, col 4] Error at end of line: Missing right operand for '+'.
          [line 1, col 1] Error at ')': Expect expression.
  ```
- **Actual:**
  ```text
  stdout: 42
  stderr: [line 1, col 1] Error at '*': Missing left operand for '*'.
          [line 1, col 4] Error at end of line: Missing right operand for '+'.
          [line 1, col 1] Error at ')': Expect expression.
  ```
- **Matches expectation:** yes

### 90. `repl_paste_two_lines_is_error` - PASS

- **Purpose:** :paste input is still one expression per input
- **Run as:** interactive
- **Input:**
  ```text
  :paste
  1 +
  2
  
  3
  ```
- **Expected:**
  ```text
  stdout: 3
  stderr: [line 1, col 4] Error at end of line: Missing right operand for '+'.
  ```
- **Actual:**
  ```text
  stdout: 3
  stderr: [line 1, col 4] Error at end of line: Missing right operand for '+'.
  ```
- **Matches expectation:** yes

### 91. `cli_missing_file` - PASS

- **Purpose:** A script path that does not exist
- **Run as:** source file `no_such_file.ez`
- **Input:**
  ```text
  (file does not exist)
  ```
- **Expected:**
  ```text
  stderr starts with 'Could not read path'
  [exit status 66]
  ```
- **Actual:**
  ```text
  Could not read path '/home/squishy/CIS343/lab/test/lab3/inputs/no_such_file.ez': [Errno 2] No such file or directory: '/home/squishy/CIS343/lab/test/lab3/inputs/no_such_file.ez'
  [exit status 66]
  ```
- **Cause:** The file cannot be opened.
- **Matches expectation:** yes

### 92. `cli_too_many_args` - PASS

- **Purpose:** More than one script argument
- **Run as:** command line `eezee.py a.ez b.ez`
- **Input:**
  ```text
  (two file arguments)
  ```
- **Expected:**
  ```text
  usage message on stderr
  [exit status 64]
  ```
- **Actual:**
  ```text
  Usage: python src/eezee.py [--tokens] [script]
  [exit status 64]
  ```
- **Cause:** Only zero or one script is accepted.
- **Matches expectation:** yes

## Known Limitations

- Only the first syntax error in an input is reported.
- An expression must fit on one line. A line break in the middle, or a second expression on a later line, is an error.
- Lexical errors show a line number only (no column). If the scanner reports an error, the parser is not run.
- Nesting deeper than about 230 groups is reported as `Expression is nested too deeply` instead of being parsed.
- Assignment, `.` access and statements are not in this lab's grammar, so `a = 1` is a syntax error.
- No tests are failing.

<!-- end AI code -->

## Extra Credit Request

I am requesting extra credit for the following features:

1. Detecting a missing left operand in a binary expression.
    - When a binary operator apppears where an operand should start and it has nothing before it, the parser prints a detailed message instead of something generic.
    - Example: 
        ```
        * 3 -> [line 1, col 1] Error at '*': Missing left operand for '*'.
        (== 2) -> [line 1, col 2] Error at '==': Missing left operand for '=='.
        and x -> [line 1, col 1] Error at 'and': Missing left operand for 'and'
        ```
    - It applies to every binary operator (`or and == != > >= < <= + * / %`). `-` is not included because it is valid unary minus at the start. 
    - The parser has to differentiate between two different situations with the same result. Example: 
        - In `1 + * 2` the `*` is in the wrong place, but the real problem is the missing right operand of the plus. The message depends on the token before it, after an operator it reports `Missing right operand for '+'.` and only after the start of the input (`(`, `[`, or `,`) does it report a missing left operand.
    - The message is given in every nesting context. 

**Tests:**

> `missing_left_operand`, `missing_left_operand_in_group`, `missing_left_operand_logical` (`operator_after_operator` for right operand case), and `repl_several_errors_then_success` in interactive mode.