# Midterm

## Additions 

<!--- start AI code --->
- An evaluator. Nothing computes a value, so the REPL can only print the LISP string. The new src/interpreter.py is a visitor like AstPrinter that returns values. It records the order each operator is computed and each node’s result.
- Exact fractions. The sheet expects 2/3, 8/3 and 11/3. Python’s / gives floats, so the evaluator uses fractions.Fraction.
- Coercion. true and false count as 1 and 0 in arithmetic, comparison and ==, so 1 == true is true and (1 == 1) + 2 is 3.
- A tree drawing with results. src/tree_printer.py draws the AST as indented text and can annotate each operator with its result (Binary (+) -> 11/3).
- Two new modes in eezee.py. The default behavior is unchanged, so Lab 3 still passes. --eval evaluates in the REPL, and --explain prints the whole sheet in one run.
<!--- end AI code --->

## Usage

```bash
py src/eezee.py --eval       # REPL: prints the value
py src/eezee.py --explain    # REPL: prints all five parts for each expression
```

## Assumptions

<!--- start AI code --->
- and and or return one of their operands, as Lox does, so 0 or 5 is 5. Booleans print as true and false.
- Variables, calls, read, postfix and indexing give a clear “not supported yet” error instead of crashing, since the expression comes from your name.
- Division or modulo by zero prints an error and the REPL keeps going.
<!--- end AI code --->
