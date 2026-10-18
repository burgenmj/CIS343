from enum import Enum, auto

class TokenType(Enum):
    # Single character
    # --- start AI code ---
    LEFT_PAREN = auto()
    RIGHT_PAREN = auto()
    LEFT_BRACKET = auto()
    RIGHT_BRACKET = auto()
    COMMA = auto()
    DOT = auto()
    MINUS = auto()
    PLUS = auto()
    SLASH = auto()
    STAR = auto()
    PERCENT = auto()
    BANG = auto()
    # --- end AI code ---

    # Two character
    # --- start AI code ---
    BANG_EQUAL = auto()
    EQUAL = auto()
    EQUAL_EQUAL = auto()
    GREATER = auto()
    GREATER_EQUAL = auto()
    LESS = auto()
    LESS_EQUAL = auto()
    PLUS_PLUS = auto()
    MINUS_MINUS = auto()
    # --- end AI code ---

    # Literal
    # --- start AI code ---
    IDENTIFIER = auto()
    STRING = auto()
    NUMBER = auto()
    # --- end AI code ---

    # Keywords
    # --- start AI code ---
    LET = auto()
    FN = auto()
    OUT = auto()
    READ = auto()
    NULL = auto()
    TRUE = auto()
    FALSE = auto()
    IF = auto()
    ELIF = auto()
    ELSE = auto()
    WHILE = auto()
    FOR = auto()
    IN = auto()
    BREAK = auto()
    CONTINUE = auto()
    GIVE = auto()
    AND = auto()
    OR = auto()
    NOT = auto()
    # --- end AI code ---

    # Layout
    # --- start AI code ---
    NEWLINE = auto()
    INDENT = auto()
    DEDENT = auto()
    EOF = auto()
    # --- end AI code ---

# Lookup tables
SINGLE_CHARS = {
    "!": TokenType.BANG,
    "+": TokenType.PLUS,
    "-": TokenType.MINUS,
    "<": TokenType.LESS,
    ">": TokenType.GREATER,
    # --- start AI code ---
    "(": TokenType.LEFT_PAREN,
    ")": TokenType.RIGHT_PAREN,
    "[": TokenType.LEFT_BRACKET,
    "]": TokenType.RIGHT_BRACKET,
    ",": TokenType.COMMA,
    ".": TokenType.DOT,
    "*": TokenType.STAR,
    "%": TokenType.PERCENT,
    # --- end AI code ---
}

TWO_CHARS = {
    # --- start AI code ---
    "!=": TokenType.BANG_EQUAL,
    "==": TokenType.EQUAL_EQUAL,
    ">=": TokenType.GREATER_EQUAL,
    "<=": TokenType.LESS_EQUAL,
    "++": TokenType.PLUS_PLUS,
    "--": TokenType.MINUS_MINUS,
    # --- end AI code ---
}

ESCAPE_SEQUENCES = {
    # --- start AI code ---
    "n": "\n",
    "t": "\t",
    "r": "\r",
    '"': '"',
    "\\": "\\",
    # --- end AI code ---
    "0": "\0",
}

KEYWORDS = {
    # --- start AI code ---
    "let": TokenType.LET,
    "fn": TokenType.FN,
    "out": TokenType.OUT,
    "read": TokenType.READ,
    "null": TokenType.NULL,
    "true": TokenType.TRUE,
    "false": TokenType.FALSE,
    "if": TokenType.IF,
    "eif": TokenType.ELIF,
    "else": TokenType.ELSE,
    "while": TokenType.WHILE,
    "for": TokenType.FOR,
    "in": TokenType.IN,
    "break": TokenType.BREAK,
    "continue": TokenType.CONTINUE,
    "give": TokenType.GIVE,
    "and": TokenType.AND,
    "or": TokenType.OR,
    "not": TokenType.NOT,
    # --- end AI code ---
}

class Token:
    def __init__(self, type, lexeme, literal, line, column=None):
        self.type = type
        self.lexeme = lexeme
        self.literal = literal
        self.line = line
        self.column = column

    def __str__(self):
        return (f"{self.line:>4}  {self.type.name:<14} "
               f"{self.lexeme!r:<16} {self.literal!r}")