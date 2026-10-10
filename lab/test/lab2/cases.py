from expr import (Literal, Variable, Grouping, Unary, Binary, Logical,
                  Postfix, Call, Read, List_literal as ListLiteral, Index)
from tokens import Token, TokenType

def _tok(type_, lexeme):
    return Token(type_, lexeme, None, 1)

# --- start AI code ---
PLUS = _tok(TokenType.PLUS, "+")
MINUS = _tok(TokenType.MINUS, "-")
STAR = _tok(TokenType.STAR, "*")
SLASH = _tok(TokenType.SLASH, "/")
PERCENT = _tok(TokenType.PERCENT, "%")
BANG = _tok(TokenType.BANG, "!")
NOT = _tok(TokenType.NOT, "not")
GREATER = _tok(TokenType.GREATER, ">")
GREATER_EQUAL = _tok(TokenType.GREATER_EQUAL, ">=")
LESS = _tok(TokenType.LESS, "<")
LESS_EQUAL = _tok(TokenType.LESS_EQUAL, "<=")
EQUAL_EQUAL = _tok(TokenType.EQUAL_EQUAL, "==")
BANG_EQUAL = _tok(TokenType.BANG_EQUAL, "!=")
AND = _tok(TokenType.AND, "and")
OR = _tok(TokenType.OR, "or")
PLUS_PLUS = _tok(TokenType.PLUS_PLUS, "++")
MINUS_MINUS = _tok(TokenType.MINUS_MINUS, "--")
READ = _tok(TokenType.READ, "read")
RIGHT_PAREN = _tok(TokenType.RIGHT_PAREN, ")")
RIGHT_BRACKET = _tok(TokenType.RIGHT_BRACKET, "]")
# --- end AI code ---

def var(name):
    return Variable(_tok(TokenType.IDENTIFIER, name))

NS = dict(globals())

# --- start AI code ---
CASES = [
    dict(
        name="lab_example",
        purpose="The example from the lab handout, written with explicit Token(...) calls",
        ast='''Binary(
    Unary(Token(TokenType.MINUS, "-", None, 1), Literal(123)),
    Token(TokenType.STAR, "*", None, 1),
    Grouping(Literal(45.67)),
)''',
        expected="(* (- 123) (group 45.67))",
    ),
    dict(
        name="literal_types",
        purpose="Every literal type: int, float, string, true, false, null (inside a list)",
        ast='''ListLiteral([Literal(1), Literal(2.5), Literal("hi"),
             Literal(True), Literal(False), Literal(None)])''',
        expected='(list 1 2.5 "hi" true false null)',
    ),
    dict(
        name="falsy_literal_edges",
        purpose="0, 0.0, empty string, false and null stay distinct (Python treats True == 1)",
        ast='''ListLiteral([Literal(0), Literal(0.0), Literal(""),
             Literal(False), Literal(None)])''',
        expected='(list 0 0.0 "" false null)',
    ),
    dict(
        name="string_escapes",
        purpose="A string holding a quote, newline, tab and backslash prints escaped on one line",
        ast=r'''Literal("say \"hi\"\n\tdone\\")''',
        expected=r'"say \"hi\"\n\tdone\\"',
    ),
    dict(
        name="unary_operators",
        purpose="All three unary operators: -, ! and not",
        ast='''ListLiteral([Unary(MINUS, Literal(5)),
             Unary(BANG, var("flag")),
             Unary(NOT, var("flag"))])''',
        expected="(list (- 5) (! flag) (not flag))",
    ),
    dict(
        name="unary_nesting",
        purpose="Unary applied to unary",
        ast='''ListLiteral([Unary(MINUS, Unary(MINUS, Literal(5))),
             Unary(NOT, Unary(BANG, var("done")))])''',
        expected="(list (- (- 5)) (not (! done)))",
    ),
    dict(
        name="arithmetic_precedence",
        purpose="+ - * / % in one tree shaped like 1 + 2 * 3 - 4 / 5 % 6",
        ast='''Binary(
    Binary(Literal(1), PLUS, Binary(Literal(2), STAR, Literal(3))),
    MINUS,
    Binary(Binary(Literal(4), SLASH, Literal(5)), PERCENT, Literal(6)),
)''',
        expected="(- (+ 1 (* 2 3)) (% (/ 4 5) 6))",
    ),
    dict(
        name="comparison_and_equality",
        purpose="All six comparison/equality operators",
        ast='''ListLiteral([
    Binary(var("x"), GREATER, Literal(1)),
    Binary(var("x"), GREATER_EQUAL, Literal(2)),
    Binary(var("x"), LESS, Literal(3)),
    Binary(var("x"), LESS_EQUAL, Literal(4)),
    Binary(var("x"), EQUAL_EQUAL, Literal(5)),
    Binary(var("x"), BANG_EQUAL, Literal(6)),
])''',
        expected="(list (> x 1) (>= x 2) (< x 3) (<= x 4) (== x 5) (!= x 6))",
    ),
    dict(
        name="logical_and_or",
        purpose="Logical node with both keywords, shaped like a or b and not c",
        ast='''Logical(var("a"), OR, Logical(var("b"), AND, Unary(NOT, var("c"))))''',
        expected="(or a (and b (not c)))",
    ),
    dict(
        name="grouping_overrides_precedence",
        purpose="Grouping keeps (1 + 2) * 3 distinct from 1 + 2 * 3",
        ast='''Binary(Grouping(Binary(Literal(1), PLUS, Literal(2))), STAR, Literal(3))''',
        expected="(* (group (+ 1 2)) 3)",
    ),
    dict(
        name="postfix_increment_decrement",
        purpose="Postfix ++ and -- on variables",
        ast='''ListLiteral([Postfix(var("i"), PLUS_PLUS), Postfix(var("j"), MINUS_MINUS)])''',
        expected="(list (post++ i) (post-- j))",
    ),
    dict(
        name="call_with_arguments",
        purpose="Call with a literal argument and an expression argument",
        ast='''Call(var("add"), RIGHT_PAREN, [Literal(1), Binary(var("x"), STAR, Literal(2))])''',
        expected="(call add 1 (* x 2))",
    ),
    dict(
        name="call_no_arguments",
        purpose="Call with an empty argument list prints no extra space",
        ast='''Call(var("ret"), RIGHT_PAREN, [])''',
        expected="(call ret)",
    ),
    dict(
        name="call_index_chain",
        purpose="Chained postfix forms: f(1)[0](2)",
        ast='''Call(
    Index(Call(var("f"), RIGHT_PAREN, [Literal(1)]), RIGHT_BRACKET, Literal(0)),
    RIGHT_PAREN,
    [Literal(2)],
)''',
        expected="(call (index (call f 1) 0) 2)",
    ),
    dict(
        name="read_expression",
        purpose="The read expression used as an operand",
        ast='''Binary(Literal("n: "), PLUS, Read(READ))''',
        expected='(+ "n: " (read))',
    ),
    dict(
        name="lists_and_index",
        purpose="Nested list, empty list, and indexing with an expression",
        ast='''ListLiteral([
    ListLiteral([Literal(1), Literal(2)]),
    ListLiteral([]),
    Index(var("nums"), RIGHT_BRACKET, Binary(var("i"), PLUS, Literal(1))),
])''',
        expected="(list (list 1 2) (list) (index nums (+ i 1)))",
    ),
    dict(
        name="deeply_nested_mixed",
        purpose="Every kind of node nested: variable > 10 and not (boo == true or nums[0] != null)",
        ast='''Logical(
    Binary(var("variable"), GREATER, Literal(10)),
    AND,
    Unary(NOT, Grouping(
        Logical(
            Binary(var("boo"), EQUAL_EQUAL, Literal(True)),
            OR,
            Binary(Index(var("nums"), RIGHT_BRACKET, Literal(0)), BANG_EQUAL, Literal(None)),
        )
    )),
)''',
        expected="(and (> variable 10) (not (group (or (== boo true) (!= (index nums 0) null)))))",
    ),
]
# --- end AI code ---