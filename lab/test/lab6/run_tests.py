# --- start AI code ---
"""Test runner for Lab 6.

    python test/lab6/run_tests.py             # PASS/FAIL per test, exit 1 on any failure
    python test/lab6/run_tests.py --markdown  # results as Markdown (for the report)

File cases are written to test/lab6/inputs/<name>.ez and run with `python src/eezee.py <file>`.
REPL cases pipe lines into `python src/eezee.py`. Any Python traceback fails the test.
"""

import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
INPUTS = HERE / "inputs"
MAIN = ROOT / "src" / "eezee.py"
sys.path.insert(0, str(HERE))

import cases  # noqa: E402

ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
IGNORED = ("--- Eezee", ":quit /", "-- Multi-line", "End with", "Exiting...")


def run_cli(args=(), stdin=""):
    return subprocess.run([sys.executable, str(MAIN), *map(str, args)], input=stdin,
                          capture_output=True, text=True, encoding="utf-8", env=ENV)


def repl_lines(stdout):
    lines = []
    for line in stdout.splitlines():
        while line.startswith("> "):
            line = line[2:]
        line = line.strip()
        if line and line != ">" and not line.startswith(IGNORED):
            lines.append(line)
    return lines


def run_file_case(c):
    INPUTS.mkdir(exist_ok=True)
    path = INPUTS / f"{c['name']}.ez"
    path.write_bytes(c["source"].encode("utf-8"))
    p = run_cli([*c.get("flags", []), path])
    out, err = p.stdout.splitlines(), p.stderr.splitlines()
    ok = out == c["stdout"] and err == c["stderr"] and p.returncode == c["code"] and "Traceback" not in p.stderr
    return dict(name=c["name"], purpose=c["purpose"], run=f"source file `test/lab6/inputs/{path.name}`" + (f" with `{' '.join(c['flags'])}`" if c.get("flags") else ""),
                source=c["source"], expected=c["stdout"] + c["stderr"] + [f"[exit status {c['code']}]"],
                actual=out + err + [f"[exit status {p.returncode}]"], ok=ok)


def run_repl_case(c):
    p = run_cli([], c["stdin"])
    out, err = repl_lines(p.stdout), p.stderr.splitlines()
    ok = out == c["stdout"] and err == c["stderr"] and p.returncode == 0 and "Traceback" not in p.stderr
    fmt = lambda o, e: ["stdout: " + " | ".join(o)] + [f"stderr: {line}" for line in e]
    return dict(name=c["name"], purpose=c["purpose"], run="interactive", source=c["stdin"],
                expected=fmt(c["stdout"], c["stderr"]), actual=fmt(out, err), ok=ok)


def run_all():
    return [run_file_case(c) for c in cases.FILE_CASES] + [run_repl_case(c) for c in cases.REPL_CASES]


def print_plain(results):
    for r in results:
        print(f"{'PASS' if r['ok'] else 'FAIL'}  {r['name']}")
        if not r["ok"]:
            print("      expected:", r["expected"])
            print("      actual:  ", r["actual"])
    print(f"\n{sum(r['ok'] for r in results)}/{len(results)} tests passed")


def block(lines):
    return ["  ```text", *("  " + line for line in (lines or ["(no output)"])), "  ```"]


def print_markdown(results):
    print(f"**{sum(r['ok'] for r in results)}/{len(results)} tests passed.**\n")
    for i, r in enumerate(results, 1):
        print(f"### {i}. `{r['name']}` - {'PASS' if r['ok'] else 'FAIL'}\n")
        print(f"- **Purpose:** {r['purpose']}")
        print(f"- **Run as:** {r['run']}")
        print("- **Input:**")
        print("\n".join(block(r["source"].rstrip("\n").splitlines())))
        print("- **Expected:**")
        print("\n".join(block(r["expected"])))
        print("- **Actual:**")
        print("\n".join(block(r["actual"])))
        print(f"- **Matches expectation:** {'yes' if r['ok'] else 'NO'}\n")


def main():
    results = run_all()
    print_markdown(results) if "--markdown" in sys.argv[1:] else print_plain(results)
    sys.exit(0 if all(r["ok"] for r in results) else 1)


if __name__ == "__main__":
    main()
# --- end AI code ---
