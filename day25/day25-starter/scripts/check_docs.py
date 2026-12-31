"""Given. The "document" stage of the pre-PR check.

Passes when:
  - CHANGELOG.md has a "## <prompt_version>" heading for the version in config/app.json, and
  - README.md names every script in scripts/ (as "scripts.<name>").
"""
import sys

from src import assistant

if __name__ == "__main__":
    root = assistant.ROOT
    problems = []
    version = assistant.load_config()["prompt_version"]
    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    if f"## {version}" not in changelog:
        problems.append(f"CHANGELOG.md has no '## {version}' entry")
    readme = (root / "README.md").read_text(encoding="utf-8")
    for script in sorted((root / "scripts").glob("*.py")):
        if script.stem != "__init__" and f"scripts.{script.stem}" not in readme:
            problems.append(f"README.md does not mention scripts.{script.stem}")
    print("\n".join(problems) if problems else "Docs OK.")
    print(f"{len(problems)} problem(s).")
    sys.exit(1 if problems else 0)
