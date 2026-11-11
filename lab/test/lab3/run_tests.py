# --- start AI code ---
"""Improved test runner for the Eezee parser.

    python test/lab3/run_tests.py             # PASS/FAIL per test, exit 1 on any failure
    python test/lab3/run_tests.py --markdown  # results as Markdown (pasted into the report)

Every test runs the real program (src/eezee.py) as a subprocess:
  * file mode: the case's source is written to test/lab3/inputs/<name>.ez and passed as an argument
  * interactive mode: the case's lines are piped to the prompt
A test also fails if Python prints a traceback.
"""

import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = ROOT / "src"
INPUTS = HERE / "inputs"
MAIN = SRC / "eezee.py"
sys.path.insert(0, str(HERE))

import cases  # noqa: E402

ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
IGNORED_PROMPT_LINES = ("--- Eezee", ":quit /", "-- Multi-line", "End with", "Exiting...")


def run_cli(args=(), stdin=""):
    return subprocess.run([sys.executable, str(MAIN), "--ast", *map(str, args)], input=stdin,
                          capture_output=True, text=True, encoding="utf-8", env=ENV)


def repl_stdout_lines(stdout):
    """Remove prompts, the banner and blank lines so only program output is left."""
    lines = []
    for line in stdout.splitlines():
        while line.startswith("> "):
            line = line[2:]
        line = line.strip()
        if line and line != ">" and not line.startswith(IGNORED_PROMPT_LINES):
            lines.append(line)
    return lines


def shorten(text, limit=110):
    return text if len(text) <= limit else f"{text[:60]} ... [{len(text)} characters] ... {text[-30:]}"


def result(name, purpose, mode, source, expected, actual, ok, cause=None):
    return dict(name=name, purpose=purpose, mode=mode, source=source, expected=expected,
                actual=actual, ok=ok, cause=cause)


def run_file_case(c):
    INPUTS.mkdir(exist_ok=True)
    path = INPUTS / f"{c['name']}.ez"
    path.write_bytes(c["source"].encode("utf-8"))
    p = run_cli([path])

    if c["stdout"] is not None:
        expected_out, expected_err = c["stdout"] + "\n", c["stderr"]
        expected_text = c["stdout"]
    else:
        expected_out, expected_err = "", c["stderr"]
        expected_text = "\n".join(c["stderr"]) if c["stderr"] else f"stderr contains: {c['err_contains']}"

    if "err_contains" in c:
        err_ok = c["err_contains"] in p.stderr and len(p.stderr.splitlines()) == 1
    else:
        err_ok = p.stderr.splitlines() == expected_err
    ok = (p.stdout == expected_out and err_ok and p.returncode == c["code"]
          and "Traceback" not in p.stderr)

    actual_text = (p.stdout.rstrip("\n") if p.stdout else "") + (p.stderr.rstrip("\n") if p.stderr else "")
    if not actual_text:
        actual_text = "(no output)"
    actual_text += f"\n[exit status {p.returncode}]"
    return result(c["name"], c["purpose"], f"source file `test/lab3/inputs/{path.name}`",
                  c["source"], expected_text + f"\n[exit status {c['code']}]", actual_text, ok,
                  c.get("cause"))


def run_repl_case(c):
    p = run_cli([], c["stdin"])
    out_lines = repl_stdout_lines(p.stdout)
    ok = (out_lines == c["stdout"] and p.stderr.splitlines() == c["stderr"]
          and p.returncode == 0 and "Traceback" not in p.stderr)
    expected = ("stdout: " + " | ".join(c["stdout"])
                + ("\nstderr: " + "\n        ".join(c["stderr"]) if c["stderr"] else ""))
    actual = ("stdout: " + " | ".join(out_lines)
              + ("\nstderr: " + "\n        ".join(p.stderr.splitlines()) if p.stderr else ""))
    return result(c["name"], c["purpose"], "interactive", c["stdin"], expected, actual, ok)


def run_cli_checks():
    results = []
    p = run_cli([INPUTS / "no_such_file.ez"])
    results.append(result(
        "cli_missing_file", "A script path that does not exist", "source file `no_such_file.ez`",
        "(file does not exist)", "stderr starts with 'Could not read path'\n[exit status 66]",
        (p.stderr.strip() or "(no output)") + f"\n[exit status {p.returncode}]",
        p.returncode == 66 and p.stderr.startswith("Could not read path") and "Traceback" not in p.stderr,
        "The file cannot be opened."))
    p = run_cli(["a.ez", "b.ez"])
    results.append(result(
        "cli_too_many_args", "More than one script argument", "command line `eezee.py a.ez b.ez`",
        "(two file arguments)", "usage message on stderr\n[exit status 64]",
        (p.stderr.splitlines()[0] if p.stderr else "(no output)") + f"\n[exit status {p.returncode}]",
        p.returncode == 64 and "Usage" in p.stderr,
        "Only zero or one script is accepted."))
    return results


def run_all():
    return ([run_file_case(c) for c in cases.FILE_CASES]
            + [run_repl_case(c) for c in cases.REPL_CASES]
            + run_cli_checks())


def print_plain(results):
    for r in results:
        print(f"{'PASS' if r['ok'] else 'FAIL'}  {r['name']}")
        if not r["ok"]:
            print(f"      expected: {r['expected']}")
            print(f"      actual:   {r['actual']}")
    passed = sum(r["ok"] for r in results)
    print(f"\n{passed}/{len(results)} tests passed")


def block(text):
    return ["  ```text", *("  " + line for line in text.splitlines() or [""]), "  ```"]


def print_markdown(results):
    passed = sum(r["ok"] for r in results)
    print(f"**{passed}/{len(results)} tests passed.**\n")
    for i, r in enumerate(results, 1):
        print(f"### {i}. `{r['name']}` - {'PASS' if r['ok'] else 'FAIL'}\n")
        print(f"- **Purpose:** {r['purpose']}")
        print(f"- **Run as:** {r['mode']}")
        print("- **Input:**")
        print("\n".join(block(shorten(r["source"].replace("\n", "\\n") if len(r["source"]) > 110
                                       else r["source"].rstrip("\n") or "(empty)"))))
        print("- **Expected:**")
        print("\n".join(block(shorten(r["expected"], 400))))
        print("- **Actual:**")
        print("\n".join(block(shorten(r["actual"], 400))))
        if r["cause"]:
            print(f"- **Cause:** {r['cause']}")
        print(f"- **Matches expectation:** {'yes' if r['ok'] else 'NO'}\n")


def main():
    results = run_all()
    if "--markdown" in sys.argv[1:]:
        print_markdown(results)
    else:
        print_plain(results)
    sys.exit(0 if all(r["ok"] for r in results) else 1)


if __name__ == "__main__":
    main()
# --- end AI code ---
