import sys

from scanner import Scanner

from ast_printer import AstPrinter

from parser import Parser

from tokens import TokenType
from interpreter import Interpreter, EezeeRuntimeError, conv_string
from tree_printer import TreePrinter
from stmt_printer import StmtPrinter

# Errors
EXIT_USAGE = 64
EXIT_DATAERR = 65 # Reading scanner/parse errors
EXIT_READERR = 66 # File errors

# --- start AI code ---
PRINT_RECURSION_LIMIT = 20000
# --- end AI code ---

# --- start AI code ---
MODES = {"--ast": "ast", "--eval": "eval", "--explain": "explain", "--stmts": "stmts"}
EXPRESSION_MODES = ("ast", "eval", "explain")
# --- end AI code ---

def run(source: str, show_tokens=False, mode="run", interpreter=None):    
    scanner = Scanner(source)
    tokens = scanner.scan_tokens()

    for error in scanner.errors:
        print(f"[line {error.line}] Error: {error.message}", file=sys.stderr) 

    if show_tokens:
        for token in tokens:
            print(token)
        
        return not scanner.errors

    if scanner.errors:
        return False
    
    parser = Parser(tokens)
    
    if mode in EXPRESSION_MODES: 
        result = parser.parse()
    else:
        result = parser.parse_program()
    
    if parser.errors:
            for error in parser.errors:
                print(error, file=sys.stderr)
    
            return False
    
    # --- start AI code ---
    if mode in EXPRESSION_MODES:
        return with_deep_recursion(lambda: present(result, tokens, mode), mode)
        
    return with_deep_recursion(lambda: execute(result, mode, interpreter), mode)
    # --- end AI code ---

def with_deep_recursion(func, mode):
    # --- start AI code ---
    old_limit = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old_limit, PRINT_RECURSION_LIMIT))
    # --- end AI code ---

    try:
        return func()
    
    except RecursionError: 
        # --- start AI code --- 
        verb = "print" if mode in ("ast", "stmts") else "evaluate"
        # --- end AI code ---
        print(f"Expression is nested too deeply to {verb}: recursion limit of {PRINT_RECURSION_LIMIT} exceeded.", file=sys.stderr)

        return False
    
    # --- start AI code ---
    finally:
        sys.setrecursionlimit(old_limit)
    # --- end AI code ---

def execute(stmts, mode, interpreter=None):
    if mode == "stmts":
        printer = StmtPrinter() 
        
        for stmt in stmts:
            print(printer.print(stmt))
        
        return True
    
    try:
        # --- start AI code ---
        (interpreter or Interpreter()).interpret_program(stmts)
        # --- end AI code ---
    except EezeeRuntimeError as e:
        print(e, file=sys.stderr) 
        
        return False
    
    return True

def present(expr, tokens, mode):
    if mode == "ast":
        print(AstPrinter().print(expr))
        
        return True 
    
    interpreter = Interpreter()
    
    if mode == "eval":
        try:
            print(conv_string(interpreter.interpret(expr))) 
        except EezeeRuntimeError as e:
            print(e, file=sys.stderr)
            
            return False
        
        return True 
    
    # --- start AI code ---
    layout = (TokenType.NEWLINE, TokenType.INDENT, TokenType.DEDENT, TokenType.EOF)
    print("Scanning results:")
    print(" ".join(token.type.name for token in tokens if token.type not in layout))
    print("\nLISP representation:")
    print(AstPrinter().print(expr))
    print("\nAST:")
    print(TreePrinter().render(expr))
    # --- end AI code ---
    
    try:
        value = interpreter.interpret(expr)
    except EezeeRuntimeError as e:
        print(e, file=sys.stderr)
        
        return False
    
    # --- start AI code --- 
    print("\nEvaluation order:")
    for number, step in enumerate(interpreter.steps, 1):
        print(f"{number}. {step}")
    print("\nIntermediate results:")
    print(TreePrinter(interpreter.results).render(expr))
    print(f"\nResult: {conv_string(value)}")
    return True
    # --- end AI code ---
            

def run_file(path, show_tokens=False, mode="run"):
    try:
        with open(path, encoding="utf-8", newline="") as source_file:
            source = source_file.read()
    # --- start AI code ---
    except (OSError, UnicodeDecodeError) as e:
        print(f"Could not read path '{path}': {e}", file=sys.stderr)
        sys.exit(EXIT_READERR)
    if not run(source, show_tokens, mode):
        sys.exit(EXIT_DATAERR)
    # --- end AI code ---


def run_prompt(show_tokens=False, mode="run"):    
    # --- start AI code ---
    banners = {"ast": "parser", "eval": "evaluator", "explain": "evaluator", "stmts": "statements", "run": "interpreter"}
    print("--- Eezee scanner ---" if show_tokens else f"--- Eezee {banners[mode]} ---")
    # --- end AI code ---
    print(":quit / Ctrl-D / Ctrl-C to exit, :paste for multi-line input.")
    
    interpreter = Interpreter()

    while True:
        try:
            source = input("> ")
        except (EOFError, KeyboardInterrupt):
            print("\nExiting...")
            break
        
        command = source.strip()
        
        if command == ":quit":
            break
        
        if command == ":paste":
            print("-- Multi-line input --")
            print("End with Ctrl-D or Empty Line. Ctrl-C cancels.")
            # --- start AI code ---
            lines = read_block()
            if lines:
                run("\n".join(lines) + "\n", show_tokens, mode, interpreter)
            # --- end AI code ---
            continue
        
        if not command:
            continue
        
        run(source, show_tokens, mode, interpreter)

# --- start AI code ---     
def read_block():
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        except KeyboardInterrupt:
            print("\nPaste cancelled.")
            return []
        if not line.strip():
            break
        lines.append(line)
    return lines
# --- end AI code ---

def main(argv):
    show_tokens = "--tokens" in argv
    mode = "run" 

    # --- start AI code ---
    for flag, name in MODES.items():
        if flag in argv:
            mode = name
    argv = [arg for arg in argv if arg != "--tokens" and arg not in MODES]
    # --- end AI code ---

    if len(argv) > 1:
        # --- start Ai code ---
        print("Usage: python src/eezee.py [--tokens | --ast | --eval | --explain | --stmts] [script]", file=sys.stderr)
        print("Or: python src/eezee.py [--tokens | --ast | --eval | --explain | --stmts]", file=sys.stderr)
        # --- end AI code ---
        
        sys.exit(EXIT_USAGE)
        
    if len(argv) == 1:
        run_file(argv[0], show_tokens, mode)  
    else:
        run_prompt(show_tokens, mode)


if __name__ == "__main__":
    main(sys.argv[1:])