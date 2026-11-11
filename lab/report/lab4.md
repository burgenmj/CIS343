# Lab04 - Statements

This lab adds expression statements and print statements.

## Setup and Running

*Running from the repository root.* 

<!--- start AI code --->
```bash
# Run a program
python src/eezee.py path/to/program.ez

# Interactive mode: type one statement per line (:quit, Ctrl-D or Ctrl-C to exit, :paste for several lines)
python src/eezee.
# Tests
python test/lab4/run_tests.py             # all Lab 4 tests (exit status 0 means everything passed)
python test/lab4/run_tests.py --markdown  # the Test Results section below
python test/lab3/run_tests.py             # earlier suites still pass

# Show how a program parsed, as LISP (no execution)
python src/eezee.py --stmts path/to/program.ez

# Flags for earlier lab support
python src/eezee.py --ast path/to/expression.ez       # Lab 3: one expression, printed as an AST
python src/eezee.py --eval                            # midterm: evaluate expressions at the prompt
python src/eezee.py --explain                         # midterm: scan result, LISP, AST, evaluation order
python src/eezee.py --tokens path/to/file.ez          # Lab 1: print the token stream
```

Exit status: 0 on success, 65 for a lexical, syntax or runtime error, 66 if the file cannot be read, 64 for a usage error.
<!--- end AI code --->

## Test Cases

### Test 1

`test/lab4/inputs/handout_test_1.ez`

```
"one" true
out 2 +
```

```
$ python src/eezee.py test/lab4/inputs/handout_test_1.ez
[line 1, col 7] Error at 'true': Expected end of line after expression.
[line 2, col 8] Error at end of line: Missing right operand for '+'.
```

`[exit status 65]`

### Test 2

`test/lab4/inputs/handout_test_2.ez`

```
4 + 2
out "one"
out true
out 1 + 2
out null
```

```
$ python src/eezee.py test/lab4/inputs/handout_test_2.ez
one
true
3
null
```

`[exit status 0]`