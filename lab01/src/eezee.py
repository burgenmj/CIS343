import sys

from scanner import Scanner

# Errors
EXIT_USAGE = 64
EXIT_DATAERR = 65 # Reading scanner/parse errors
EXIT_READERR = 66 # File errors

def run(source: str):    
    scanner = Scanner(source)
    tokens = scanner.scan_tokens()

    for error in scanner.errors:
        print(f"[line {error.line}] Error: {error.message}", file=sys.stderr) 

    for token in tokens:
        print(token)
        
    return not scanner.errors 

def run_file(path):
    try:
        with open(path, encoding="utf-8", newline="") as source_file:
            source = source_file.read()
    # --- start AI code ---
    except (OSError, UnicodeDecodeError) as e:
        print(f"Could not read path '{path}': {e}", file=sys.stderr)
        sys.exit(EXIT_READERR)
    if not run(source):
        sys.exit(EXIT_DATAERR)
    # --- end AI code ---


def run_prompt():    
    print("--- Eezee scanner ---")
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
                run("\n".join(lines) + "\n")
            # --- end AI code ---
            continue
        
        if not command:
            continue
        
        run(source)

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
    if len(argv) > 1:
        print ("Usage: python src/eezee.py [script]", file=sys.stderr)
        print("Or: python src/eezee.py", file=sys.stderr)
        
        sys.exit(EXIT_USAGE)
        
    if len(argv) == 1:
        run_file(argv[0])  
    else:
        run_prompt()


if __name__ == "__main__":
    main(sys.argv[1:])