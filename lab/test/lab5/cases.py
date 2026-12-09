# --- start AI code ---
"""Lab 5 test cases. Expectations are hand-written.

FILE_CASES: name, purpose, source, stdout (list of lines), stderr (exact lines), code
REPL_CASES: name, purpose, stdin, stdout (lines), stderr (exact lines)
"""

TEXTBOOK = '''let a = "global a"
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
'''


def ok(name, purpose, source, stdout):
    return dict(name=name, purpose=purpose, source=source, stdout=stdout, stderr=[], code=0)


def bad(name, purpose, source, stdout, stderr):
    return dict(name=name, purpose=purpose, source=source, stdout=stdout, stderr=stderr, code=65)


FILE_CASES = [
    # ---- declaration, access, assignment
    ok("declare_and_access", "Declare with an initializer, then read it", "let x = 5\nout x\n", ["5"]),
    ok("declare_expression", "Initializer can be any expression", "let x = 1 + 2 * 3\nout x\n", ["7"]),
    ok("missing_initializer_is_null", "`let x` with no initializer defaults to null", "let x\nout x\n", ["null"]),
    ok("assign_changes_value", "Assignment replaces the value", "let x = 1\nx = 2\nout x\n", ["2"]),
    ok("assign_uses_old_value", "Right side sees the old value", "let x = 1\nx = x + 10\nout x\n", ["11"]),
    ok("assign_is_expression", "Assignment yields the assigned value", "let x = 0\nout (x = 4)\nout x\n", ["4", "4"]),
    ok("assign_chain_right_assoc", "a = b = 3 assigns right to left", "let a\nlet b\na = b = 3\nout a\nout b\n", ["3", "3"]),
    ok("assign_changes_type", "Variables are dynamically typed", 'let x = 1\nx = "hi"\nout x\n', ["hi"]),
    ok("variable_in_expression", "Variables work inside larger expressions", "let a = 2\nlet b = 3\nout a * b + 1\n", ["7"]),
    ok("initializer_sees_outer", "`let a = a` reads the OUTER a, not the new one", 'let a = "outer"\n    let a = a\n    out a\n', ["outer"]),
    ok("expression_statement_assign", "A bare assignment is a statement", "let x = 1\nx = 2\n", []),

    # ---- scope
    ok("textbook_scope", "The textbook block scope program", TEXTBOOK,
       ["inner a", "outer b", "global c", "outer a", "outer b", "global c", "global a", "global b", "global c"]),
    ok("block_sees_outer", "A block can read outer variables", "let x = 1\n    out x\n", ["1"]),
    ok("block_assigns_outer", "Assignment in a block changes the outer variable",
       "let x = 1\n    x = 2\nout x\n", ["2"]),
    ok("shadow_does_not_change_outer", "A shadowing let leaves the outer variable alone",
       "let x = 1\n    let x = 2\n    out x\nout x\n", ["2", "1"]),
    ok("nested_blocks", "Three levels deep", "let x = 1\n    let y = 2\n        let z = 3\n        out x + y + z\n", ["6"]),
    ok("sibling_blocks_independent", "Two blocks in a row each get a fresh scope",
       "    let x = 1\n    out x\n    let y = 5\n    out y\n", ["1", "5"]),
    ok("block_then_redeclare_outside", "A name declared in a block can be declared again after it ends",
       "    let x = 1\nlet x = 2\nout x\n", ["2"]),
    ok("indent_tabs_and_comments", "Tab-indented block with a comment line inside",
       "let x = 1\n\t// note\n\tx = x + 1\nout x\n", ["2"]),

    # ---- runtime errors
    bad("undefined_variable_read", "Reading a name that was never declared", "out y\n", [],
        ["[line 1, col 5] Runtime error at 'y': Undefined variable 'y'."]),
    bad("use_before_declaration", "Using a variable on a line before its let",
        "out x\nlet x = 1\n", [], ["[line 1, col 5] Runtime error at 'x': Undefined variable 'x'."]),
    bad("assign_undeclared", "Assigning to a name that was never declared", "z = 1\n", [],
        ["[line 1, col 1] Runtime error at 'z': Undefined variable 'z'. Declare it with 'let' first."]),
    bad("redeclaration_same_scope", "let twice in the same scope", "let x = 1\nlet x = 2\n", [],
        ["[line 2, col 5] Runtime error at 'x': Variable 'x' is already declared in this scope."]),
    bad("redeclaration_in_block", "let twice in the same block", "    let y = 1\n    let y = 2\n", [],
        ["[line 2, col 9] Runtime error at 'y': Variable 'y' is already declared in this scope."]),
    bad("block_variable_gone_after_block", "A block variable is not visible after the block", "    let t = 1\nout t\n", [],
        ["[line 2, col 5] Runtime error at 't': Undefined variable 't'."]),
    bad("self_reference_in_initializer", "let a = a with no outer a", "let a = a\n", [],
        ["[line 1, col 9] Runtime error at 'a': Undefined variable 'a'."]),
    bad("output_before_runtime_error", "Output printed before the error still appears", "out 1\nout nope\n", ["1"],
        ["[line 2, col 5] Runtime error at 'nope': Undefined variable 'nope'."]),

    # ---- syntax errors
    bad("invalid_target_literal", "Assigning to a literal", "1 = 2\n", [],
        ["[line 1, col 3] Error at '=': Invalid assignment target: only a variable can be assigned to."]),
    bad("invalid_target_binary", "Assigning to an expression", "let a\nlet b\na + b = 3\n", [],
        ["[line 3, col 7] Error at '=': Invalid assignment target: only a variable can be assigned to."]),
    bad("invalid_target_group", "A parenthesized variable is not a target", "let a\n(a) = 1\n", [],
        ["[line 2, col 5] Error at '=': Invalid assignment target: only a variable can be assigned to."]),
    bad("invalid_target_call", "Assigning to a call", "f() = 1\n", [],
        ["[line 1, col 5] Error at '=': Invalid assignment target: only a variable can be assigned to."]),
    bad("invalid_target_unary", "Assigning to -a", "let a\n-a = 1\n", [],
        ["[line 2, col 4] Error at '=': Invalid assignment target: only a variable can be assigned to."]),
    bad("invalid_target_postfix", "Assigning to a++", "let a\na++ = 1\n", [],
        ["[line 2, col 5] Error at '=': Invalid assignment target: only a variable can be assigned to."]),
    bad("missing_assign_value", "Assignment with nothing on the right", "let a\na =\n", [],
        ["[line 2, col 4] Error at end of line: Missing right operand for '='."]),
    bad("let_missing_name", "let with no name", "let\n", [],
        ["[line 1, col 4] Error at end of line: Expect variable name after 'let'."]),
    bad("let_name_is_number", "let followed by a number", "let 1 = 2\n", [],
        ["[line 1, col 5] Error at '1': Expect variable name after 'let'."]),
    bad("let_name_is_keyword", "A keyword cannot be a variable name", "let out = 1\n", [],
        ["[line 1, col 5] Error at 'out': Expect variable name after 'let'."]),
    bad("let_missing_value", "let x = with nothing after it", "let x =\n", [],
        ["[line 1, col 8] Error at end of line: Missing right operand for '='."]),
    bad("let_trailing_tokens", "Junk after a declaration", "let x = 1 2\n", [],
        ["[line 1, col 11] Error at '2': Expected end of line after variable declaration."]),
    bad("let_without_equals", "A value without '='", "let x 5\n", [],
        ["[line 1, col 7] Error at '5': Expected end of line after variable declaration."]),
    bad("errors_inside_block_recover", "Two errors in one block are both reported and nothing runs",
        "let a\n    1 = 2\n    let\nout a\n", [],
        ["[line 2, col 7] Error at '=': Invalid assignment target: only a variable can be assigned to.",
         "[line 3, col 8] Error at end of line: Expect variable name after 'let'."]),
    bad("syntax_error_stops_all_output", "A syntax error anywhere means nothing is executed",
        "out 1\nlet\n", [], ["[line 2, col 4] Error at end of line: Expect variable name after 'let'."]),
    bad("block_error_in_nested_expression", "Unmatched ')' inside a block", "    out (1 + 2\n", [],
        ["[line 1, col 15] Error at end of line: Expected ')' after expression."]),

    # ---- block (indentation) errors
    bad("inconsistent_dedent", "Dedent that matches no open block (the 'unmatched brace' case)",
        "    let a = 1\n        let b = 2\n      out a\n", [],
        ["[line 3] Error: Inconsistent indentation: this line does not match any outer block."]),
    bad("inconsistent_dedent_after_nested", "Same error after a nested block", "let x = 1\n    let y = 2\n  out y\n", [],
        ["[line 3] Error: Inconsistent indentation: this line does not match any outer block."]),
]

REPL_CASES = [
    dict(name="repl_variables_persist", purpose="A variable declared on one line is visible on the next",
         stdin="let x = 4\nout x\nx = x + 1\nout x\n", stdout=["4", "5"], stderr=[]),
    dict(name="repl_recovers_after_undefined", purpose="Runtime error, then the session keeps working",
         stdin="out q\nlet q = 1\nout q\n", stdout=["1"],
         stderr=["[line 1, col 5] Runtime error at 'q': Undefined variable 'q'."]),
    dict(name="repl_redeclaration_error", purpose="Redeclaring at the prompt is an error; assignment is the way to change it",
         stdin="let n = 1\nlet n = 2\nn = 3\nout n\n", stdout=["3"],
         stderr=["[line 1, col 5] Runtime error at 'n': Variable 'n' is already declared in this scope."]),
    dict(name="repl_invalid_target", purpose="Invalid target at the prompt, then success",
         stdin="1 = 2\nout 7\n", stdout=["7"],
         stderr=["[line 1, col 3] Error at '=': Invalid assignment target: only a variable can be assigned to."]),
    dict(name="repl_error_inside_block_keeps_scope", purpose="A runtime error inside a block does not leave the REPL in the inner scope",
         stdin="let g = 1\n:paste\n    let h = 2\n    out nope\n\nout g\nout h\n", stdout=["1"],
         stderr=["[line 2, col 9] Runtime error at 'nope': Undefined variable 'nope'.",
                 "[line 1, col 5] Runtime error at 'h': Undefined variable 'h'."]),
    dict(name="repl_paste_block", purpose=":paste runs an indented block with its own scope",
         stdin="let a = 1\n:paste\n    let a = 2\n    out a\n\nout a\n", stdout=["2", "1"], stderr=[]),
]
# --- end AI code ---
