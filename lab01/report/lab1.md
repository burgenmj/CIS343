# Lab01 - Scanning

## Language Name
Eezee. Files use the `.ez` extension.

### Token Types

| Group | Tokens |
| --- | --- |
| Single character | `( ) [ ] , . ! + - / * %` |
| One or two characters | `!= = == > >= < <= ++ --` |
| Literals | `IDENTIFIER`, `STRING`, `NUMBER` |
| Keywords (19) | `let fn out read null true false if eif else while for in break continue give and or not` |
| Layout | `NEWLINE`, `INDENT`, `DEDENT` |
| Other | `EOF` |

## Lexical Grammar

```
Number      [0-9]+(\.[0-9]+)?([eE][+-]?[0-9]+)?(?![A-Za-z_])
String      "([^"\\\n]|\\[nrt0"\\])*"
Identifier  [A-Za-z_][A-Za-z0-9_]*
Line comment  //[^\n]*
```

### Keyword Meanings

| Keyword | Meaning |
| --- | --- |
| let | Declares a variable |
| fn | Declares a function |
| out | Prints |
| read | Reads input |
| null | Empty value |
| eif | "else if" |
| give | Returns a value (return) |
| in | Iterating though lists |
| a++ | a = a + 1 |
| a-- | a = a - 1 |
| not | Logical negation |
| ! | Also logical negation |

## Design Choices Relative to Lox

| Area | Lox | Eezee | Why |
| --- | --- | --- | --- |
| Variable | `var` | `let` | Easier to write and is more common |
| Function | `fun` | `fn` | Shorter |
| Print | `print` | `out` | Easy to understand "out" as output, shorter |
| Null value | `nil` | `null` | More commonly used |
| Return | `return` | `give` | Reads naturally and is shorter |
| Else-if | (none) | `eif` | One token for chained conditions, no extra nesting |
| Logic | `and`, `or` | `and`, `or`, `not` | Words for readability, with `!` kept as a symbol |
| Input | (none) | `read` | Easy input keyword |
| Loop control | (none) | `break`, `continue`, `in` | Commonly used, needed for loops (`for x in y`) |
| Removed keywords | `class super this` | (none) | No classes planned, so those words can stay free as identifiers |
| Blocks | `{ }` | indentation | Similar to Python, faster to write; needs `NEWLINE`, `INDENT`, `DEDENT` tokens |
| Statement end | `;` | newline | Follows from indentation-based blocks |
| New punctuation | (none) | `[ ] % ++ --` | Lists, modulo, increment, and decrement |
| `!` | `!` and `!=` | `!` and `not` both exist for negation | Kept both for ease of reading |
| `->` | (none) | Considered, then dropped | Not needed at this time; `a->b` currently scans as `-` then `>` |
| Numbers | always a double | `int` when no fraction/exponent, else `float` | Keeps whole numbers exact |
| Scientific notation | (none) | `1e3`, `2.5E-2`, `6e+1` | Extra credit |
| String escapes | (none) | `\n \t \r \0 \" \\` | Extra credit |
| Strings | may span lines | single line only | Prevents a missing quote from swallowing following lines and their indentation |
| Comments | `//` | `//` only | No block comments at the moment |
| Identifier characters | ASCII | ASCII (non-ASCII is an error) | Predictable lexical rules |

### Whitespace and Comments

- Spaces, tabs, and `\r` inside a line are skipped.
- `// ...` is a line comment, which runs to the end of the line. There are no block comments at the moment.

> A line that is blank, or contains only a comment, produces no tokens and does not affect indentation.

### Indentation

For ease of writing and quick use, Eezee uses no braces or semicolons. The scanner emits layout tokens, similar to Pythons tokenizer. 

- Indentation width is measured at the start of each content line. A space counts as 1 column and a tab counts as 4 columns, so one tab and four spaces are the same distance and may be mixed freely (`TAB_WIDTH` in `scanner.py`). *This is to allow Eezee to be easily written using different text editors.*
- The scanner keeps a stack of open indentation widths, starting at `[0]`.
  - A line indented **more** than the top of the stack pushes its width and emits `INDENT`.
  - A line indented **less** pops widths and emits one `DEDENT` for each width popped.
- `NEWLINE` is emitted at the end of every line that produced at least one real token.
- At end of file the scanner emits a final `NEWLINE` if needed, then a `DEDENT` for every block still open, then `EOF`.
- If a dedent lands on a width that matches no open block, the scanner reports an error and recovers by treating that line as a new, deeper block, so `INDENT`/`DEDENT` tokens stay balanced.

### Lexical Error Detection

Each error is printed as `[line N] Error: message` on stderr. Scanning continues after every error. In file mode it exits with code 65 if any error was found, and in interactive mode it simply continues.

| Error | Message | Line |
|---|---|---|
| Unexpected character | `Unexpected character 'X'.` | The line of the character |
| Unterminated string | `Unterminated string.` | The line of the string (it ends at the newline) |
| Invalid escape | `Invalid escape sequence '\q'.` | The line of the escape; that string is discarded |
| Number glued to letters | `Invalid number literal '12abc'.` | The line of the number |
| Bad dedent | `Inconsistent indentation: this line does not match any outer block.` | The line that is indented incorrectly |

## Setup and Running

*Running from the repository root.*

```bash
# Source-file mode: prints errors to stderr, then one line per token
python src/eezee.py test/lab1/inputs/program.ez

# Interactive mode
python src/eezee.py

# Reproduce every test in this report (exit code 0 means all tests passed)
python test/lab1/run_tests.py

# Print the "Test results" section below as Markdown
python test/lab1/run_tests.py --markdown
```

### Interactive Mode

Type code into the prompt. Each line is scanned as it's own source. Errors never end the session.

**To input a multi-line prompt:** type `:paste` and finish with an empty line. `:quit` or ctrl-D exits, ctrl-C cancels.

### Output Format

One token per line: `line TYPE lexeme literal`.

### Exit Codes

`0` success. `64` wrong command-line usage, `65` lexical error(s) in a file, `66` file not readable.

### How the Tests Work

`test/lab1/run_tests.py` holds every test case. Each of the scanner cases is checked twice:

1. Calls the `Scanner` class directly (token types, lexemes, literals, line numbers, errors).
2. Runs `src/eezee.py` on the matching file inside `test/lab1/inputs/` and checks the exit code, stderr messages, and token types printed on stdout. 

The remaining tests go through interactive mode with stdin. The script rewrites the `.ez` input files each time so the inputs always match the test. 

## Test Results

**All the test cases were written into files by AI for timeliness sake. The `run_tests.py` script was re-written by AI to ensure proper and more efficient testing.**

<!-- start AI code -->
**49/49 tests passed.** Inputs are shown as Python string literals (`\n` = newline, `\t` = tab). Token notation: `TYPE 'lexeme' =literal`; `@Ln` marks a checked line number.

### 1. `punctuation` - PASS

- **Purpose:** Every single-character token
- **Input:** `'( ) [ ] , . + - / * %'`
- **Expected:** `LEFT_PAREN '(' ; RIGHT_PAREN ')' ; LEFT_BRACKET '[' ; RIGHT_BRACKET ']' ; COMMA ',' ; DOT '.' ; PLUS '+' ; MINUS '-' ; SLASH '/' ; STAR '*' ; PERCENT '%' ; NEWLINE ; EOF`
- **Actual:** `LEFT_PAREN '(' ; RIGHT_PAREN ')' ; LEFT_BRACKET '[' ; RIGHT_BRACKET ']' ; COMMA ',' ; DOT '.' ; PLUS '+' ; MINUS '-' ; SLASH '/' ; STAR '*' ; PERCENT '%' ; NEWLINE ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 2. `operators` - PASS

- **Purpose:** Every one- and two-character operator, including ++ and --
- **Input:** `'! != = == > >= < <= ++ --'`
- **Expected:** `BANG '!' ; BANG_EQUAL '!=' ; EQUAL '=' ; EQUAL_EQUAL '==' ; GREATER '>' ; GREATER_EQUAL '>=' ; LESS '<' ; LESS_EQUAL '<=' ; PLUS_PLUS '++' ; MINUS_MINUS '--' ; NEWLINE ; EOF`
- **Actual:** `BANG '!' ; BANG_EQUAL '!=' ; EQUAL '=' ; EQUAL_EQUAL '==' ; GREATER '>' ; GREATER_EQUAL '>=' ; LESS '<' ; LESS_EQUAL '<=' ; PLUS_PLUS '++' ; MINUS_MINUS '--' ; NEWLINE ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 3. `maximal_munch` - PASS

- **Purpose:** Longest match wins: a+++b is ++ then +; a---b is -- then -
- **Input:** `'a+++b a---b !=='`
- **Expected:** `IDENTIFIER 'a' ; PLUS_PLUS '++' ; PLUS '+' ; IDENTIFIER 'b' ; IDENTIFIER 'a' ; MINUS_MINUS '--' ; MINUS '-' ; IDENTIFIER 'b' ; BANG_EQUAL '!=' ; EQUAL '=' ; NEWLINE ; EOF`
- **Actual:** `IDENTIFIER 'a' ; PLUS_PLUS '++' ; PLUS '+' ; IDENTIFIER 'b' ; IDENTIFIER 'a' ; MINUS_MINUS '--' ; MINUS '-' ; IDENTIFIER 'b' ; BANG_EQUAL '!=' ; EQUAL '=' ; NEWLINE ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 4. `arrow_is_two_tokens` - PASS

- **Purpose:** -> is not an operator (dropped): it scans as - then >
- **Input:** `'a->b'`
- **Expected:** `IDENTIFIER 'a' ; MINUS '-' ; GREATER '>' ; IDENTIFIER 'b' ; NEWLINE ; EOF`
- **Actual:** `IDENTIFIER 'a' ; MINUS '-' ; GREATER '>' ; IDENTIFIER 'b' ; NEWLINE ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 5. `keywords` - PASS

- **Purpose:** All 19 keywords; true/false carry booleans, eif becomes ELIF
- **Input:** `'let fn out read null true false if eif else while for in break continue give and or not'`
- **Expected:** `LET 'let' ; FN 'fn' ; OUT 'out' ; READ 'read' ; NULL 'null' ; TRUE 'true' =True ; FALSE 'false' =False ; IF 'if' ; ELIF 'eif' ; ELSE 'else' ; WHILE 'while' ; FOR 'for' ; IN 'in' ; BREAK 'break' ; CONTINUE 'continue' ; GIVE 'give' ; AND 'and' ; OR 'or' ; NOT 'not' ; NEWLINE ; EOF`
- **Actual:** `LET 'let' ; FN 'fn' ; OUT 'out' ; READ 'read' ; NULL 'null' ; TRUE 'true' =True ; FALSE 'false' =False ; IF 'if' ; ELIF 'eif' ; ELSE 'else' ; WHILE 'while' ; FOR 'for' ; IN 'in' ; BREAK 'break' ; CONTINUE 'continue' ; GIVE 'give' ; AND 'and' ; OR 'or' ; NOT 'not' ; NEWLINE ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 6. `removed_lox_keywords` - PASS

- **Purpose:** Lox words Eezee does not reserve are plain identifiers
- **Input:** `'var fun print nil class this super return'`
- **Expected:** `IDENTIFIER 'var' ; IDENTIFIER 'fun' ; IDENTIFIER 'print' ; IDENTIFIER 'nil' ; IDENTIFIER 'class' ; IDENTIFIER 'this' ; IDENTIFIER 'super' ; IDENTIFIER 'return' ; NEWLINE ; EOF`
- **Actual:** `IDENTIFIER 'var' ; IDENTIFIER 'fun' ; IDENTIFIER 'print' ; IDENTIFIER 'nil' ; IDENTIFIER 'class' ; IDENTIFIER 'this' ; IDENTIFIER 'super' ; IDENTIFIER 'return' ; NEWLINE ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 7. `identifiers` - PASS

- **Purpose:** Identifier shapes; ret is a function name, keyword prefixes are identifiers
- **Input:** `'foo _bar baz_9 letx Let LET ret _ inx'`
- **Expected:** `IDENTIFIER 'foo' ; IDENTIFIER '_bar' ; IDENTIFIER 'baz_9' ; IDENTIFIER 'letx' ; IDENTIFIER 'Let' ; IDENTIFIER 'LET' ; IDENTIFIER 'ret' ; IDENTIFIER '_' ; IDENTIFIER 'inx' ; NEWLINE ; EOF`
- **Actual:** `IDENTIFIER 'foo' ; IDENTIFIER '_bar' ; IDENTIFIER 'baz_9' ; IDENTIFIER 'letx' ; IDENTIFIER 'Let' ; IDENTIFIER 'LET' ; IDENTIFIER 'ret' ; IDENTIFIER '_' ; IDENTIFIER 'inx' ; NEWLINE ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 8. `integers` - PASS

- **Purpose:** Integer literals become Python ints (leading zeros allowed)
- **Input:** `'0 42 007'`
- **Expected:** `NUMBER '0' =0 ; NUMBER '42' =42 ; NUMBER '007' =7 ; NEWLINE ; EOF`
- **Actual:** `NUMBER '0' =0 ; NUMBER '42' =42 ; NUMBER '007' =7 ; NEWLINE ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 9. `floats` - PASS

- **Purpose:** Decimal literals become Python floats
- **Input:** `'3.14 0.5'`
- **Expected:** `NUMBER '3.14' =3.14 ; NUMBER '0.5' =0.5 ; NEWLINE ; EOF`
- **Actual:** `NUMBER '3.14' =3.14 ; NUMBER '0.5' =0.5 ; NEWLINE ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 10. `scientific` - PASS

- **Purpose:** Scientific notation with optional sign and either e/E
- **Input:** `'1e3 2.5E-2 6e+1'`
- **Expected:** `NUMBER '1e3' =1000.0 ; NUMBER '2.5E-2' =0.025 ; NUMBER '6e+1' =60.0 ; NEWLINE ; EOF`
- **Actual:** `NUMBER '1e3' =1000.0 ; NUMBER '2.5E-2' =0.025 ; NUMBER '6e+1' =60.0 ; NEWLINE ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 11. `number_edges` - PASS

- **Purpose:** '5.' and '.5' are not numbers with a bare dot; '1.2.3' splits
- **Input:** `'5. .5 1.2.3'`
- **Expected:** `NUMBER '5' =5 ; DOT '.' ; DOT '.' ; NUMBER '5' =5 ; NUMBER '1.2' =1.2 ; DOT '.' ; NUMBER '3' =3 ; NEWLINE ; EOF`
- **Actual:** `NUMBER '5' =5 ; DOT '.' ; DOT '.' ; NUMBER '5' =5 ; NUMBER '1.2' =1.2 ; DOT '.' ; NUMBER '3' =3 ; NEWLINE ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 12. `strings` - PASS

- **Purpose:** Plain and empty strings; literal drops the quotes
- **Input:** `'"hello" ""'`
- **Expected:** `STRING '"hello"' ='hello' ; STRING '""' ='' ; NEWLINE ; EOF`
- **Actual:** `STRING '"hello"' ='hello' ; STRING '""' ='' ; NEWLINE ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 13. `string_escapes` - PASS

- **Purpose:** All escapes: \n \t \" \\
- **Input:** `'"a\\nb\\t\\"q\\"\\\\"'`
- **Expected:** `STRING '"a\\nb\\t\\"q\\"\\\\"' ='a\nb\t"q"\\' ; NEWLINE ; EOF`
- **Actual:** `STRING '"a\\nb\\t\\"q\\"\\\\"' ='a\nb\t"q"\\' ; NEWLINE ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 14. `line_comment_only` - PASS

- **Purpose:** A comment-only line produces no tokens; later lines keep correct numbers
- **Input:** `'// only a comment\nlet x\n'`
- **Expected:** `LET 'let' @L2 ; IDENTIFIER 'x' @L2 ; NEWLINE '\n' @L2 ; EOF @L3`
- **Actual:** `LET 'let' @L2 ; IDENTIFIER 'x' @L2 ; NEWLINE '\n' @L2 ; EOF @L3  ||  CLI exit=0`
- **Matches expectation:** yes

### 15. `comment_after_code` - PASS

- **Purpose:** A trailing // comment is skipped but the line still ends in NEWLINE
- **Input:** `'let x // trailing'`
- **Expected:** `LET 'let' ; IDENTIFIER 'x' ; NEWLINE ; EOF`
- **Actual:** `LET 'let' ; IDENTIFIER 'x' ; NEWLINE ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 16. `slash_vs_comment` - PASS

- **Purpose:** A lone / is division, not a comment
- **Input:** `'a / b'`
- **Expected:** `IDENTIFIER 'a' ; SLASH '/' ; IDENTIFIER 'b' ; NEWLINE ; EOF`
- **Actual:** `IDENTIFIER 'a' ; SLASH '/' ; IDENTIFIER 'b' ; NEWLINE ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 17. `whitespace_inside_line` - PASS

- **Purpose:** Spaces, tabs and \r inside a line are ignored
- **Input:** `'a\t\r b'`
- **Expected:** `IDENTIFIER 'a' ; IDENTIFIER 'b' ; NEWLINE ; EOF`
- **Actual:** `IDENTIFIER 'a' ; IDENTIFIER 'b' ; NEWLINE ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 18. `empty_source` - PASS

- **Purpose:** Empty input yields only EOF
- **Input:** `''`
- **Expected:** `EOF @L1`
- **Actual:** `EOF @L1  ||  CLI exit=0`
- **Matches expectation:** yes

### 19. `blank_source` - PASS

- **Purpose:** Whitespace-only input yields only EOF on the last line
- **Input:** `'  \n\n   '`
- **Expected:** `EOF @L3`
- **Actual:** `EOF @L3  ||  CLI exit=0`
- **Matches expectation:** yes

### 20. `indent_basic` - PASS

- **Purpose:** One block: NEWLINE, INDENT, then DEDENT when the block ends (with lines)
- **Input:** `'fn f\n    give 1\nout 2\n'`
- **Expected:** `FN 'fn' @L1 ; IDENTIFIER 'f' @L1 ; NEWLINE '\n' @L1 ; INDENT @L2 ; GIVE 'give' @L2 ; NUMBER '1' =1 @L2 ; NEWLINE '\n' @L2 ; DEDENT @L3 ; OUT 'out' @L3 ; NUMBER '2' =2 @L3 ; NEWLINE '\n' @L3 ; EOF @L4`
- **Actual:** `FN 'fn' @L1 ; IDENTIFIER 'f' @L1 ; NEWLINE '\n' @L1 ; INDENT @L2 ; GIVE 'give' @L2 ; NUMBER '1' =1 @L2 ; NEWLINE '\n' @L2 ; DEDENT @L3 ; OUT 'out' @L3 ; NUMBER '2' =2 @L3 ; NEWLINE '\n' @L3 ; EOF @L4  ||  CLI exit=0`
- **Matches expectation:** yes

### 21. `indent_nested_multi_dedent` - PASS

- **Purpose:** Two nested blocks closed by one line give two DEDENTs
- **Input:** `'if a\n  if b\n    x\ny\n'`
- **Expected:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IF 'if' ; IDENTIFIER 'b' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; DEDENT ; DEDENT ; IDENTIFIER 'y' ; NEWLINE '\n' ; EOF`
- **Actual:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IF 'if' ; IDENTIFIER 'b' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; DEDENT ; DEDENT ; IDENTIFIER 'y' ; NEWLINE '\n' ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 22. `tab_equals_spaces` - PASS

- **Purpose:** A tab is the same distance as 4 spaces: no INDENT/DEDENT between them
- **Input:** `'if a\n\tx\n    y\n'`
- **Expected:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; IDENTIFIER 'y' ; NEWLINE '\n' ; DEDENT ; EOF`
- **Actual:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; IDENTIFIER 'y' ; NEWLINE '\n' ; DEDENT ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 23. `two_tabs_equal_eight_spaces` - PASS

- **Purpose:** Two tabs equal eight spaces
- **Input:** `'if a\n\t\tx\n        y\n'`
- **Expected:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; IDENTIFIER 'y' ; NEWLINE '\n' ; DEDENT ; EOF`
- **Actual:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; IDENTIFIER 'y' ; NEWLINE '\n' ; DEDENT ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 24. `mixed_tabs_and_spaces` - PASS

- **Purpose:** Tabs and spaces mixed on one line add up (2 spaces + tab + 2 spaces = 2 tabs)
- **Input:** `'if a\n  \t  x\n\t\tz\n'`
- **Expected:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; IDENTIFIER 'z' ; NEWLINE '\n' ; DEDENT ; EOF`
- **Actual:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; IDENTIFIER 'z' ; NEWLINE '\n' ; DEDENT ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 25. `blank_and_comment_lines_ignored` - PASS

- **Purpose:** Blank lines and comment-only lines do not change indentation
- **Input:** `'if a\n\n    // note\n    x\n\n'`
- **Expected:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; DEDENT ; EOF`
- **Actual:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; DEDENT ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 26. `comment_at_column_zero_inside_block` - PASS

- **Purpose:** A column-0 comment inside a block does not end the block
- **Input:** `'if a\n    x\n// back at zero\n    y\n'`
- **Expected:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; IDENTIFIER 'y' ; NEWLINE '\n' ; DEDENT ; EOF`
- **Actual:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; IDENTIFIER 'y' ; NEWLINE '\n' ; DEDENT ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 27. `dedent_at_eof_no_newline` - PASS

- **Purpose:** File ends inside a block with no final newline: NEWLINE then DEDENT
- **Input:** `'if a\n    x'`
- **Expected:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE ; DEDENT ; EOF`
- **Actual:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE ; DEDENT ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 28. `comment_after_code_in_block` - PASS

- **Purpose:** A trailing comment inside a block does not disturb layout tokens
- **Input:** `'if a\n    x // c\n'`
- **Expected:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; DEDENT ; EOF`
- **Actual:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; DEDENT ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 29. `crlf_line_endings` - PASS

- **Purpose:** Windows \r\n line endings scan the same as \n
- **Input:** `'if a\r\n    x\r\n'`
- **Expected:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; DEDENT ; EOF`
- **Actual:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; DEDENT ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 30. `program` - PASS

- **Purpose:** The full sample program: 8 blocks open and close, 23 logical lines, no errors
- **Input:** `(program.ez, 35 lines)`
- **Expected:** `counts {'INDENT': 8, 'DEDENT': 8, 'NEWLINE': 23, 'FN': 2, 'ELIF': 1, 'ELSE': 1, 'PLUS_PLUS': 1, 'GIVE': 1, 'BREAK': 1, 'CONTINUE': 1, 'READ': 1, 'NULL': 1, 'AND': 1, 'FOR': 1, 'IN': 1, 'EOF': 1}, no errors`
- **Actual:** `counts {'INDENT': 8, 'DEDENT': 8, 'NEWLINE': 23, 'FN': 2, 'ELIF': 1, 'ELSE': 1, 'PLUS_PLUS': 1, 'GIVE': 1, 'BREAK': 1, 'CONTINUE': 1, 'READ': 1, 'NULL': 1, 'AND': 1, 'FOR': 1, 'IN': 1, 'EOF': 1}, errors=[], CLI exit=0`
- **Matches expectation:** yes

### 31. `bang_and_not` - PASS

- **Purpose:** ! and not both exist: ! is its own token, not is a keyword
- **Input:** `'!a not b !!c a!=b'`
- **Expected:** `BANG '!' ; IDENTIFIER 'a' ; NOT 'not' ; IDENTIFIER 'b' ; BANG '!' ; BANG '!' ; IDENTIFIER 'c' ; IDENTIFIER 'a' ; BANG_EQUAL '!=' ; IDENTIFIER 'b' ; NEWLINE ; EOF`
- **Actual:** `BANG '!' ; IDENTIFIER 'a' ; NOT 'not' ; IDENTIFIER 'b' ; BANG '!' ; BANG '!' ; IDENTIFIER 'c' ; IDENTIFIER 'a' ; BANG_EQUAL '!=' ; IDENTIFIER 'b' ; NEWLINE ; EOF  ||  CLI exit=0`
- **Matches expectation:** yes

### 32. `err_unexpected_char` - PASS

- **Purpose:** Unexpected character is reported and scanning continues
- **Input:** `'let x = @'`
- **Expected:** `LET 'let' ; IDENTIFIER 'x' ; EQUAL '=' ; NEWLINE ; EOF  ||  ERRORS: [line 1] Error: Unexpected character '@'.`
- **Actual:** `LET 'let' ; IDENTIFIER 'x' ; EQUAL '=' ; NEWLINE ; EOF  ||  ERRORS: [line 1] Error: Unexpected character '@'.  ||  CLI exit=65`
- **Matches expectation:** yes

### 33. `err_unterminated_string` - PASS

- **Purpose:** String with no closing quote
- **Input:** `'let s = "oops'`
- **Expected:** `LET 'let' ; IDENTIFIER 's' ; EQUAL '=' ; NEWLINE ; EOF  ||  ERRORS: [line 1] Error: Unterminated string.`
- **Actual:** `LET 'let' ; IDENTIFIER 's' ; EQUAL '=' ; NEWLINE ; EOF  ||  ERRORS: [line 1] Error: Unterminated string.  ||  CLI exit=65`
- **Matches expectation:** yes

### 34. `err_string_ends_at_newline` - PASS

- **Purpose:** Strings cannot span lines: the newline ends the error and the next line scans
- **Input:** `'out "abc\nout 1\n'`
- **Expected:** `OUT 'out' ; NEWLINE '\n' ; OUT 'out' ; NUMBER '1' =1 ; NEWLINE '\n' ; EOF  ||  ERRORS: [line 1] Error: Unterminated string.`
- **Actual:** `OUT 'out' ; NEWLINE '\n' ; OUT 'out' ; NUMBER '1' =1 ; NEWLINE '\n' ; EOF  ||  ERRORS: [line 1] Error: Unterminated string.  ||  CLI exit=65`
- **Matches expectation:** yes

### 35. `err_invalid_escape` - PASS

- **Purpose:** Bad escape \q drops that string but the next one still scans
- **Input:** `'"bad\\q" "fine"'`
- **Expected:** `STRING '"fine"' ='fine' ; NEWLINE ; EOF  ||  ERRORS: [line 1] Error: Invalid escape sequence '\q'.`
- **Actual:** `STRING '"fine"' ='fine' ; NEWLINE ; EOF  ||  ERRORS: [line 1] Error: Invalid escape sequence '\q'.  ||  CLI exit=65`
- **Matches expectation:** yes

### 36. `err_invalid_number` - PASS

- **Purpose:** A number glued to letters is one invalid literal
- **Input:** `'12abc 1e 3'`
- **Expected:** `NUMBER '3' =3 ; NEWLINE ; EOF  ||  ERRORS: [line 1] Error: Invalid number literal '12abc'. / [line 1] Error: Invalid number literal '1e'.`
- **Actual:** `NUMBER '3' =3 ; NEWLINE ; EOF  ||  ERRORS: [line 1] Error: Invalid number literal '12abc'. / [line 1] Error: Invalid number literal '1e'.  ||  CLI exit=65`
- **Matches expectation:** yes

### 37. `err_inconsistent_dedent` - PASS

- **Purpose:** Dedent to a width that matches no open block is an error and recovers
- **Input:** `'if a\n      x\n    y\n'`
- **Expected:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; DEDENT ; INDENT ; IDENTIFIER 'y' ; NEWLINE '\n' ; DEDENT ; EOF  ||  ERRORS: [line 3] Error: Inconsistent indentation: this line does not match any outer block.`
- **Actual:** `IF 'if' ; IDENTIFIER 'a' ; NEWLINE '\n' ; INDENT ; IDENTIFIER 'x' ; NEWLINE '\n' ; DEDENT ; INDENT ; IDENTIFIER 'y' ; NEWLINE '\n' ; DEDENT ; EOF  ||  ERRORS: [line 3] Error: Inconsistent indentation: this line does not match any outer block.  ||  CLI exit=65`
- **Matches expectation:** yes

### 38. `err_multiple_recovery` - PASS

- **Purpose:** Errors on different lines keep correct line numbers; scanning recovers
- **Input:** `'let @ x\n= 1\n$ 2'`
- **Expected:** `LET 'let' ; IDENTIFIER 'x' ; NEWLINE '\n' ; EQUAL '=' ; NUMBER '1' =1 ; NEWLINE '\n' ; NUMBER '2' =2 ; NEWLINE ; EOF  ||  ERRORS: [line 1] Error: Unexpected character '@'. / [line 3] Error: Unexpected character '$'.`
- **Actual:** `LET 'let' ; IDENTIFIER 'x' ; NEWLINE '\n' ; EQUAL '=' ; NUMBER '1' =1 ; NEWLINE '\n' ; NUMBER '2' =2 ; NEWLINE ; EOF  ||  ERRORS: [line 1] Error: Unexpected character '@'. / [line 3] Error: Unexpected character '$'.  ||  CLI exit=65`
- **Matches expectation:** yes

### 39. `err_non_ascii` - PASS

- **Purpose:** Identifiers are ASCII only; a non-ASCII letter is an error
- **Input:** `'let café'`
- **Expected:** `LET 'let' ; IDENTIFIER 'caf' ; NEWLINE ; EOF  ||  ERRORS: [line 1] Error: Unexpected character 'é'.`
- **Actual:** `LET 'let' ; IDENTIFIER 'caf' ; NEWLINE ; EOF  ||  ERRORS: [line 1] Error: Unexpected character 'é'.  ||  CLI exit=65`
- **Matches expectation:** yes

### 40. `repl_recovery` - PASS

- **Purpose:** Interactive mode keeps working after a lexical error
- **Input:** `'let x = 1\nlet @ = 2\nout x\n'`
- **Expected:** `exit 0; stderr is exactly the '@' error; tokens for all 3 lines (2x LET, 1x OUT)`
- **Actual:** `exit=0; stderr=["[line 1] Error: Unexpected character '@'."]; stdout has 19 lines`
- **Matches expectation:** yes

### 41. `repl_unterminated_string` - PASS

- **Purpose:** Recovery after an unterminated string in the REPL
- **Input:** `'"oops\nout 1\n'`
- **Expected:** `exit 0; stderr is the unterminated-string error; OUT still scanned`
- **Actual:** `exit=0; stderr=['[line 1] Error: Unterminated string.']; stdout has 9 lines`
- **Matches expectation:** yes

### 42. `repl_line_numbers_restart` - PASS

- **Purpose:** Each REPL entry is its own source, so errors say line 1
- **Input:** `'@\n@\n'`
- **Expected:** `exit 0; two identical line-1 errors`
- **Actual:** `exit=0; stderr=["[line 1] Error: Unexpected character '@'.", "[line 1] Error: Unexpected character '@'."]; stdout has 6 lines`
- **Matches expectation:** yes

### 43. `repl_quit` - PASS

- **Purpose:** :quit ends the session; later input is never scanned
- **Input:** `'let a\n:quit\nlet b\n'`
- **Expected:** `exit 0; token 'a' printed, token 'b' not printed`
- **Actual:** `exit=0; stderr=[]; stdout has 7 lines`
- **Matches expectation:** yes

### 44. `repl_blank_and_eof` - PASS

- **Purpose:** Blank lines are ignored and EOF (Ctrl-D) exits cleanly
- **Input:** `'\n\n'`
- **Expected:** `exit 0; nothing on stderr`
- **Actual:** `exit=0; stderr=[]; stdout has 4 lines`
- **Matches expectation:** yes

### 45. `repl_paste_block` - PASS

- **Purpose:** :paste scans a multi-line indented block as one source
- **Input:** `':paste\nif a\n    x\n\nout 1\n'`
- **Expected:** `exit 0; INDENT and DEDENT printed for the block; the later line still scanned; no errors`
- **Actual:** `exit=0; stderr=[]; stdout has 18 lines`
- **Matches expectation:** yes

### 46. `repl_paste_bad_dedent` - PASS

- **Purpose:** An indentation error inside :paste is reported and the session survives
- **Input:** `':paste\nif a\n      x\n    y\n\nout 1\n'`
- **Expected:** `exit 0; line-3 inconsistent-indentation error; the later line is still scanned`
- **Actual:** `exit=0; stderr=['[line 3] Error: Inconsistent indentation: this line does not match any outer block.']; stdout has 22 lines`
- **Matches expectation:** yes

### 47. `repl_indented_single_line` - PASS

- **Purpose:** A single indented line is scanned (INDENT/DEDENT, no lexical error)
- **Input:** `'    x\n'`
- **Expected:** `exit 0; INDENT and DEDENT printed; stderr empty`
- **Actual:** `exit=0; stderr=[]; stdout has 9 lines`
- **Matches expectation:** yes

### 48. `cli_missing_file` - PASS

- **Purpose:** Nonexistent source file
- **Input:** `args=['does_not_exist.ez']`
- **Expected:** `exit 66; 'Could not read' on stderr`
- **Actual:** `exit=66; stderr=["Could not read path '/home/squishy/CIS343/lab01/test/lab1/inputs/does_not_exist.ez': [Errno 2] No such file or directory: '/home/squishy/CIS343/lab01/test/lab1/inputs/does_not_exist.ez'"]; stdout has 0 lines`
- **Matches expectation:** yes

### 49. `cli_too_many_args` - PASS

- **Purpose:** More than one argument prints usage
- **Input:** `args=['a.ez', 'b.ez']`
- **Expected:** `exit 64; usage message on stderr`
- **Actual:** `exit=64; stderr=['Usage: python src/eezee.py [script]', 'Or: python src/eezee.py']; stdout has 0 lines`
- **Matches expectation:** yes

## Known Limitations

- `2e+` (an exponent sign with no digits) reports `Invalid number literal '2e'` and then scans `+` as `PLUS`.
- Leading zeros are accepted, so `007` is the integer `7`.
- A bare dot is not part of a number: `5.` is `NUMBER DOT` and `.5` is `DOT NUMBER`.
- Identifiers are ASCII only, so accented letters are reported as unexpected characters.
- Only the escapes listed above exist; `\u` and `\x` are not supported, and strings cannot span lines.
- A tab always counts as 4 columns (it does not snap to tab stops), so `2 spaces + tab` is 6 columns.
- There is no line continuation: a statement cannot be split across lines inside parentheses.
- An indented first line produces an `INDENT` token and no lexical error. Rejecting it is the parser's job.
- Interactive mode scans each entry as a separate source, so line numbers restart at 1 for every entry, and a block
  must be entered with `:paste` (a blank line ends the paste, so blank lines cannot appear inside one).
- `->`, `&&`, `||`, `+=` and block comments are not part of the language yet.
- No known failing tests.

<!-- end AI code -->

## Extra Credit Request

I am resquesting extra credit for the following features:

1. **Indentation sensitive scanning** (`NEWLINE, INDENT, DEDENT`). This is a completly different scanning model than what Lox uses. It caused me to spend much more time implementing the Scanner because of all the extra complexity it required. It required implementation of indentation levels, adding logic for tab and space mixing, skipping blank and comment lines, closing blocks at the correct time, and error recovery for inconsistent dedents. It also opened up lots or points of error that I had not anticipated, for example: Windows `\r\n` line endings. But, I think this feature makes it a lot faster to write by not having to end every statement with `;` and close every block with brackets. It also may increase readability by reducing the amount of space taken up by brackets.

> indent_basic, indent_nested_multi_dedent, tab_equals_spaces, two_tabs_equal_eight_spaces, mixed_tabs_and_spaces, blank_and_comment_lines_ignored, comment_at_column_zero_inside_block,dedent_at_eof_no_newline, comment_after_code_in_block, crlf_line_endings, program, err_inconsistent_dedent

2. **Scientific number literals** (`1e3, 2.5E-2, 6e+1`). It required deciding when an `e` is valid, producing a float literal, or invalid depending on where it is placed. 

Tests:

> scientific, err_invalid_number

3. **String escape sequences** (`\n \t \r \0 \" \\`). IT required adding a diagnostic for unknown escapes that discards only the bad string so scanning recoveres.

Tests:

> string_escapes, err_invalid_escape

4. **Enhanced interactive mode.** `:paste` mode lets the interactive prompt handle indented, multi-line blocks. Handling for ctrl-C cancelling, does not terminate scanning from `:paste` mode and gracefully exits. 

Tests:

> repl_paste_block, repl_paste_bad_dedent