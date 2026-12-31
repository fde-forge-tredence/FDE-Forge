"""Day 24, Challenge A: acceptance tests for Dockerfile, .dockerignore and docker-compose.yml. Given: do not edit.

They read the files only. Docker is not needed to run them.
"""
from pathlib import Path

import yaml

from scripts.check_docker import compose_problems, dockerfile_problems, dockerignore_problems


def dockerfile_rules(*prefixes):
    text = Path("Dockerfile").read_text(encoding="utf-8")
    return [p for p in dockerfile_problems(text) if p.startswith(prefixes)]


def compose_rules(*prefixes):
    data = yaml.safe_load(Path("docker-compose.yml").read_text(encoding="utf-8"))
    return [p for p in compose_problems(data) if p.startswith(prefixes)]


def test_a1_build_stage():
    assert dockerfile_rules("D0", "D1 the first stage", "D2") == []


def test_a2_runtime_stage():
    assert dockerfile_rules("D0", "D1", "D3", "D4", "D5", "D6", "D7") == []


def test_a2_runtime_stage_builds_the_data():
    text = Path("Dockerfile").read_text(encoding="utf-8")
    assert "scripts.build_store" in text and "scripts.build_sql_db" in text


def test_a3_dockerignore():
    assert dockerignore_problems(Path(".dockerignore").read_text(encoding="utf-8")) == []


def test_a4_compose_api():
    assert [p for p in compose_rules("C0", "C1", "C2", "C3", "C7") if "dashboard" not in p] == []


def test_a5_compose_dashboard():
    assert compose_rules("C0", "C1", "C2", "C4", "C5", "C6", "C7") == []
