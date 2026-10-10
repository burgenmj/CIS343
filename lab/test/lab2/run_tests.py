# --- start AI code ---
"""Improved test runner for the Eezee AST classes and printer.

    python test/lab2/run_tests.py             # PASS/FAIL per test, exit 1 on any failure
    python test/lab2/run_tests.py --markdown  # results as Markdown (pasted into the report)

Checks:
  1. Every hard-coded AST in cases.py prints exactly the expected string.
  2. Every AST class stores every field it is given.
  3. src/expr.py is exactly what src/ast_generate.py produces right now.
  4. `python src/ast_printer.py` prints the lab handout's example.
"""

import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))
sys.path.insert(0, str(HERE))

import cases                            # noqa: E402
import expr as expr_module              # noqa: E402
import ast_generate as generate_ast     # noqa: E402
from ast_printer import AstPrinter      # noqa: E402

ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")


def result(name, purpose, expected, actual, ast=None):
    return dict(name=name, purpose=purpose, ast=ast, expected=expected,
                actual=actual, ok=(expected == actual))


def run_ast_cases():
    results = []
    for c in cases.CASES:
        try:
            tree = eval(c["ast"], cases.NS)
            actual = AstPrinter().print(tree)
        except Exception as e:  # a crash is a failed test, not a crashed runner
            actual = f"EXCEPTION: {e!r}"
        results.append(result(c["name"], c["purpose"], c["expected"], actual, c["ast"]))
    return results


def check_fields():
    problems = []
    for name, (fields, _rule) in generate_ast.EXPRESSIONS.items():
        sentinels = [object() for _ in fields]
        node = getattr(expr_module, name[0].upper() + name[1:])(*sentinels)
        for field, sentinel in zip(fields, sentinels):
            if getattr(node, field, None) is not sentinel:
                problems.append(f"{name}.{field}")
    n = len(generate_ast.EXPRESSIONS)
    expected = f"all {n} classes store every field"
    actual = expected if not problems else "missing/wrong: " + ", ".join(problems)
    return result("ast_classes_store_fields",
                  "Each node class keeps every constructor argument as an attribute",
                  expected, actual)


def check_generator_in_sync():
    on_disk = (SRC / "expr.py").read_text(encoding="utf-8")
    fresh = generate_ast.generate()
    return result("generated_file_up_to_date",
                  "src/expr.py matches what src/ast_generate.py generates",
                  "identical", "identical" if on_disk == fresh else "DIFFERENT (re-run ast_generate.py)")


def check_demo_cli():
    proc = subprocess.run([sys.executable, str(SRC / "ast_printer.py")],
                          capture_output=True, text=True, encoding="utf-8", env=ENV)
    return result("demo_cli",
                  "`python src/ast_printer.py` prints the handout example",
                  "(* (- 123) (group 45.67))", proc.stdout.strip() or proc.stderr.strip())


def run_all():
    return run_ast_cases() + [check_fields(), check_generator_in_sync(), check_demo_cli()]


def print_plain(results):
    for r in results:
        print(f"{'PASS' if r['ok'] else 'FAIL'}  {r['name']}")
        if not r["ok"]:
            print(f"      expected: {r['expected']}")
            print(f"      actual:   {r['actual']}")
    passed = sum(r["ok"] for r in results)
    print(f"\n{passed}/{len(results)} tests passed")


def print_markdown(results):
    passed = sum(r["ok"] for r in results)
    print(f"**{passed}/{len(results)} tests passed.**\n")
    for i, r in enumerate(results, 1):
        print(f"### {i}. `{r['name']}` - {'PASS' if r['ok'] else 'FAIL'}\n")
        print(f"- **Purpose:** {r['purpose']}")
        if r["ast"]:
            print("- **Hard-coded AST:**\n")
            print("  ```python")
            for line in r["ast"].splitlines():
                print("  " + line)
            print("  ```\n")
        print(f"- **Expected:** `{r['expected']}`")
        print(f"- **Actual:** `{r['actual']}`")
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
