"""Day 23 lab result for the Readiness Arena dashboard. No API key needed.

1. This file sits in your day23-starter folder, next to src/ and tests/.
2. Type your name below (as in the participant list). Fill in the 3 lines under "About you".
3. Run:  python lab_day23.py
4. Then from genai/dashboard run:  python devpro.py push 23

It runs the Day 23 tests, one group per level (each group can take up to a minute), and saves your result.
It never changes your code or the tests. Run it as often as you like. Your best push counts.
"""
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

# Each level = one group of the Day 23 tests (in the tests/ folder).
LEVELS = [
    ("basic",     "test_a_ or test_b_",   "Challenges A and B: time split, metrics, baselines, lag and rolling features"),
    ("stretch",   "test_c_",              "Challenge C: XGBoost beats the baseline, 7-day forecast table"),
    ("challenge", "test_ch_ or test_mc_", "Challenge and checkpoint: RMSPE 12.5% or less, drivers, promo what-if, model card v1"),
]

# Count how many times this lab has been run (the "tries" on the dashboard).
tries_file = HERE / ".lab_tries"
tries = int(tries_file.read_text() or 0) + 1 if tries_file.exists() else 1
tries_file.write_text(str(tries))


def run_group(prefix):
    """Run one group of tests. Return (passed, total)."""
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.xml"
        subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
             "tests", "-k", prefix, f"--junitxml={report}"],
            cwd=HERE, capture_output=True, text=True)
        if not report.exists():
            return 0, 0
        suite = ET.parse(report).getroot()
        suite = suite if suite.tag == "testsuite" else suite.find("testsuite")
        total = int(suite.get("tests", 0)) - int(suite.get("skipped", 0))
        failed = int(suite.get("failures", 0)) + int(suite.get("errors", 0))
        return total - failed, total


lab = Lab(name=NAME, day=23, title="Day 23 - ML sales forecasting (baseline, features, XGBoost, drivers)")

for level, prefix, what in LEVELS:
    passed, total = run_group(prefix)
    print(f"{level:9s} {passed}/{total} tests passed  ({what})")
    lab.level(level, done=(total > 0 and passed == total),
              output={"what": what, "passed": passed, "total": total},
              tests=(passed, total), tries=tries)

saved = lab.save(hints_used=HINTS_USED, confidence=CONFIDENCE, learned=LEARNED)

# devpro.py push looks in Downloads, so put a copy there too (next to your quiz result).
downloads = Path.home() / "Downloads"
if downloads.is_dir() and Path(saved).resolve().parent != downloads.resolve():
    shutil.copy(saved, downloads)
    print(f"Copied to {downloads}")
