# Lab02 - AST Printer

## Expression Grammar

```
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

## Design Choices Relative to Lox

| Area | Lox | Eezee | Why |
| --- | --- | --- | --- |
| Null literal | `nil` | `null` | Matches existing keyword |
| Number literal | always a double | `int` or `float` | Matches existing implementation, `123` and `123.0` will print differently |
| Logical NOT | `!` only | `!` and `not` | Both build the same `Unary` node and print their own lexeme |
| Modulo | (none) | `%` in `factor` | Matches existing tokens |
| Postfix `++` `--` | (none) | `Postfix` node | `a++` means `a = a + 1`, it has its own level above `unary` |
| `not` precedence | (none) | same level as `!` | So `not a == b` means `(not a) == b`, not `not (a == b)` as in Python |
| User input | (none) | `Read` node | `read` is a keyword that is a value, so it is a `primary` |
| Lists | (none) | `List_literal`, `Index` | `[` `]` are tokens and `in` loops over lists |
| Assignment | `Assign` expression | not in this lab | Expressions only; `=` is left for statements |
| Property access | `Get`, `Set`, `this`, `super` | (none) | No classes, so `.` is not an expression |
| Call node | `callee`, `paren`, `arguments` | same | Kept for later error reporting |
| Postfix target | (none) | any `call` in the grammar | The allows `f()++`, a later parser stage should only accept a `Variable` or `Index` |

## AST Classes

| Class | Fields | Grammar Rule |
| --- | --- | --- |
| Literal | value | NUMBER, STRING, true, false, null |
| Variable | name (Token) | IDENTIFIER |
| Grouping | expression | "(" expression ")" |
| Unary | operator, right | ( "!" \| "not" \| "-" ) unary |
| Binary | left, operator, right | equality, comparison, term, factor |
| Logical | left, operator, right | logic_or, logic_and |
| Postfix | target, operator | call ( "++" \| "--" ) |
| Call | callee, paren (Token), arguments (list) | call "(" arguments? ")" |
| Read | keyword (Token) | "read" |
| List_literal | elements (list) | "[" arguments? "]" |
| Index | collection, bracket (Token), index | call "[" expression "]" |

*test/lab2/cases.py imports it as ListLiteral, which is why the test ASTs below use that name.*

<!-- start AI code --->
### Operators and Literals

| Level (low to high) | Operators | Associativity | AST class |
| --- | --- | --- | --- |
| 1 | `or` | left | `Logical` |
| 2 | `and` | left | `Logical` |
| 3 | `==` `!=` | left | `Binary` |
| 4 | `>` `>=` `<` `<=` | left | `Binary` |
| 5 | `+` `-` | left | `Binary` |
| 6 | `*` `/` `%` | left | `Binary` |
| 7 | `!` `not` `-` (prefix) | right | `Unary` |
| 8 | `++` `--` (postfix) | none | `Postfix` |
| 9 | `f(...)` `a[i]` | left | `Call`, `Index` |

| Literal | Written as | Python value stored in `Literal` |
| --- | --- | --- |
| Integer | `42` | `int` |
| Float | `45.67`, `1e3` | `float` |
| String | `"text"` | `str` |
| Boolean | `true`, `false` | `True`, `False` |
| Null | `null` | `None` |
<!-- end AI code --->

## Setup and Running

*Running from the repository root.*

```bash
# Print the handout example tree
python src/ast_printer.py

# Run all Lab 2 tests (exit code 0 means everything passed)
python test/lab2/run_tests.py

# Print the "Test Results" section below as Markdown
python test/lab2/run_tests.py --markdown

# Regenerate the node classes (extra credit)
python src/ast_generate.py
```

### Files

| Path | Purpose |
| --- | --- |
| `src/ast_generate.py` | Generator for the node classes |
| `src/expr.py` | Generated node classes and `ExprVisitor` |
| `src/ast_printer.py` | `AstPrinter` and the demo |
| `test/lab2/cases.py` | The hard-coded ASTs and expected output |
| `test/lab2/run_tests.py` | Test runner |

## Test Results

**All the test cases were written into files by AI for timeliness sake. The `run_tests.py` script was re-written by AI to ensure proper and more efficient testing.**

<!-- start AI code -->
**20/20 tests passed.**

### 1. `lab_example` - PASS

- **Purpose:** The example from the lab handout, written with explicit Token(...) calls
- **Hard-coded AST:**

  ```python
  Binary(
      Unary(Token(TokenType.MINUS, "-", None, 1), Literal(123)),
      Token(TokenType.STAR, "*", None, 1),
      Grouping(Literal(45.67)),
  )
  ```

- **Expected:** `(* (- 123) (group 45.67))`
- **Actual:** `(* (- 123) (group 45.67))`
- **Matches expectation:** yes

### 2. `literal_types` - PASS

- **Purpose:** Every literal type: int, float, string, true, false, null (inside a list)
- **Hard-coded AST:**

  ```python
  ListLiteral([Literal(1), Literal(2.5), Literal("hi"),
               Literal(True), Literal(False), Literal(None)])
  ```

- **Expected:** `(list 1 2.5 "hi" true false null)`
- **Actual:** `(list 1 2.5 "hi" true false null)`
- **Matches expectation:** yes

### 3. `falsy_literal_edges` - PASS

- **Purpose:** 0, 0.0, empty string, false and null stay distinct (Python treats True == 1)
- **Hard-coded AST:**

  ```python
  ListLiteral([Literal(0), Literal(0.0), Literal(""),
               Literal(False), Literal(None)])
  ```

- **Expected:** `(list 0 0.0 "" false null)`
- **Actual:** `(list 0 0.0 "" false null)`
- **Matches expectation:** yes

### 4. `string_escapes` - PASS

- **Purpose:** A string holding a quote, newline, tab and backslash prints escaped on one line
- **Hard-coded AST:**

  ```python
  Literal("say \"hi\"\n\tdone\\")
  ```

- **Expected:** `"say \"hi\"\n\tdone\\"`
- **Actual:** `"say \"hi\"\n\tdone\\"`
- **Matches expectation:** yes

### 5. `unary_operators` - PASS

- **Purpose:** All three unary operators: -, ! and not
- **Hard-coded AST:**

  ```python
  ListLiteral([Unary(MINUS, Literal(5)),
               Unary(BANG, var("flag")),
               Unary(NOT, var("flag"))])
  ```

- **Expected:** `(list (- 5) (! flag) (not flag))`
- **Actual:** `(list (- 5) (! flag) (not flag))`
- **Matches expectation:** yes

### 6. `unary_nesting` - PASS

- **Purpose:** Unary applied to unary
- **Hard-coded AST:**

  ```python
  ListLiteral([Unary(MINUS, Unary(MINUS, Literal(5))),
               Unary(NOT, Unary(BANG, var("done")))])
  ```

- **Expected:** `(list (- (- 5)) (not (! done)))`
- **Actual:** `(list (- (- 5)) (not (! done)))`
- **Matches expectation:** yes

### 7. `arithmetic_precedence` - PASS

- **Purpose:** + - * / % in one tree shaped like 1 + 2 * 3 - 4 / 5 % 6
- **Hard-coded AST:**

  ```python
  Binary(
      Binary(Literal(1), PLUS, Binary(Literal(2), STAR, Literal(3))),
      MINUS,
      Binary(Binary(Literal(4), SLASH, Literal(5)), PERCENT, Literal(6)),
  )
  ```

- **Expected:** `(- (+ 1 (* 2 3)) (% (/ 4 5) 6))`
- **Actual:** `(- (+ 1 (* 2 3)) (% (/ 4 5) 6))`
- **Matches expectation:** yes

### 8. `comparison_and_equality` - PASS

- **Purpose:** All six comparison/equality operators
- **Hard-coded AST:**

  ```python
  ListLiteral([
      Binary(var("x"), GREATER, Literal(1)),
      Binary(var("x"), GREATER_EQUAL, Literal(2)),
      Binary(var("x"), LESS, Literal(3)),
      Binary(var("x"), LESS_EQUAL, Literal(4)),
      Binary(var("x"), EQUAL_EQUAL, Literal(5)),
      Binary(var("x"), BANG_EQUAL, Literal(6)),
  ])
  ```

- **Expected:** `(list (> x 1) (>= x 2) (< x 3) (<= x 4) (== x 5) (!= x 6))`
- **Actual:** `(list (> x 1) (>= x 2) (< x 3) (<= x 4) (== x 5) (!= x 6))`
- **Matches expectation:** yes

### 9. `logical_and_or` - PASS

- **Purpose:** Logical node with both keywords, shaped like a or b and not c
- **Hard-coded AST:**

  ```python
  Logical(var("a"), OR, Logical(var("b"), AND, Unary(NOT, var("c"))))
  ```

- **Expected:** `(or a (and b (not c)))`
- **Actual:** `(or a (and b (not c)))`
- **Matches expectation:** yes

### 10. `grouping_overrides_precedence` - PASS

- **Purpose:** Grouping keeps (1 + 2) * 3 distinct from 1 + 2 * 3
- **Hard-coded AST:**

  ```python
  Binary(Grouping(Binary(Literal(1), PLUS, Literal(2))), STAR, Literal(3))
  ```

- **Expected:** `(* (group (+ 1 2)) 3)`
- **Actual:** `(* (group (+ 1 2)) 3)`
- **Matches expectation:** yes

### 11. `postfix_increment_decrement` - PASS

- **Purpose:** Postfix ++ and -- on variables
- **Hard-coded AST:**

  ```python
  ListLiteral([Postfix(var("i"), PLUS_PLUS), Postfix(var("j"), MINUS_MINUS)])
  ```

- **Expected:** `(list (post++ i) (post-- j))`
- **Actual:** `(list (post++ i) (post-- j))`
- **Matches expectation:** yes

### 12. `call_with_arguments` - PASS

- **Purpose:** Call with a literal argument and an expression argument
- **Hard-coded AST:**

  ```python
  Call(var("add"), RIGHT_PAREN, [Literal(1), Binary(var("x"), STAR, Literal(2))])
  ```

- **Expected:** `(call add 1 (* x 2))`
- **Actual:** `(call add 1 (* x 2))`
- **Matches expectation:** yes

### 13. `call_no_arguments` - PASS

- **Purpose:** Call with an empty argument list prints no extra space
- **Hard-coded AST:**

  ```python
  Call(var("ret"), RIGHT_PAREN, [])
  ```

- **Expected:** `(call ret)`
- **Actual:** `(call ret)`
- **Matches expectation:** yes

### 14. `call_index_chain` - PASS

- **Purpose:** Chained postfix forms: f(1)[0](2)
- **Hard-coded AST:**

  ```python
  Call(
      Index(Call(var("f"), RIGHT_PAREN, [Literal(1)]), RIGHT_BRACKET, Literal(0)),
      RIGHT_PAREN,
      [Literal(2)],
  )
  ```

- **Expected:** `(call (index (call f 1) 0) 2)`
- **Actual:** `(call (index (call f 1) 0) 2)`
- **Matches expectation:** yes

### 15. `read_expression` - PASS

- **Purpose:** The read expression used as an operand
- **Hard-coded AST:**

  ```python
  Binary(Literal("n: "), PLUS, Read(READ))
  ```

- **Expected:** `(+ "n: " (read))`
- **Actual:** `(+ "n: " (read))`
- **Matches expectation:** yes

### 16. `lists_and_index` - PASS

- **Purpose:** Nested list, empty list, and indexing with an expression
- **Hard-coded AST:**

  ```python
  ListLiteral([
      ListLiteral([Literal(1), Literal(2)]),
      ListLiteral([]),
      Index(var("nums"), RIGHT_BRACKET, Binary(var("i"), PLUS, Literal(1))),
  ])
  ```

- **Expected:** `(list (list 1 2) (list) (index nums (+ i 1)))`
- **Actual:** `(list (list 1 2) (list) (index nums (+ i 1)))`
- **Matches expectation:** yes

### 17. `deeply_nested_mixed` - PASS

- **Purpose:** Every kind of node nested: variable > 10 and not (boo == true or nums[0] != null)
- **Hard-coded AST:**

  ```python
  Logical(
      Binary(var("variable"), GREATER, Literal(10)),
      AND,
      Unary(NOT, Grouping(
          Logical(
              Binary(var("boo"), EQUAL_EQUAL, Literal(True)),
              OR,
              Binary(Index(var("nums"), RIGHT_BRACKET, Literal(0)), BANG_EQUAL, Literal(None)),
          )
      )),
  )
  ```

- **Expected:** `(and (> variable 10) (not (group (or (== boo true) (!= (index nums 0) null)))))`
- **Actual:** `(and (> variable 10) (not (group (or (== boo true) (!= (index nums 0) null)))))`
- **Matches expectation:** yes

### 18. `ast_classes_store_fields` - PASS

- **Purpose:** Each node class keeps every constructor argument as an attribute
- **Expected:** `all 11 classes store every field`
- **Actual:** `all 11 classes store every field`
- **Matches expectation:** yes

### 19. `generated_file_up_to_date` - PASS

- **Purpose:** src/expr.py matches what src/ast_generate.py generates
- **Expected:** `identical`
- **Actual:** `identical`
- **Matches expectation:** yes

### 20. `demo_cli` - PASS

- **Purpose:** `python src/ast_printer.py` prints the handout example
- **Expected:** `(* (- 123) (group 45.67))`
- **Actual:** `(* (- 123) (group 45.67))`
- **Matches expectation:** yes

## Known Limitations

- There is no parser yet, so the trees are only built by hand. The grammar is not checked by running it.
- `Postfix` accepts any expression as its target. The grammar says `call`, so `f()++` is representable. Rejecting it is a later job for the parser.
- Printed strings use JSON-style escapes (`\n`, `\t`, `\"`, `\\`, and `\u0000` for `\0`), which may differ from how the source was written.
- Floats print with Python's `str`, so `1e3` prints as `1000.0` and very large or small values print as `1e+20`.
- `Literal(True)` and `Literal(1)` are told apart with `is`, so a value such as `numpy.bool_` would not print as `true`.
- No tests are failing.

<!-- end AI code -->

## Extra Credit Request

I am resquesting extra credit for the following features:

1. `src/ast_generate.py` writes `src/expr.py`, so the node classes are not written by hand. This is the textbook's `GenerateAst` tool, written in Python.

- `EXPRESSIONS` lists each node’s name in snake_case, its fields, and its grammar rule. The generator turns it into the `Expr` base class, the `ExprVisitor` interface with one abstract method per node, and every node class with its constructor and `accept`.
- Adding a node is one line in the table plus a re-run. `AstPrinter` then fails to instantiate until it has the matching `visit_..._expr` method, because `ExprVisitor` uses abstract methods. This keeps a new node from being forgotten.
- Class names come from the table keys (`list_literal` becomes `List_literal`), and the visitor method name uses the key directly (`visit_list_literal_expr`).
- The generated file records the grammar rule of each class as a comment.

**Tests and output:** tests 18 and 19 above. Test 18 builds every generated class with unique values and checks each field is stored. Test 19 regenerates the source in memory and compares it to the committed `src/expr.py`, so the two cannot drift apart.

> ast_classes_store_fields, generated_file_up_to_date

### Running Generator:

```bash
python src/ast_generate.py
# Wrote .../src/expr.py
python test/lab2/run_tests.py
# 20/20 tests passed
```