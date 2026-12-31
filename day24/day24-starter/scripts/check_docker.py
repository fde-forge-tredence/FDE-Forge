"""Day 24. Given: do not edit. Check the Docker files against the team's rules, without running Docker.

  python -m scripts.check_docker
Checks Dockerfile, .dockerignore and docker-compose.yml. Prints every rule that is broken.
These rules catch common mistakes. They cannot prove the containers really start and talk to each
other: only docker compose up and the smoke test can show that.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

DOCKERFILE, IGNORE, COMPOSE = Path("Dockerfile"), Path(".dockerignore"), Path("docker-compose.yml")
SECRET_NAME = re.compile(r"(KEY|TOKEN|SECRET|PASSWORD)", re.I)


def instructions(text: str) -> list[tuple[str, str]]:
    """Dockerfile lines as (INSTRUCTION, rest). Comments, blank lines and line joins (\\) handled."""
    joined = re.sub(r"\\\n", " ", text)
    out = []
    for line in joined.splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            word, _, rest = line.partition(" ")
            out.append((word.upper(), rest.strip()))
    return out


def dockerfile_problems(text: str) -> list[str]:
    """Every Dockerfile rule that is broken."""
    ins = instructions(text)
    if not ins:
        return ["D0 Dockerfile is empty"]
    froms = [rest for word, rest in ins if word == "FROM"]
    problems = []
    if len(froms) < 2:
        problems.append("D1 needs two stages: a build stage and a runtime stage (two FROM lines)")
    first = re.search(r"\s+AS\s+(\S+)", froms[0], re.I) if froms else None
    if froms and not first:
        problems.append("D1 the first stage needs a name: FROM <image> AS <name>")
    for f in froms:
        image = f.split()[0]
        if ":" not in image or image.endswith(":latest") or not re.search(r":\d", image):
            problems.append(f"D2 pin the base image to a version, not latest: {image}")
    if first and not any(w == "COPY" and f"--from={first.group(1)}" in r for w, r in ins):
        problems.append(f"D3 the runtime stage must copy the installed libraries from the build stage: COPY --from={first.group(1)} ...")
    users = [r.split()[0] for w, r in ins if w == "USER" and r]
    if not users or users[-1] in ("root", "0"):
        problems.append("D4 the app must not run as root: add a user and a USER line")
    if not any(w == "EXPOSE" and "8000" in r.split() for w, r in ins):
        problems.append("D5 EXPOSE 8000, the port the API listens on")
    cmd = " ".join(r for w, r in ins if w in ("CMD", "ENTRYPOINT"))
    if "uvicorn" not in cmd or "app.api:app" not in cmd or "--host" not in cmd:
        problems.append("D6 the default command must start the API: uvicorn app.api:app with --host and --port")
    for w, r in ins:
        if w == "COPY" and ".env" in r.split():
            problems.append("D7 never copy .env into the image")
        if w in ("ENV", "ARG") and SECRET_NAME.search(r) and "=" in r and r.split("=", 1)[1].strip():
            problems.append(f"D7 no secret values in the Dockerfile: {w} {r.split('=')[0]}=...")
    return problems


def dockerignore_problems(text: str) -> list[str]:
    lines = {l.strip().rstrip("/") for l in text.splitlines() if l.strip() and not l.strip().startswith("#")}
    problems = []
    if ".env" not in lines:
        problems.append("I1 .dockerignore must list .env, so the keys never go into the image")
    for name in (".venv", ".git"):
        if name not in lines:
            problems.append(f"I2 .dockerignore must list {name}: it is big and not needed in the image")
    return problems


def compose_problems(data) -> list[str]:
    if not isinstance(data, dict) or not isinstance(data.get("services"), dict):
        return ["C0 docker-compose.yml has no services"]
    svc = data["services"]
    problems = []
    for name in ("api", "dashboard"):
        if name not in svc:
            problems.append(f"C1 needs a service called {name}")
    api, dash = svc.get("api") or {}, svc.get("dashboard") or {}

    def ports(s):
        return [str(p) for p in s.get("ports", [])]
    if "api" in svc and not any(p.endswith("8000") for p in ports(api)):
        problems.append("C2 the api service must publish port 8000")
    if "dashboard" in svc and not any(p.endswith("8501") for p in ports(dash)):
        problems.append("C2 the dashboard service must publish port 8501")
    if "api" in svc and "healthcheck" not in api:
        problems.append("C3 the api service needs a healthcheck that calls /health")
    deps = dash.get("depends_on", {})
    if "dashboard" in svc and "api" not in deps:
        problems.append("C4 the dashboard must depend on the api")
    if "dashboard" in svc:
        cmd = dash.get("command", "")
        cmd = " ".join(cmd) if isinstance(cmd, list) else str(cmd)
        if "streamlit" not in cmd or "app/dashboard.py" not in cmd:
            problems.append("C5 the dashboard command must run streamlit on app/dashboard.py")
        env = dash.get("environment", {})
        names = env.keys() if isinstance(env, dict) else [str(e).split("=")[0] for e in env]
        if "STORE_API_URL" not in names:
            problems.append("C6 the dashboard must set STORE_API_URL: where it finds the API")
    for name, s in svc.items():
        env = (s or {}).get("environment", {})
        pairs = env.items() if isinstance(env, dict) else [tuple(str(e).split("=", 1)) + ("",) for e in env]
        for pair in pairs:
            key, value = pair[0], pair[1] if len(pair) > 1 else ""
            if SECRET_NAME.search(str(key)) and value not in (None, ""):
                problems.append(f"C7 no secret values in docker-compose.yml ({name}: {key}). Use env_file: .env")
    return problems


def all_problems() -> dict[str, list[str]]:
    def read(p):
        return p.read_text(encoding="utf-8") if p.exists() else ""
    try:
        compose = yaml.safe_load(read(COMPOSE)) if COMPOSE.exists() else None
    except yaml.YAMLError as e:
        compose = None
        return {"Dockerfile": dockerfile_problems(read(DOCKERFILE)), ".dockerignore": dockerignore_problems(read(IGNORE)),
                "docker-compose.yml": [f"C0 docker-compose.yml is not valid YAML: {str(e).splitlines()[0]}"]}
    return {"Dockerfile": dockerfile_problems(read(DOCKERFILE)),
            ".dockerignore": dockerignore_problems(read(IGNORE)),
            "docker-compose.yml": compose_problems(compose)}


def main() -> None:
    found = all_problems()
    total = sum(len(v) for v in found.values())
    for name, problems in found.items():
        print(f"{name}: {'ok' if not problems else str(len(problems)) + ' problem(s)'}")
        for p in problems:
            print(f"  {p}")
    print("Docker check: clean" if total == 0 else f"Docker check: {total} problem(s)")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
