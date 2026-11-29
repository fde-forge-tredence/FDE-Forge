# c5_pipeline.py  (empty: write it from the spec, reuse StoreDay.from_row from store_days.py)
from dataclasses import dataclass
from pathlib import Path


class PipelineError(RuntimeError):
    """Too many bad rows: stop the run."""


@dataclass(frozen=True)
class PipelineResult:
    rows_in: int
    rows_ok: int
    rows_rejected: int


def run_pipeline(in_path: Path, out_path: Path, rejects_path: Path,
                 max_reject_pct: float = 5.0) -> PipelineResult:
    raise NotImplementedError


def main(argv: list[str] | None = None) -> int:
    raise NotImplementedError
