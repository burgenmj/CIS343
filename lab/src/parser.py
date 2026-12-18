import sys

from tokens import TokenType as TT
from expr import Literal, Variable, Grouping, Unary, Binary, Logical, Postfix, Call, Read, List_literal, Index, Assign

from stmt import Expression, Print, Var, Block, If, While, Break, Function, Give

LAYOUT = (TT.NEWLINE, TT.INDENT, TT.DEDENT)

BINARY_OPS = (TT.AND, TT.OR, TT.EQUAL_EQUAL, TT.BANG_EQUAL, TT.GREATER, TT.GREATER_EQUAL, TT.LESS, TT.LESS_EQUAL, TT.PLUS, TT.STAR, TT.SLASH, TT.PERCENT) 

WANTS_OPERAND = BINARY_OPS + (TT.MINUS, TT.BANG, TT.NOT, TT.EQUAL)

NO_LEFT_OPERAND_AFTER = (TT.LEFT_PAREN, TT.LEFT_BRACKET, TT.COMMA)

# --- start AI code ---
RECURSION_LIMIT = 4000
# --- end AI code ---

class ParseError(Exception):
    # --- start AI code ---
    def __init__(self, token, message):
        super().__init__(message)
        self.token = token
        self.message = message
        self.line = token.line
        self.column = token.column
    # --- end AI code ---

    def where(self):
        t = self.token

        if t.type == TT.EOF:
            return "end of input" 

        if t.type == TT.NEWLINE:
            return "end of line"

        if t.type in (TT.INDENT, TT.DEDENT):
            return "indentation"

        return f"'{t.lexeme}'"

    # --- start AI code ---
    def __str__(self):
        loc = f"line {self.line}" if self.column is None else f"line {self.line}, col {self.column}"
        return f"[{loc}] Error at {self.where()}: {self.message}"
    # --- end AI code ---

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0
        self.errors = []
        self.statement_mode = False
        self.loop_depth = 0
        self.function_depth = 0

    def parse(self):
        # --- start AI code ---
        old_limit = sys.getrecursionlimit()
        sys.setrecursionlimit(max(old_limit, RECURSION_LIMIT))
        # --- end AI code ---

        try:
            self._skip_layout()
            expr = self._expression()
            self._skip_layout()

            if not self._check(TT.EOF): 
                raise self._trailing_error(self._peek())

            return expr
            
        except ParseError as error:
            self.errors.append(error)
            return None

        except RecursionError:
            self.errors.append(ParseError(self._peek(), f"Expression is nested too deeply: recursion limit of {RECURSION_LIMIT} exceeded."))

        # --- start AI code ---
        finally:
            sys.setrecursionlimit(old_limit)
        # --- end AI code --- 

    def parse_program(self):
        # --- start AI code ---
        old_limit = sys.getrecursionlimit()
        sys.setrecursionlimit(max(old_limit, RECURSION_LIMIT))
        # --- end AI code ---
        
        self.statement_mode = True
        
        statements = []
        
        try: 
            while True:
                self._skip_new_lines()
                
                if self._check(TT.EOF):
                    break
                
                statement = self._declaration() 
                
                if statement is not None: 
                    statements.append(statement)
        except RecursionError:
            self.errors.append(ParseError(self._peek(), f"Expression is nested too deeply: recursion limit of {RECURSION_LIMIT} exceeded."))

        finally:
            sys.setrecursionlimit(old_limit)
        
        return statements 
    
    def _declaration(self):
        try:
            return self._statement()
        except ParseError as e:
            self.errors.append(e)
            
            self._synchronize()
            
            return None
        
    def _statement(self):
        if self._match(TT.LET):
            return self._var_declaration() 
        
        if self._match(TT.FN):
            return self._function_declaration()
        
        if self._match(TT.GIVE):
            return self._give_statement()
        
        if self._match(TT.IF):
            return self._if_statement("if")
        
        if self._match(TT.WHILE):
            return self._while_statement() 
        
        if self._match(TT.FOR):
            return self._for_statement()
        
        if self._match(TT.BREAK):
            return self._break_statement()
        
        if self._match(TT.CONTINUE):
            raise ParseError(self._previous(), "'continue' is not supported yet.")
        
        if self._match(TT.ELIF, TT.ELSE):
            keyword = self._previous()
            
            raise ParseError(keyword, f"'{keyword.lexeme}' without a matching 'if' at this indentation.")
        
        if self._match(TT.INDENT):
            # --- start AI code ---
            return Block(self._block())
            # --- end AI code ---
        
        if self._match(TT.DEDENT):
            raise ParseError(self._peek(), "Unexpected end of block: no open block to close.")
        
        if self._match(TT.OUT): 
            return self._print_statement()
        
        return self._expression_statement()
    
    
    def _var_clause(self):
        name = self._consume(TT.IDENTIFIER, "Expect variable name after 'let'.")
        
        initializer = None 
        
        if self._match(TT.EQUAL): 
            initializer = self._expression()
                    
        # --- start AI code ---
        return Var(name, initializer)
        # --- end AI code ---
    
    def _var_declaration(self):
        declaration = self._var_clause()
        
        self._end_statement("Expected end of line after variable declaration.")
        
        return declaration 

    def _condition(self, word):
        if self._check(TT.NEWLINE) or self._check(TT.EOF):
            raise ParseError(self._peek(), f"Missing condition after '{word}'.")
        
        return self._expression()
    
    def _indented_block(self, word, where):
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
    
    def _loop_body(self, word, where):
        self.loop_depth += 1 
        
        try: 
            return self._indented_block(word, where)
        finally:
            self.loop_depth -= 1
            
    def _if_statement(self, word):
        condition = self._condition(word)
        then_branch = self._indented_block(word, f"the '{word}' condition")
        else_branch = None
        
        if self._match(TT.ELIF): 
            else_branch = self._if_statement("eif")
        elif self._match(TT.ELSE):
            else_branch = self._indented_block("else", "'else'")
            
        return If(condition, then_branch, else_branch)
    
    def _while_statement(self):
        condition = self._condition("while")
        body = self._loop_body("while", "the 'while' condition")
        
        return While(condition, body)
    
    def _for_separator(self, part):
        if self._match(TT.COMMA):
            return
        
        token = self._peek()
        
        if token.type == TT.RIGHT_PAREN:
            raise ParseError(token, f"Unexpected ')' after the for-loop {part}: no matching '('.")
            
        raise ParseError(token, f"Expected ',' after the for-loop {part}.")
    
    def _for_statement(self):
        # --- start AI code ---
        if self._check(TT.NEWLINE) or self._check(TT.EOF):
            raise ParseError(self._peek(), "Missing for-loop header: expected 'for initializer, condition, increment'.")
        
        if self._check(TT.IDENTIFIER) and self.tokens[self.current + 1].type == TT.IN:
            raise ParseError(self._peek(), "'for ... in' loops are not supported yet; use 'for initializer, condition, increment'.")
        # --- end AI code ---
        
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
        
        if increment is not None:
            body = Block([body, Expression(increment)])
            
        if condition is None: 
            condition = Literal(True)
            
        body = While(condition, body)
            
        if initializer is not None:
            body = Block([initializer, body])
            
        return body
    
    # --- start AI code ---
    def _function_declaration(self):
        name = self._consume(TT.IDENTIFIER, "Expect function name after 'fn'.")
        self._consume(TT.LEFT_PAREN, "Expect '(' after function name.")
        
        params = []
        
        if not self._check(TT.RIGHT_PAREN):
            params.append(self._consume(TT.IDENTIFIER, "Expect parameter name."))
            
            while self._match(TT.COMMA):
                params.append(self._consume(TT.IDENTIFIER, "Expect parameter name."))
                
        self._consume(TT.RIGHT_PAREN, "Expect ')' after parameters.")
        
        # a 'break' inside a function must not reach a loop outside it
        outer_loop_depth = self.loop_depth
        self.loop_depth = 0
        self.function_depth += 1
        
        try:
            body = self._indented_block("fn", "the function header")
        finally:
            self.function_depth -= 1
            self.loop_depth = outer_loop_depth
            
        return Function(name, params, body)
    
    def _give_statement(self):
        keyword = self._previous()
        
        if self.function_depth == 0:
            raise ParseError(keyword, "'give' outside of a function.")
        
        value = None
        
        if not self._check(TT.NEWLINE) and not self._check(TT.EOF):
            value = self._expression()
            
        self._end_statement("Expected end of line after 'give'.")
        
        return Give(keyword, value)
    # --- end AI code ---

    def _break_statement(self):
        keyword = self._previous()
        
        if self.loop_depth == 0:
            raise ParseError(keyword, "'break' outside of a loop.")
        
        self._end_statement("Expected end of line after 'break'.") 
        
        return Break(keyword)
    
    def _block(self):
        statements = []
        
        while not self._check(TT.DEDENT) and not self._check(TT.EOF):
            statement = self._declaration()
            
            if statement is not None:
                statements.append(statement) 
                
        self._consume(TT.DEDENT, "Expected end of block: indented block never closed.")
        
        return statements
    
    def _print_statement(self):
        value = self._expression()
        self._end_statement("Expected end of line after value.") 

        return Print(value)
    
    def _expression_statement(self):
        expr = self._expression()
        self._end_statement("Expected end of line after expression.")
        
        return Expression(expr) 
    
    def _end_statement(self, message):
        if self._match(TT.NEWLINE) or self._check(TT.EOF):
            return
        
        raise ParseError(self._peek(), message)
    
    def _synchronize(self):
        while not self._check(TT.EOF): 
            if self._match(TT.NEWLINE):
                return

            self.current += 1
    
    # grammer rules
    def _left_assoc(self, operand, types, node=Binary): 
        expr = operand()

        while self._match(*types):
            operator = self._previous()
            right = operand()
            expr = node(expr, operator, right)

        return expr

    def _expression(self):
        if self.statement_mode:
            return self._assignment()
        
        return self._logic_or()
    
    def _assignment(self): 
        expr = self._logic_or()
        
        if self._match(TT.EQUAL):
            equals = self._previous() 

            if not isinstance(expr, Variable):
                raise ParseError(equals, "Invalid assignment target: only a variable can be assigned to.")
            
            return Assign(expr.name, self._assignment())
        
        return expr

    def _logic_or(self):
        return self._left_assoc(self._logic_and, (TT.OR,), Logical)

    def _logic_and(self):
        return self._left_assoc(self._equality, (TT.AND,), Logical)

    def _equality(self):
        return self._left_assoc(self._comparison, (TT.EQUAL_EQUAL, TT.BANG_EQUAL))

    def _comparison(self):
        return self._left_assoc(self._term, (TT.GREATER, TT.GREATER_EQUAL, TT.LESS, TT.LESS_EQUAL))

    def _term(self):
        return self._left_assoc(self._factor, (TT.PLUS, TT.MINUS))

    def _factor(self):
        return self._left_assoc(self._unary, (TT.STAR, TT.SLASH, TT.PERCENT))

    def _unary(self):
        if self._match(TT.BANG, TT.NOT, TT.MINUS): 
            operator = self._previous()

            return Unary(operator, self._unary())

        return self._postfix()

    def _postfix(self):
        expr = self._call()

        if self._match(TT.PLUS_PLUS, TT.MINUS_MINUS): 
            operator = self._previous()
            # --- start AI code ---
            if not isinstance(expr, (Variable, Index)):
                raise ParseError(operator, f"Invalid target for '{operator.lexeme}': expected a variable or list element.")
            # --- end AI code ---

            return Postfix(expr, operator)

        return expr

    def _call(self): 
        expr = self._primary()

        while True:
            if self._match(TT.LEFT_PAREN): 
                arguments = self._arguments(TT.RIGHT_PAREN)
                paren = self._consume(TT.RIGHT_PAREN, "Expected ')' after arguments.")
                expr = Call(expr, paren, arguments)
            elif self._match(TT.LEFT_BRACKET): 
                index = self._expression()
                bracket = self._consume(TT.RIGHT_BRACKET, "Expected ']' after index.")
                expr = Index(expr, bracket, index)
            else:
                return expr

    # --- start AI code ---
    def _primary(self):
        if self._match(TT.FALSE):
            return Literal(False)
        if self._match(TT.TRUE):
            return Literal(True)
        if self._match(TT.NULL):
            return Literal(None)
        if self._match(TT.NUMBER, TT.STRING):
            return Literal(self._previous().literal)
        if self._match(TT.READ):
            return Read(self._previous())
        if self._match(TT.IDENTIFIER):
            return Variable(self._previous())
        if self._match(TT.LEFT_PAREN):
            expr = self._expression()
            self._consume(TT.RIGHT_PAREN, "Expected ')' after expression.")
            return Grouping(expr)
        if self._match(TT.LEFT_BRACKET):
            elements = self._arguments(TT.RIGHT_BRACKET)
            self._consume(TT.RIGHT_BRACKET, "Expected ']' after list elements.")
            return List_literal(elements)
        raise self._operand_error(self._peek())
    # --- end AI code ---

    def _arguments(self, closing):
        arguments = []

        if not self._check(closing):
            arguments.append(self._expression())

            while self._match(TT.COMMA):
                arguments.append(self._expression())

        return arguments

    # helpers
    def _skip_layout(self):
        while self._peek().type in LAYOUT: 
            self.current += 1
            
    def _skip_new_lines(self):
        while self._check(TT.NEWLINE):
            self.current += 1

    def _peek(self):
        return self.tokens[self.current]

    def _match(self, *types):
        if self._peek().type in types:
            self.current += 1
            return self._previous() 

        return False

    def _previous(self):
        return self.tokens[self.current - 1] 

    def _check(self, type):
        return self._peek().type == type

    def _consume(self, type, message):
        if self._check(type):
            self.current += 1

            return self._previous()

        raise ParseError(self._peek(), message)

    # errors
    def _trailing_error(self, token):
        if token.type == TT.RIGHT_PAREN:
            return ParseError(token, "Unexpected ')' after expression: no matching '('.")

        if token.type == TT.RIGHT_BRACKET: 
            return ParseError(token, "Unexpected ']' after expression: no matching '['.")

        return ParseError(token, "Unexpected token after expression. (only one expression is allowed per input).")

    def _operand_error(self, token):
        # --- start AI code ---
        previous = self._previous() if self.current > 0 else None
        # --- end AI code ---

        if previous is not None and previous.type in WANTS_OPERAND:
            return ParseError(token, f"Missing right operand for '{previous.lexeme}'.")

        if token.type in BINARY_OPS and (previous is None or previous.type in LAYOUT or previous.type in NO_LEFT_OPERAND_AFTER):
            return ParseError(token, f"Missing left operand for '{token.lexeme}'.")

        return ParseError(token, "Expect expression.")