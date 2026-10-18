import sys

from scanner import Scanner

from ast_printer import AstPrinter

from parser import Parser

# Errors
EXIT_USAGE = 64
EXIT_DATAERR = 65 # Reading scanner/parse errors
EXIT_READERR = 66 # File errors

# --- start AI code ---
PRINT_RECURSION_LIMIT = 20000
# --- end AI code ---

def run(source: str, show_tokens=False):    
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
    expression = parser.parse()

    if parser.errors:
        for error in parser.errors:
            print(error, file=sys.stderr)

        return False

    # --- start AI code ---
    old_limit = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old_limit, PRINT_RECURSION_LIMIT))
    # --- end AI code ---

    try:
        text = AstPrinter().print(expression)
    
    except RecursionError:
        print(f"Expression is nested too deeply to print: recursion limit of {PRINT_RECURSION_LIMIT} exceeded.", file=sys.stderr)

        return False
    
    # --- start AI code ---
    finally:
        sys.setrecursionlimit(old_limit)
    # --- end AI code ---

    print(text)

    return True    

def run_file(path, show_tokens=False):
    try:
        with open(path, encoding="utf-8", newline="") as source_file:
            source = source_file.read()
    # --- start AI code ---
    except (OSError, UnicodeDecodeError) as e:
        print(f"Could not read path '{path}': {e}", file=sys.stderr)
        sys.exit(EXIT_READERR)
    if not run(source, show_tokens):
        sys.exit(EXIT_DATAERR)
    # --- end AI code ---


def run_prompt(show_tokens=False):    
    print("--- Eezee scanner ---" if show_tokens else "--- Eezee parser ---")
    print(":quit / Ctrl-D / Ctrl-C to exit, :paste for multi-line input.")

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
                run("\n".join(lines) + "\n", show_tokens)
            # --- end AI code ---
            continue
        
        if not command:
            continue
        
        run(source, show_tokens)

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

    # --- start AI code ---
    argv = [arg for arg in argv if arg != "--tokens"]
    # --- end AI code ---

    if len(argv) > 1:
        print("Usage: python src/eezee.py [--tokens] [script]", file=sys.stderr)
        print("Or: python src/eezee.py [--tokens]", file=sys.stderr)
        
        sys.exit(EXIT_USAGE)
        
    if len(argv) == 1:
        run_file(argv[0], show_tokens)  
    else:
        run_prompt(show_tokens)


if __name__ == "__main__":
    main(sys.argv[1:])