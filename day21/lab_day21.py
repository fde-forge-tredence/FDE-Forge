"""Day 21 lab result for the Readiness Arena dashboard. No API key needed.

1. This file sits in your day21 folder, next to t2s/ and tests/.
2. Type your name below (as in the participant list). Fill in the 3 lines under "About you".
3. Build the database once if you have not:  python -m scripts.build_sql_db
4. Run:  python lab_day21.py
5. Then from genai/dashboard run:  python devpro.py push 21

basic     = Challenges A and B (the client's tests) + your three A5 queries
stretch   = the stretch assignments, handed in as stretch/RESULTS.md (one section each: S1, S2, S3, S4)
challenge = Challenges C and D (the client's tests) + your prompt's SQL accuracy + your write-up + the capstone
It never changes your code, your files or the tests. Run it as often as you like. Your best push counts.
"""
import json
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(Path.home() / "genai" / "dashboard"))   # where devpro setup put forge_save.py
sys.path.append(str(HERE))                                   # or a copy next to this file
from forge_save import Lab

NAME = "Your Name"   # <-- type your full name here

# ---------- About you (edit before you run) ----------
HINTS_USED = 0    # how many hints you got today
CONFIDENCE = 3    # 1 (lost) to 5 (could teach it)
LEARNED = "Type one thing you learned today"
# -----------------------------------------------------

BASIC_TESTS = ["tests/test_day21_model.py", "tests/test_day21_ground.py"]
CHALLENGE_TESTS = ["tests/test_day21_guard.py", "tests/test_day21_score.py"]
DB = HERE / "data" / "analytics" / "rossmann.db"
RESULTS = HERE / "stretch" / "RESULTS.md"

# Count how many times this lab has been run (the "tries" on the dashboard).
tries_file = HERE / ".lab_tries"
tries = int(tries_file.read_text() or 0) + 1 if tries_file.exists() else 1
tries_file.write_text(str(tries))


def run_tests(files):
    """Run some test files. Return (passed, total)."""
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.xml"
        subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
             *files, f"--junitxml={report}"],
            cwd=HERE, capture_output=True, text=True)
        if not report.exists():
            return 0, 0
        suite = ET.parse(report).getroot()
        suite = suite if suite.tag == "testsuite" else suite.find("testsuite")
        total = int(suite.get("tests", 0)) - int(suite.get("skipped", 0))
        failed = int(suite.get("failures", 0)) + int(suite.get("errors", 0))
        return total - failed, total


def run_py(code, timeout=600):
    """Run a few lines of Python in this folder. Return its last printed line ("" if it failed)."""
    r = subprocess.run([sys.executable, "-c", code], cwd=HERE, capture_output=True, text=True, timeout=timeout)
    lines = r.stdout.strip().splitlines()
    return lines[-1] if r.returncode == 0 and lines else ""


def read(path):
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def sections(text):
    """Split markdown into {heading: body} at lines starting with '## '."""
    out, name = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            name = line[3:].strip()
            out[name] = []
        elif line.startswith("# "):
            name = None
        elif name is not None:
            out[name].append(line)
    return {k: "\n".join(v) for k, v in out.items()}


def find(d, word):
    for k, v in d.items():
        if word.lower() in k.lower():
            return v
    return ""


def strip_comments(sql):
    return "\n".join(l for l in sql.splitlines() if not l.strip().startswith("--")).strip()


# ---------- Basic: your database and your three A5 queries ----------
def basic_checks():
    checks = []
    has_view, clean = False, False
    if DB.exists():
        try:
            conn = sqlite3.connect(f"{DB.as_uri()}?mode=ro", uri=True)
            has_view = conn.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='view' AND name='open_days'").fetchone()[0] == 1
            conn.close()
        except sqlite3.Error:
            pass
        clean = run_py("import sqlite3\nfrom t2s.model import DB_PATH, check_model\n"
                       "c = sqlite3.connect(DB_PATH)\nprint(len(check_model(c)))") == "0"
    checks.append(("Challenge A: data/analytics/rossmann.db is built and has the open_days view", has_view))
    checks.append(("Challenge A: check_model finds no problems in your database", clean))
    files = sorted((HERE / "sql" / "day21").glob("a5_*.sql"))
    good = 0
    for f in files:
        sql = strip_comments(read(f)).rstrip(";")
        if not sql or not DB.exists():
            continue
        try:
            conn = sqlite3.connect(f"{DB.as_uri()}?mode=ro", uri=True)
            if conn.execute(sql).fetchmany(1):
                good += 1
            conn.close()
        except sqlite3.Error:
            pass
    checks.append(("Challenge A: all three sql/day21/a5_*.sql files run on your database and return rows",
                   len(files) == 3 and good == 3))
    return checks


# ---------- Challenge: your prompt's score, your write-up, the capstone ----------
SCORE_CODE = """
import json
from pathlib import Path
from t2s.ground import answer_sql
from t2s.guard import open_read_only
from t2s.score import accuracy, grade
items = json.loads(Path('eval/sql_questions.json').read_text(encoding='utf-8'))['questions']
conn = open_read_only()
st = [grade(i, answer_sql(i['question'], provider='standin')['sql'], conn) for i in items]
print(json.dumps(accuracy(st)))
"""


def challenge_checks():
    score = {}
    if DB.exists():
        try:
            score = json.loads(run_py(SCORE_CODE) or "{}")
        except ValueError:
            score = {}
    review = read(HERE / "results" / "sql_score_review.md")
    cap = ""
    if DB.exists() and strip_comments(read(HERE / "sql" / "focus_stores.sql")):
        r = subprocess.run([sys.executable, "-m", "scripts.capstone_sql", "--week-end", "2015-07-31"],
                           cwd=HERE, capture_output=True, text=True, timeout=300)
        cap = r.stdout
    m = re.search(r"Capstone checks: (\d+) of (\d+) passed", cap)
    answer = read(HERE / "results" / "focus_stores.md")
    return [
        ("Challenge D: your prompt scores 0.80 or more on the 20 questions", (score.get("score") or 0) >= 0.80),
        ("Challenge D: results/sql_score_review.md has a before and after score (80+ words)",
         len(review.split()) >= 80 and len(re.findall(r"\d+\s*/\s*20", review)) >= 2),
        ("Capstone: python -m scripts.capstone_sql passes every check", m is not None and m.group(1) == m.group(2)),
        ("Capstone: results/focus_stores.md answers the client (60+ words)", len(answer.split()) >= 60),
    ], score


# ---------- Stretch checks ----------
def stretch_checks():
    parts = sections(read(RESULTS))
    s1, s2, s3, s4 = (find(parts, k) for k in ("S1", "S2", "S3", "S4"))
    code = " ".join(read(p) for p in (HERE / "stretch").glob("*.py")) if (HERE / "stretch").is_dir() else ""
    rows = sum(1 for ln in s1.splitlines() if ln.strip().startswith("|") and not set(ln.strip()) <= set("|-: "))
    return [
        ("S1 attack the guard: code in stretch/ and an S1 table with 15 or more attacks",
         bool(code) and rows >= 16 and len(s1.split()) >= 30),
        ("S2 is the score honest: an S2 section with scores on two databases",
         len(re.findall(r"\b0?\.\d{2}\b", s2)) >= 2 and len(s2.split()) >= 30),
        ("S3 every number traced: an S3 section with your plain-words answer and what the check found",
         "store" in s3.lower() and len(s3.split()) >= 40),
        ("S4 move to DuckDB: an S4 section with timings and a recommendation",
         "duckdb" in s4.lower() and len(re.findall(r"\d+\s*ms|ms\b", s4)) >= 1 and len(s4.split()) >= 40),
    ]


lab = Lab(name=NAME, day=21, title="Day 21 - Text-to-SQL on the store database")

if not DB.exists():
    print("No database yet. Run this first:  python -m scripts.build_sql_db")

# ---------- BASIC: Challenges A and B ----------
what = "Challenges A and B: the analytical database, your A5 queries, schema card, prompt and a question in, rows out"
t_passed, t_total = run_tests(BASIC_TESTS)
checks = basic_checks()
c_ok = sum(1 for _, good in checks if good)
passed, total = t_passed + c_ok, t_total + len(checks)
print(f"basic     {passed}/{total} passed  ({what})")
print(f"          tests {t_passed}/{t_total}")
for name, good in checks:
    print(f"          {'OK     ' if good else 'NOT YET'} {name}")
lab.level("basic", done=(t_total > 0 and passed == total),
          output={"what": what, "passed": passed, "total": total, "tests": [t_passed, t_total],
                  "checks": {name: good for name, good in checks}},
          tests=(passed, total), tries=tries)

# ---------- STRETCH: the 4 stretch assignments ----------
what = "Stretch S1 to S4: stretch/RESULTS.md with one section each"
checks = stretch_checks()
ok = sum(1 for _, good in checks if good)
print(f"stretch   {ok}/{len(checks)} checks passed  ({what})")
for name, good in checks:
    print(f"          {'OK     ' if good else 'NOT YET'} {name}")
lab.level("stretch", done=(ok == len(checks)),
          output={"what": what, "passed": ok, "total": len(checks),
                  "checks": {name: good for name, good in checks}},
          tests=(ok, len(checks)), tries=tries)

# ---------- CHALLENGE: Challenges C and D + capstone ----------
what = "Challenges C and D (guard, read-only, parameters, SQL accuracy score) + capstone (focus stores)"
print("challenge scoring your prompt on 20 questions and running the capstone checks ...")
t_passed, t_total = run_tests(CHALLENGE_TESTS)
checks, score = challenge_checks()
c_ok = sum(1 for _, good in checks if good)
passed, total = t_passed + c_ok, t_total + len(checks)
print(f"challenge {passed}/{total} passed  ({what})")
print(f"          tests {t_passed}/{t_total}")
if score:
    print(f"          SQL accuracy: {score.get('right')}/{score.get('total')} = {score.get('score', 0):.2f}")
for name, good in checks:
    print(f"          {'OK     ' if good else 'NOT YET'} {name}")
lab.level("challenge", done=(t_total > 0 and passed == total),
          output={"what": what, "passed": passed, "total": total, "tests": [t_passed, t_total],
                  "sql_accuracy": score.get("score"),
                  "checks": {name: good for name, good in checks}},
          tests=(passed, total), tries=tries)

saved = lab.save(hints_used=HINTS_USED, confidence=CONFIDENCE, learned=LEARNED)

# devpro.py push looks in Downloads, so put a copy there too (next to your quiz result).
downloads = Path.home() / "Downloads"
if saved and downloads.is_dir() and Path(saved).resolve().parent != downloads.resolve():
    shutil.copy(saved, downloads)
    print(f"Copied to {downloads}")
