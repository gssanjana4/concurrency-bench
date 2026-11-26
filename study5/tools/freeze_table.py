"""Print the Freeze table of PREREGISTRATION_STUDY5.md (sha256 of src8/FREEZE.md and of every frozen file outside
src8), or check it: python3 tools/freeze_table.py [--check PREREGISTRATION_STUDY5.md]. Run from the study5 folder."""
import glob, hashlib, sys

FILES = (["src8/FREEZE.md", "run_conc_study5.sh", "run_conc_s5pilot.sh", "analysis8/analyze8.py", "analysis8/core8.py",
          "analysis8/balance8.py", "analysis8/tests_analyze8.py", "analysis8/out/results.json", "analysis8/out/numbers.tex",
          "analysis8/power_study5.json", "STUDY5_DESIGN.md"] + sorted(glob.glob("tools/*.py")))


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


rows = "| file | sha256 |\n|---|---|\n" + "".join(f"| `{p}` | `{sha(p)}` |\n" for p in FILES)
if "--check" in sys.argv:
    text = open(sys.argv[sys.argv.index("--check") + 1]).read()
    bad = [ln for ln in rows.splitlines()[2:] if ln not in text]
    print("\n".join(bad) or f"FREEZE TABLE OK ({len(rows.splitlines()) - 2} files)")
    sys.exit(1 if bad else 0)
print(rows, end="")
