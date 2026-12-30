"""Day 22 lab result for the Readiness Arena dashboard. No API key and no GPU needed.

1. This file sits in your day22-starter folder, next to src/ and tests/.
2. Type your name below (as in the participant list). Fill in the 3 lines under "About you".
3. Build your training set once if you have not:  python -m src.build_dataset
4. Run:  python lab_day22.py
5. Then from genai/dashboard run:  python devpro.py push 22

basic     = Challenges A and B (the client's tests) + your training set files
stretch   = the stretch assignments, handed in as stretch/RESULTS.md (one section each: S1, S3)
challenge = Challenges C and D (the client's tests) + more training logs + the comparison table + the decision memo
It never changes your code, your files or the tests. Run it as often as you like. Your best push counts.
"""
import json
import re
import shutil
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

BASIC_TESTS = ["tests/test_dataset.py", "tests/test_lora.py"]
CHALLENGE_TESTS = ["tests/test_trainlog.py", "tests/test_scoring.py"]
CURATED = HERE / "data" / "curated"
RESULTS = HERE / "stretch" / "RESULTS.md"
MEMO = HERE / "docs" / "fine_tune_decision.md"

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


def run_py(code, timeout=300):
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


def jsonl(path):
    rows = []
    for line in read(path).splitlines():
        if line.strip():
            try:
                rows.append(json.loads(line))
            except ValueError:
                return None
    return rows


# ---------- Basic: your training set files ----------
def basic_checks():
    parts = {name: jsonl(CURATED / f"{name}.jsonl") for name in ("train", "val", "test")}
    ok_files = all(p for p in parts.values())
    stores = {n: {r.get("store") for r in p} for n, p in parts.items()} if ok_files else {}
    split = json.loads(read(HERE / "config" / "split.json") or "{}")
    no_overlap = ok_files and not ((stores["train"] & stores["val"]) | (stores["train"] & stores["test"])
                                   | (stores["val"] & stores["test"]))
    right_test = ok_files and stores["test"] == set(split.get("test_stores", [])) \
        and stores["val"] == set(split.get("val_stores", []))
    shape = ok_files and all(
        [m.get("role") for m in r.get("messages", [])] == ["system", "user", "assistant"]
        for p in parts.values() for r in p)
    sizes = ok_files and [len(parts[n]) for n in ("train", "val", "test")] == [430, 53, 52]
    return [
        ("Challenge A: data/curated has train, val and test files, one JSON object per line", bool(ok_files)),
        ("Challenge A: every example has a system, user and assistant message, in that order", bool(shape)),
        ("Challenge A: no store is in more than one file, and val and test hold the stores in config/split.json",
         bool(no_overlap and right_test)),
        ("Challenge A: the bad notes are gone (the file sizes match a fully cleaned set)", bool(sizes)),
    ]


# ---------- Challenge: more training logs, the comparison, the memo ----------
LOGS = [
    ("epoch,train_loss,val_loss\n4,0.20,0.40\n2,0.60,0.45\n1,1.00,0.70\n3,0.35,0.38\n", (3, 4)),
    ("epoch,train_loss,val_loss\n1,0.9,0.50\n2,0.6,0.30\n3,0.4,0.30\n", (2, None)),
    ("epoch,train_loss,val_loss\n1,1.0,0.8\n2,0.7,0.5\n3,0.5,0.6\n4,0.4,0.4\n5,0.3,0.45\n", (4, 3)),
    ("epoch,train_loss,val_loss\n1,1.0,0.7\n2,0.8,0.5\n3,1.4,0.9\n", (2, None)),
    ("epoch,train_loss,val_loss\n1,1.0,0.4\n2,0.8,0.4\n", (1, None)),
    ("epoch,train_loss,eval_loss\n1,0.5,0.4\n", "error"),
]
LOG_CODE = """
import json, sys
from src.trainlog import best_epoch, load_log, overfit_epoch
out = []
for p in sys.argv[1:]:
    try:
        df = load_log(p)
        b, o = best_epoch(df), overfit_epoch(df)
        out.append([b if type(b) is int else 'bad', o if (o is None or type(o) is int) else 'bad'])
    except ValueError as e:
        out.append('error' if 'val_loss' in str(e) else 'other')
    except Exception:
        out.append('crash')
print(json.dumps(out))
"""


def log_checks():
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for i, (text, _) in enumerate(LOGS, 1):
            p = Path(tmp) / f"log_{i}.csv"
            p.write_text(text)
            paths.append(str(p))
        r = subprocess.run([sys.executable, "-c", LOG_CODE, *paths], cwd=HERE,
                           capture_output=True, text=True, timeout=120)
    try:
        got = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        got = [None] * len(LOGS)
    checks = []
    for i, ((_, want), g) in enumerate(zip(LOGS, got), 1):
        good = g == want if want == "error" else (isinstance(g, list) and tuple(g) == want)
        checks.append((f"Challenge C: unseen log {i}", good))
    return checks


def challenge_checks():
    r = subprocess.run([sys.executable, "-m", "src.compare", "runs/sample"], cwd=HERE,
                       capture_output=True, text=True, timeout=300)
    table = r.stdout if r.returncode == 0 else ""
    rows = {ln.split()[0]: ln.split() for ln in table.splitlines() if ln.split()[:1] in (["base"], ["prompted"], ["finetuned"])}
    compare_ok = rows.get("prompted", [""] * 6)[1:3] == ["4.81", "80.8%"] and \
        rows.get("finetuned", [""] * 6)[1:3] == ["4.85", "84.6%"] and \
        rows.get("prompted", [""] * 6)[5:6] == ["22.50"] and rows.get("finetuned", [""] * 6)[5:6] == ["10.56"]
    memo = sections(read(MEMO))
    decision, evidence, why, risks, change = (find(memo, k) for k in ("Decision", "Evidence", "Why", "Risks", "change"))
    template = "One sentence: fine-tune, prompt, or something else"
    bullets = [ln for ln in why.splitlines() if ln.strip().startswith(("-", "*")) and re.search(r"\d", ln)]
    filled_rows = [ln for ln in evidence.splitlines() if ln.strip().startswith("|") and re.search(r"\d\.\d", ln)]
    words = len(read(MEMO).split())
    return [
        ("Challenge D: python -m src.compare runs/sample prints the right quality and cost for both options", compare_ok),
        ("Capstone: the memo's Decision is written (not the template line)",
         len(decision.split()) >= 8 and template not in decision),
        ("Capstone: the memo's Evidence table has your numbers for both options", len(filled_rows) >= 2),
        ("Capstone: the memo's Why has 3 or more points, each with a number", len(bullets) >= 3),
        ("Capstone: Risks and When we would change our mind are written (20+ words each)",
         len(risks.split()) >= 20 and len(change.split()) >= 20),
        ("Capstone: docs/fine_tune_decision.md is 200+ words", words >= 200),
    ]


# ---------- Stretch checks ----------
def stretch_checks():
    parts = sections(read(RESULTS))
    s1, s3 = find(parts, "S1"), find(parts, "S3")
    code = " ".join(read(p) for p in (HERE / "stretch").glob("*.py")) if (HERE / "stretch").is_dir() else ""
    pct = len(re.findall(r"\d+(\.\d+)?\s*%", s1))
    s3_low = s3.lower()
    return [
        ("S1 is our training set balanced: code in stretch/ and an S1 section with counts and shares for train, val and test",
         bool(code) and all(w in s1.lower() for w in ("train", "val", "test")) and pct >= 6 and len(s1.split()) >= 40),
        ("S3 what does 4-bit rounding cost: an S3 section with error and size at 8 and 4 bits, one scale and blocks",
         bool(code) and "block" in s3_low and "byte" in s3_low and "8" in s3 and "4" in s3
         and len(re.findall(r"\d\.\d{3,}", s3)) >= 4 and len(s3.split()) >= 40),
    ]


lab = Lab(name=NAME, day=22, title="Day 22 - Fine-tuning with LoRA and QLoRA")

if not (CURATED / "train.jsonl").exists():
    print("No training set yet. Run this first:  python -m src.build_dataset")

# ---------- BASIC: Challenges A and B ----------
what = "Challenges A and B: a clean training set split by store, and LoRA's tests"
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

# ---------- STRETCH: the 2 stretch assignments ----------
what = "Stretch S1 and S3: stretch/RESULTS.md with one section each"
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
what = "Challenges C and D (training log, fine-tuned vs prompted) + capstone (decision memo)"
print("challenge running your log reader on unseen logs and the comparison ...")
t_passed, t_total = run_tests(CHALLENGE_TESTS)
checks = log_checks() + challenge_checks()
c_ok = sum(1 for _, good in checks if good)
passed, total = t_passed + c_ok, t_total + len(checks)
print(f"challenge {passed}/{total} passed  ({what})")
print(f"          tests {t_passed}/{t_total}")
for name, good in checks:
    print(f"          {'OK     ' if good else 'NOT YET'} {name}")
lab.level("challenge", done=(t_total > 0 and passed == total),
          output={"what": what, "passed": passed, "total": total, "tests": [t_passed, t_total],
                  "checks": {name: good for name, good in checks}},
          tests=(passed, total), tries=tries)

saved = lab.save(hints_used=HINTS_USED, confidence=CONFIDENCE, learned=LEARNED)

# devpro.py push looks in Downloads, so put a copy there too (next to your quiz result).
downloads = Path.home() / "Downloads"
if saved and downloads.is_dir() and Path(saved).resolve().parent != downloads.resolve():
    shutil.copy(saved, downloads)
    print(f"Copied to {downloads}")
