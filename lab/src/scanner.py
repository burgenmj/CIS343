from tokens import Token, TokenType as TT, SINGLE_CHARS, TWO_CHARS, ESCAPE_SEQUENCES, KEYWORDS

# --- start AI code ---
from collections import namedtuple
LexError = namedtuple("LexError", ["line", "message"])
# --- end AI code ---

TAB_WIDTH = 4

# 
def _is_digit(c: str) -> bool:
    return "0" <= c <= "9"

def _is_alpha(c:str) -> bool:
    return "a" <= c <= "z" or "A" <= c <= "Z" or c == "_"

def _is_alnum(c: str) -> bool:
    return _is_digit(c) or _is_alpha(c)

class Scanner:
    def __init__(self, source):
        """Initialize the scanner state for a new source string."""
        self.source = source            # The full source text being scanned.
        self.tokens = []                # List of tokens produced by the scanner.
        self.errors = []                # List of lexical errors found while scanning.
        self.start = 0                  # Start index of the current token in the source string.
        self.current = 0                # Current index being scanned in the source string.
        self.line = 1                   # Current line number for error reporting.
        self.indents = [0]              # Tracks indentation levels for indentation-sensitive parsing.
        self.at_line_start = True       # True when the scanner is at the start of a new line.
        self.line_has_tokens = False    # Whether the current line has already produced a token. 
        self.line_start = 0
    
    def scan_tokens(self):
        while not self._is_end():
            if self.at_line_start:
                self._line_start()
            else:
                self.start = self.current
                self.scan_token()
                
        if self.line_has_tokens:
            self._emit(TT.NEWLINE)
            
        while len(self.indents) > 1:
            self.indents.pop()
            self._emit(TT.DEDENT)
            
        self._emit(TT.EOF)
        
        return self.tokens
            
    def _line_start(self):
        width = 0

        # measure indentation
        while True:
            c = self._peek()

            if c == " ":
                width += 1
                
            elif c == "\t":
                width += TAB_WIDTH
                
            # --- start AI code ---
            elif c == "\r":
                pass
            # --- end AI code ---
            
            else:
                break

            self.current += 1

        if self._is_end():
            return
        
        if self._peek() == "\n":
            self.current += 1
            self.line += 1
            
            self.line_start = self.current
            
            return
        
        if self._peek() == "/" and self._peek(1) == "/":
            # --- start AI code ---
            while not self._is_end() and self._peek() != "\n":
                self.current += 1
            if not self._is_end():
                self.current += 1
                self.line += 1
            # --- end AI code ---
                
                self.line_start = self.current
            return
            
        self.at_line_start = False
        
        self._apply_indent(width)
        
    def _apply_indent(self, width):
        if width > self.indents[-1]:
            self.indents.append(width)
            self._emit(TT.INDENT)
            
        # --- start AI code ---
        elif width < self.indents[-1]:
            while self.indents[-1] > width:
                self.indents.pop()
                self._emit(TT.DEDENT)
            if self.indents[-1] != width:
                self._error(self.line, "Inconsistent indentation: this line does not "
                                       "match any outer block.")
                self.indents.append(width)
                self._emit(TT.INDENT)
        # --- end AI code ---
        
    def _is_end(self):
        return self.current >= len(self.source)
    
    
    def scan_token(self):
        c = self._advance()
        two = c + self._peek()
        
        if two in TWO_CHARS:
            self._advance()
            self._add(TWO_CHARS[two])
            
        elif c in SINGLE_CHARS:
            self._add(SINGLE_CHARS[c])
        
        elif c == "=":
            self._add(TT.EQUAL)

        elif c == "/":
            if self._match("/"):
                while self._peek() != "\n" and not self._is_end():
                    self._advance()
            else:
                self._add(TT.SLASH)

        elif c in " \r\t":
            pass

        elif c == "\n":
            if self.line_has_tokens:
                self.tokens.append(Token(TT.NEWLINE, "\n", None, self.line, self.start - self.line_start + 1))
            self.line += 1
            
            self.line_start = self.current
            
            self.at_line_start = True
            self.line_has_tokens = False

        elif c == '"':
            self._string()
            
        elif _is_digit(c):
            self._number()
            
        elif _is_alpha(c):
            self._identifier()
            
        else:
            self._error(self.line, f"Unexpected character '{c}'.")
            
    def _string(self):
        chars = []
        badEscape = False
        
        while not self._is_end() and self._peek() != '"' and self._peek() != "\n":
            c = self._advance()
            
            if c == "\\":
                if self._is_end() or self._peek() == "\n":
                    break
                
                next_c = self._advance()
                
                if next_c in ESCAPE_SEQUENCES:
                    chars.append(ESCAPE_SEQUENCES[next_c])
                # --- start AI code ---
                else:
                    self._error(self.line, f"Invalid escape sequence '\\{next_c}'.")
                    badEscape = True
                # --- end AI code ---
            else:
                chars.append(c)
        
        # --- start AI code ---
        if self._is_end() or self._peek() == '\n':
            self._error(self.line, "Unterminated string.")
            return
        self._advance()
        if not badEscape:
            self._add(TT.STRING, "".join(chars))
        # --- end AI code ---
    
    def _number(self):
        isFloat = False
        
        while _is_digit(self._peek()):
            self._advance()
            
        if self._peek() == '.' and _is_digit(self._peek(1)):
            isFloat = True
            self._advance()
            
            while _is_digit(self._peek()):
                self._advance()
        
        if self._peek() == "e" or self._peek() == "E":
            hasSign = self._peek(1) == "+" or self._peek(1) == "-"
            
            if _is_digit(self._peek(2 if hasSign else 1)):
                isFloat = True
                self._advance()
                
                if hasSign:
                    self._advance()
                    
                while _is_digit(self._peek()): 
                    self._advance()
            
        if _is_alpha(self._peek()):
            # --- start AI code ---
            while _is_alnum(self._peek()):
                self._advance()
            text = self.source[self.start:self.current]
            self._error(self.line, f"Invalid number literal '{text}'.")
            return
        text = self.source[self.start:self.current]
        self._add(TT.NUMBER, float(text) if isFloat else int(text))
        # --- end AI code ---

    # --- start AI code ---
    def _identifier(self):
        while _is_alnum(self._peek()):
            self._advance()
        text = self.source[self.start:self.current]
        ttype = KEYWORDS.get(text, TT.IDENTIFIER)
        literal = {TT.TRUE: True, TT.FALSE: False}.get(ttype)
        self._add(ttype, literal)
    # --- end AI code ---

    # helpers
    
    def _advance(self):
        """Consume the current character and return it."""
        c = self.source[self.current]
        self.current += 1
        return c
    
    def _peek(self, offset=0):
        """Return the current character without consuming it, or a lookahead character."""
        i = self.current + offset
        if i >= len(self.source):
            return "\0" 
        return self.source[i]
    
    def _add(self, type, literal=None):
        """Create a new token and add it to the list of tokens."""
        text = self.source[self.start:self.current]  
        self.tokens.append(Token(type, text, literal, self.line, self.start - self.line_start + 1))
        self.line_has_tokens = True
        
    def _error(self, line, message):
        # --- start AI code ---
        self.errors.append(LexError(line, message))
        # --- end AI code ---
    
    # --- start AI code ---
    def _match(self, expected):
        if self._is_end() or self.source[self.current] != expected:
            return False
        self.current += 1
        return True
    
    def _emit(self, type):
        self.tokens.append(Token(type, "", None, self.line, self.current - self.line_start + 1))
    # --- end AI code ---