"""Re-grade every saved test 1 solution and compare it with its results file.
Usage: python regrade.py            (exit code 1 if a grade does not match, or a file is missing or incomplete)
       python regrade.py --write    (also rebuilds RESULTS.md)
Test 2 needs Godot, so its results are listed but not re-graded here."""
import glob, json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
T1, T2 = os.path.join(ROOT, "test1-python"), os.path.join(ROOT, "test2-gdscript")
REQUIRED = ("model", "seconds", "hardware", "date")


def names(test, sub, strip=""):
    return {os.path.basename(p)[:len(os.path.basename(p)) - len(strip)] for p in glob.glob(os.path.join(test, sub))}


def load(test):
    return {n: json.load(open(os.path.join(test, "results", n + ".json"), encoding="utf-8"))
            for n in sorted(names(test, "results/*.json", ".json"))}


def counts(line):
    """'1 failed, 32 passed in 0.07s' -> (32, 33)"""
    found = {k: int(v) for v, k in re.findall(r"(\d+) (passed|failed|error)", line)}
    return found.get("passed", 0), sum(found.values())


def grade(name):
    with tempfile.TemporaryDirectory() as d:
        shutil.copy(os.path.join(T1, "solutions", name, "textkit.py"), d)
        shutil.copy(os.path.join(T1, "hidden", "test_hidden.py"), d)
        try:
            g = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_hidden.py"],
                               cwd=d, capture_output=True, text=True, timeout=60)
        except subprocess.TimeoutExpired:
            return "timeout"
        return (g.stdout.strip().splitlines() or [g.stderr[-200:]])[-1]


def main():
    bad, rows = [], []
    for test in (T1, T2):
        results, solutions = names(test, "results/*.json", ".json"), names(test, "solutions/*")
        for n in sorted(results ^ solutions):
            bad.append(f"{os.path.basename(test)}: {n} needs both results/{n}.json and solutions/{n}/")
        for n, r in load(test).items():
            missing = [k for k in REQUIRED if r.get(k) in (None, "") or str(r[k]).startswith("FILL IN")]
            if missing:
                bad.append(f"{os.path.basename(test)}: results/{n}.json is missing {', '.join(missing)}")
    for n, r in load(T1).items():
        if not os.path.exists(os.path.join(T1, "solutions", n, "textkit.py")):
            continue
        line = grade(n)
        ok = counts(line) == counts(r["hidden"]) and counts(line)[1] > 0
        print(("ok      " if ok else "MISMATCH"), n, "|", line)
        if not ok:
            bad.append(f"test1-python: {n} is recorded as '{r['hidden']}' but grades as '{line}'")
        rows.append((1, r, "%d/%d" % counts(line)))
    rows += [(2, r, f"{r['hidden_passed']}/{r['hidden_total']}") for r in load(T2).values()]
    if "--write" in sys.argv:
        rows.sort(key=lambda x: (x[0], -int(x[2].split("/")[0]), x[1]["seconds"]))
        with open(os.path.join(ROOT, "RESULTS.md"), "w", encoding="utf-8", newline="\n") as f:
            f.write("# All results\n\nBuilt by `python regrade.py --write`. Hardware differs between rows, so compare "
                    "the times with care.\n\n| Test | Model | Hidden tests | Time | Timed out | Hardware | Date | By |\n"
                    "|---|---|---|---|---|---|---|---|\n")
            for t, r, score in rows:
                f.write(f"| {t} | {r['model']} | {score} | {r['seconds']} s | {'yes' if 'timeout' in (r.get('error') or '') else 'no'} | "
                        f"{r['hardware']} | {r['date'][:10]} | {r.get('by', 'maintainer')} |\n")
    print("\n".join(["", "PROBLEMS:"] + bad) if bad else "\nAll saved solutions match their recorded results.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
