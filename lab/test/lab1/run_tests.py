# --- start AI code ---
"""Improved test runner for the Eezee scanner.

    python3 test/lab1/run_tests.py             # run all tests, print PASS/FAIL
    python3 test/lab1/run_tests.py --markdown  # print results as Markdown (for the report)

Every scanner case is checked twice: directly through the Scanner class, and
end-to-end by running `src/eezee.py` on the matching file in test/lab1/inputs/
(exit code, stderr, and the token types printed on stdout).
The runner (re)writes the .ez input files each time, so they always match.
"""

import ast
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = ROOT / "src"
INPUTS = HERE / "inputs"
MAIN = SRC / "eezee.py"
EXT = ".ez"
sys.path.insert(0, str(SRC))

from scanner import Scanner  # noqa: E402

ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")


# ---------------------------------------------------------------- helpers

def T(type_, lexeme, literal=None, line=None):
    """Expected token. line=None means 'do not check the line'."""
    return (type_, lexeme, literal, line)


SPECIAL = {"NL": ("NEWLINE", "\n"), "NL0": ("NEWLINE", ""),
           "INDENT": ("INDENT", ""), "DEDENT": ("DEDENT", ""), "EOF": ("EOF", "")}


def S(spec):
    """Compact expected tokens.

    'TYPE:lexeme' or 'TYPE:lexeme@<python literal>' for normal tokens, and
    NL (real newline), NL0 (synthetic newline at end of file), INDENT, DEDENT, EOF.
    """
    out = []
    for item in spec.split():
        if item in SPECIAL:
            out.append(T(*SPECIAL[item]))
            continue
        literal = None
        if "@" in item:
            item, lit = item.split("@", 1)
            literal = ast.literal_eval(lit)
        type_, lexeme = item.split(":", 1)
        out.append(T(type_, lexeme, literal))
    return out


def case(name, purpose, source, tokens, errors=(), counts=None):
    return dict(name=name, purpose=purpose, source=source, tokens=tokens,
                errors=list(errors), counts=counts)


def err(line, message):
    return f"[line {line}] Error: {message}"


KEYWORDS = [("let", "LET"), ("fn", "FN"), ("out", "OUT"), ("read", "READ"),
            ("null", "NULL"), ("true", "TRUE"), ("false", "FALSE"), ("if", "IF"),
            ("eif", "ELIF"), ("else", "ELSE"), ("while", "WHILE"), ("for", "FOR"),
            ("in", "IN"), ("break", "BREAK"), ("continue", "CONTINUE"),
            ("give", "GIVE"), ("and", "AND"), ("or", "OR"), ("not", "NOT")]
KEYWORD_LITERALS = {"true": True, "false": False}

BAD_DEDENT = "Inconsistent indentation: this line does not match any outer block."

PROGRAM = """fn test(one, two)
    let variable = 2

    out "this is text " + variable

    let input = read

    let nothing = null
    let boo = true
    let boo2 = false

    let returner = ret()

    if variable == returner
        out "same"
    eif boo and boo2 == false
        out "boo"
    else
        out "other"

    while boo == true
        variable++

        if variable > 10
            break

    // continue

    for num in nums
        continue

fn ret()
    let sender = 3

    give sender
"""

# ------------------------------------------------------------ scanner cases

CASES = [
    # ---- basic tokens (sources have no trailing newline, so NL0 closes the line)
    case("punctuation", "Every single-character token",
         "( ) [ ] , . + - / * %",
         S("LEFT_PAREN:( RIGHT_PAREN:) LEFT_BRACKET:[ RIGHT_BRACKET:] COMMA:, DOT:. "
           "PLUS:+ MINUS:- SLASH:/ STAR:* PERCENT:% NL0")),
    
    case("operators", "Every one- and two-character operator, including ++ and --",
         "! != = == > >= < <= ++ --",
         S("BANG:! BANG_EQUAL:!= EQUAL:= EQUAL_EQUAL:== GREATER:> GREATER_EQUAL:>= LESS:< "
           "LESS_EQUAL:<= PLUS_PLUS:++ MINUS_MINUS:-- NL0")),

    case("maximal_munch", "Longest match wins: a+++b is ++ then +; a---b is -- then -",
         "a+++b a---b !==",
         S("IDENTIFIER:a PLUS_PLUS:++ PLUS:+ IDENTIFIER:b IDENTIFIER:a MINUS_MINUS:-- "
           "MINUS:- IDENTIFIER:b BANG_EQUAL:!= EQUAL:= NL0")),

    case("arrow_is_two_tokens", "-> is not an operator (dropped): it scans as - then >",
         "a->b",
         S("IDENTIFIER:a MINUS:- GREATER:> IDENTIFIER:b NL0")),

    case("keywords", "All 19 keywords; true/false carry booleans, eif becomes ELIF",
         " ".join(w for w, _ in KEYWORDS),
         [T(t, w, KEYWORD_LITERALS.get(w)) for w, t in KEYWORDS] + S("NL0")),

    case("removed_lox_keywords", "Lox words Eezee does not reserve are plain identifiers",
         "var fun print nil class this super return",
         S("IDENTIFIER:var IDENTIFIER:fun IDENTIFIER:print IDENTIFIER:nil "
           "IDENTIFIER:class IDENTIFIER:this IDENTIFIER:super IDENTIFIER:return NL0")),

    case("identifiers", "Identifier shapes; ret is a function name, keyword prefixes are identifiers",
         "foo _bar baz_9 letx Let LET ret _ inx",
         S("IDENTIFIER:foo IDENTIFIER:_bar IDENTIFIER:baz_9 IDENTIFIER:letx "
           "IDENTIFIER:Let IDENTIFIER:LET IDENTIFIER:ret IDENTIFIER:_ IDENTIFIER:inx NL0")),

    case("integers", "Integer literals become Python ints (leading zeros allowed)",
         "0 42 007",
         S("NUMBER:0@0 NUMBER:42@42 NUMBER:007@7 NL0")),

    case("floats", "Decimal literals become Python floats",
         "3.14 0.5",
         S("NUMBER:3.14@3.14 NUMBER:0.5@0.5 NL0")),

    case("scientific", "Scientific notation with optional sign and either e/E",
         "1e3 2.5E-2 6e+1",
         S("NUMBER:1e3@1000.0 NUMBER:2.5E-2@0.025 NUMBER:6e+1@60.0 NL0")),

    case("number_edges", "'5.' and '.5' are not numbers with a bare dot; '1.2.3' splits",
         "5. .5 1.2.3",
         S("NUMBER:5@5 DOT:. DOT:. NUMBER:5@5 NUMBER:1.2@1.2 DOT:. NUMBER:3@3 NL0")),

    case("strings", "Plain and empty strings; literal drops the quotes",
         '"hello" ""',
         [T("STRING", '"hello"', "hello"), T("STRING", '""', ""), T("NEWLINE", "")]),

    case("string_escapes", r"All escapes: \n \t \" \\",
         r'"a\nb\t\"q\"\\"',
         [T("STRING", r'"a\nb\t\"q\"\\"', 'a\nb\t"q"\\'), T("NEWLINE", "")]),

    case("line_comment_only", "A comment-only line produces no tokens; later lines keep correct numbers",
         "// only a comment\nlet x\n",
         [T("LET", "let", None, 2), T("IDENTIFIER", "x", None, 2),
          T("NEWLINE", "\n", None, 2), T("EOF", "", None, 3)]),

    case("comment_after_code", "A trailing // comment is skipped but the line still ends in NEWLINE",
         "let x // trailing",
         S("LET:let IDENTIFIER:x NL0")),

    case("slash_vs_comment", "A lone / is division, not a comment",
         "a / b",
         S("IDENTIFIER:a SLASH:/ IDENTIFIER:b NL0")),

    case("whitespace_inside_line", "Spaces, tabs and \\r inside a line are ignored",
         "a\t\r b",
         S("IDENTIFIER:a IDENTIFIER:b NL0")),

    case("empty_source", "Empty input yields only EOF",
         "",
         [T("EOF", "", None, 1)]),

    case("blank_source", "Whitespace-only input yields only EOF on the last line",
         "  \n\n   ",
         [T("EOF", "", None, 3)]),

    # ---- indentation
    case("indent_basic", "One block: NEWLINE, INDENT, then DEDENT when the block ends (with lines)",
         "fn f\n    give 1\nout 2\n",
         [T("FN", "fn", None, 1), T("IDENTIFIER", "f", None, 1), T("NEWLINE", "\n", None, 1),
          T("INDENT", "", None, 2), T("GIVE", "give", None, 2), T("NUMBER", "1", 1, 2),
          T("NEWLINE", "\n", None, 2), T("DEDENT", "", None, 3), T("OUT", "out", None, 3),
          T("NUMBER", "2", 2, 3), T("NEWLINE", "\n", None, 3), T("EOF", "", None, 4)]),

    case("indent_nested_multi_dedent", "Two nested blocks closed by one line give two DEDENTs",
         "if a\n  if b\n    x\ny\n",
         S("IF:if IDENTIFIER:a NL INDENT IF:if IDENTIFIER:b NL INDENT IDENTIFIER:x NL "
           "DEDENT DEDENT IDENTIFIER:y NL")),

    case("tab_equals_spaces", "A tab is the same distance as 4 spaces: no INDENT/DEDENT between them",
         "if a\n\tx\n    y\n",
         S("IF:if IDENTIFIER:a NL INDENT IDENTIFIER:x NL IDENTIFIER:y NL DEDENT EOF")),

    case("two_tabs_equal_eight_spaces", "Two tabs equal eight spaces",
         "if a\n\t\tx\n        y\n",
         S("IF:if IDENTIFIER:a NL INDENT IDENTIFIER:x NL IDENTIFIER:y NL DEDENT EOF")),

    case("mixed_tabs_and_spaces", "Tabs and spaces mixed on one line add up (2 spaces + tab + 2 spaces = 2 tabs)",
         "if a\n  \t  x\n\t\tz\n",
         S("IF:if IDENTIFIER:a NL INDENT IDENTIFIER:x NL IDENTIFIER:z NL DEDENT EOF")),

    case("blank_and_comment_lines_ignored", "Blank lines and comment-only lines do not change indentation",
         "if a\n\n    // note\n    x\n\n",
         S("IF:if IDENTIFIER:a NL INDENT IDENTIFIER:x NL DEDENT EOF")),

    case("comment_at_column_zero_inside_block", "A column-0 comment inside a block does not end the block",
         "if a\n    x\n// back at zero\n    y\n",
         S("IF:if IDENTIFIER:a NL INDENT IDENTIFIER:x NL IDENTIFIER:y NL DEDENT EOF")),

    case("dedent_at_eof_no_newline", "File ends inside a block with no final newline: NEWLINE then DEDENT",
         "if a\n    x",
         S("IF:if IDENTIFIER:a NL INDENT IDENTIFIER:x NL0 DEDENT EOF")),

    case("comment_after_code_in_block", "A trailing comment inside a block does not disturb layout tokens",
         "if a\n    x // c\n",
         S("IF:if IDENTIFIER:a NL INDENT IDENTIFIER:x NL DEDENT EOF")),

    case("crlf_line_endings", "Windows \\r\\n line endings scan the same as \\n",
         "if a\r\n    x\r\n",
         S("IF:if IDENTIFIER:a NL INDENT IDENTIFIER:x NL DEDENT EOF")),

    case("program", "The full sample program: 8 blocks open and close, 23 logical lines, no errors",
         PROGRAM, None,
         counts={"INDENT": 8, "DEDENT": 8, "NEWLINE": 23, "FN": 2, "ELIF": 1, "ELSE": 1,
                 "PLUS_PLUS": 1, "GIVE": 1, "BREAK": 1, "CONTINUE": 1, "READ": 1,
                 "NULL": 1, "AND": 1, "FOR": 1, "IN": 1, "EOF": 1}),

    case("bang_and_not", "! and not both exist: ! is its own token, not is a keyword",
             "!a not b !!c a!=b",
             S("BANG:! IDENTIFIER:a NOT:not IDENTIFIER:b BANG:! BANG:! IDENTIFIER:c "
               "IDENTIFIER:a BANG_EQUAL:!= IDENTIFIER:b NL0")),
    
    # ---- lexical errors
    case("err_unexpected_char", "Unexpected character is reported and scanning continues",
         "let x = @",
         S("LET:let IDENTIFIER:x EQUAL:= NL0"),
         [err(1, "Unexpected character '@'.")]),

    case("err_unterminated_string", "String with no closing quote",
         'let s = "oops',
         S("LET:let IDENTIFIER:s EQUAL:= NL0"),
         [err(1, "Unterminated string.")]),

    case("err_string_ends_at_newline", "Strings cannot span lines: the newline ends the error and the next line scans",
         'out "abc\nout 1\n',
         S("OUT:out NL OUT:out NUMBER:1@1 NL"),
         [err(1, "Unterminated string.")]),

    case("err_invalid_escape", r"Bad escape \q drops that string but the next one still scans",
         r'"bad\q" "fine"',
         [T("STRING", '"fine"', "fine"), T("NEWLINE", "")],
         [err(1, r"Invalid escape sequence '\q'.")]),

    case("err_invalid_number", "A number glued to letters is one invalid literal",
         "12abc 1e 3",
         S("NUMBER:3@3 NL0"),
         [err(1, "Invalid number literal '12abc'."), err(1, "Invalid number literal '1e'.")]),

    case("err_inconsistent_dedent", "Dedent to a width that matches no open block is an error and recovers",
         "if a\n      x\n    y\n",
         S("IF:if IDENTIFIER:a NL INDENT IDENTIFIER:x NL DEDENT INDENT IDENTIFIER:y NL DEDENT EOF"),
         [err(3, BAD_DEDENT)]),

    case("err_multiple_recovery", "Errors on different lines keep correct line numbers; scanning recovers",
         "let @ x\n= 1\n$ 2",
         S("LET:let IDENTIFIER:x NL EQUAL:= NUMBER:1@1 NL NUMBER:2@2 NL0"),
         [err(1, "Unexpected character '@'."), err(3, "Unexpected character '$'.")]),

    case("err_non_ascii", "Identifiers are ASCII only; a non-ASCII letter is an error",
         "let caf\u00e9",
         S("LET:let IDENTIFIER:caf NL0"),
         [err(1, "Unexpected character '\u00e9'.")]),
]


# ---------------------------------------------------------------- running

def fmt_tokens(items, show_lines):
    parts = []
    for type_, lexeme, literal, line in items:
        s = f"{type_} {lexeme!r}" if lexeme else type_
        if literal is not None:
            s += f" ={literal!r}"
        if show_lines:
            s += f" @L{line}"
        parts.append(s)
    return " ; ".join(parts)


def tok_matches(actual, expected):
    type_, lexeme, literal, line = expected
    return (actual.type.name == type_ and actual.lexeme == lexeme
            and repr(actual.literal) == repr(literal)
            and (line is None or actual.line == line))


def run_cli(args=(), stdin=""):
    return subprocess.run([sys.executable, str(MAIN), "--tokens", *map(str, args)], input=stdin,
                          capture_output=True, text=True, encoding="utf-8", env=ENV)


def result_for_case(c):
    scanner = Scanner(c["source"])
    actual = scanner.scan_tokens()
    actual_errs = [err(e.line, e.message) for e in scanner.errors]

    path = INPUTS / f"{c['name']}{EXT}"
    path.write_bytes(c["source"].encode("utf-8"))
    proc = run_cli([path])
    cli_types = [ln.split()[1] for ln in proc.stdout.splitlines() if ln.strip()]
    cli_base = (proc.returncode == (65 if c["errors"] else 0)
                and proc.stderr.splitlines() == c["errors"])

    if c["counts"] is not None:  # property-style case (long program)
        seen = {}
        for t in actual:
            seen[t.type.name] = seen.get(t.type.name, 0) + 1
        got = {k: seen.get(k, 0) for k in c["counts"]}
        ok = got == c["counts"] and actual_errs == [] and cli_base \
            and [t.type.name for t in actual] == cli_types
        return dict(title=c["name"], purpose=c["purpose"], input=f"({path.name}, {len(c['source'].splitlines())} lines)",
                    expected="counts " + str(c["counts"]) + ", no errors",
                    actual="counts " + str(got) + f", errors={actual_errs}, CLI exit={proc.returncode}",
                    ok=ok)

    expected = list(c["tokens"])
    if not expected or expected[-1][0] != "EOF":
        expected.append(T("EOF", "", None, None))
    show_lines = any(e[3] is not None for e in expected)
    api_ok = (len(actual) == len(expected)
              and all(tok_matches(a, e) for a, e in zip(actual, expected))
              and actual_errs == c["errors"])
    cli_ok = cli_base and cli_types == [e[0] for e in expected]

    actual_items = [(a.type.name, a.lexeme, a.literal, a.line) for a in actual]
    exp_text = fmt_tokens(expected, show_lines)
    act_text = fmt_tokens(actual_items, show_lines)
    if c["errors"]:
        exp_text += "  ||  ERRORS: " + " / ".join(c["errors"])
    if actual_errs:
        act_text += "  ||  ERRORS: " + " / ".join(actual_errs)
    act_text += f"  ||  CLI exit={proc.returncode}"
    return dict(title=c["name"], purpose=c["purpose"], input=repr(c["source"]),
                expected=exp_text, actual=act_text, ok=api_ok and cli_ok)


def cli_results():
    out = []

    def add(title, purpose, stdin, args, expected, check):
        p = run_cli(args, stdin)
        actual = (f"exit={p.returncode}; stderr={p.stderr.splitlines()}; "
                  f"stdout has {len(p.stdout.splitlines())} lines")
        out.append(dict(title=title, purpose=purpose,
                        input=repr(stdin) if not args else f"args={[Path(a).name for a in args]}",
                        expected=expected, actual=actual, ok=check(p)))

    add("repl_recovery", "Interactive mode keeps working after a lexical error",
        "let x = 1\nlet @ = 2\nout x\n", [],
        "exit 0; stderr is exactly the '@' error; tokens for all 3 lines (2x LET, 1x OUT)",
        lambda p: p.returncode == 0
        and p.stderr.splitlines() == [err(1, "Unexpected character '@'.")]
        and p.stdout.count("LET") == 2 and p.stdout.count("OUT") == 1)

    add("repl_unterminated_string", "Recovery after an unterminated string in the REPL",
        '"oops\nout 1\n', [],
        "exit 0; stderr is the unterminated-string error; OUT still scanned",
        lambda p: p.returncode == 0
        and p.stderr.splitlines() == [err(1, "Unterminated string.")]
        and "OUT" in p.stdout)

    add("repl_line_numbers_restart", "Each REPL entry is its own source, so errors say line 1",
        "@\n@\n", [],
        "exit 0; two identical line-1 errors",
        lambda p: p.returncode == 0
        and p.stderr.splitlines() == [err(1, "Unexpected character '@'.")] * 2)

    add("repl_quit", ":quit ends the session; later input is never scanned",
        "let a\n:quit\nlet b\n", [],
        "exit 0; token 'a' printed, token 'b' not printed",
        lambda p: p.returncode == 0 and "'a'" in p.stdout and "'b'" not in p.stdout)

    add("repl_blank_and_eof", "Blank lines are ignored and EOF (Ctrl-D) exits cleanly",
        "\n\n", [],
        "exit 0; nothing on stderr",
        lambda p: p.returncode == 0 and p.stderr == "")

    add("repl_paste_block", ":paste scans a multi-line indented block as one source",
        ":paste\nif a\n    x\n\nout 1\n", [],
        "exit 0; INDENT and DEDENT printed for the block; the later line still scanned; no errors",
        lambda p: p.returncode == 0 and p.stderr == "" and "INDENT" in p.stdout
        and "DEDENT" in p.stdout and "OUT" in p.stdout)

    add("repl_paste_bad_dedent", "An indentation error inside :paste is reported and the session survives",
        ":paste\nif a\n      x\n    y\n\nout 1\n", [],
        "exit 0; line-3 inconsistent-indentation error; the later line is still scanned",
        lambda p: p.returncode == 0 and p.stderr.splitlines() == [err(3, BAD_DEDENT)]
        and "OUT" in p.stdout)

    add("repl_indented_single_line", "A single indented line is scanned (INDENT/DEDENT, no lexical error)",
        "    x\n", [],
        "exit 0; INDENT and DEDENT printed; stderr empty",
        lambda p: p.returncode == 0 and p.stderr == "" and "INDENT" in p.stdout
        and "DEDENT" in p.stdout)

    add("cli_missing_file", "Nonexistent source file",
        "", [HERE / "inputs" / f"does_not_exist{EXT}"],
        "exit 66; 'Could not read' on stderr",
        lambda p: p.returncode == 66 and "Could not read" in p.stderr)

    add("cli_too_many_args", "More than one argument prints usage",
        "", [f"a{EXT}", f"b{EXT}"],
        "exit 64; usage message on stderr",
        lambda p: p.returncode == 64 and "Usage" in p.stderr)
    return out


def to_markdown(results):
    passed = sum(r["ok"] for r in results)
    lines = ["## Test results", "",
             f"**{passed}/{len(results)} tests passed.** Inputs are shown as Python string "
             "literals (`\\n` = newline, `\\t` = tab). Token notation: `TYPE 'lexeme' =literal`; "
             "`@Ln` marks a checked line number.", ""]
    for i, r in enumerate(results, 1):
        lines += [f"### {i}. `{r['title']}` - {'PASS' if r['ok'] else 'FAIL'}", "",
                  f"- **Purpose:** {r['purpose']}",
                  f"- **Input:** `{r['input']}`",
                  f"- **Expected:** `{r['expected']}`",
                  f"- **Actual:** `{r['actual']}`",
                  f"- **Matches expectation:** {'yes' if r['ok'] else 'NO'}", ""]
    return "\n".join(lines)


def main():
    results = [result_for_case(c) for c in CASES] + cli_results()
    if "--markdown" in sys.argv:
        print(to_markdown(results))
    else:
        for r in results:
            print(("PASS" if r["ok"] else "FAIL"), r["title"])
            if not r["ok"]:
                print("   expected:", r["expected"])
                print("   actual:  ", r["actual"])
        passed = sum(r["ok"] for r in results)
        print(f"\n{passed}/{len(results)} passed")
    sys.exit(0 if all(r["ok"] for r in results) else 1)


if __name__ == "__main__":
    main()
# --- end AI code ---
