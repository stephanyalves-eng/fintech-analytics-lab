"""Committed snapshot of the P2 artifacts the dashboard reads (derived from synthetic data).

Hosted runs read this snapshot instead of running the pipeline on a shared CPU. CI regenerates
the artifacts and `--check` fails if the snapshot drifts from them.

    python -m fintech_lab.p2_forecasting.snapshot          # refresh from data/p2
    python -m fintech_lab.p2_forecasting.snapshot --check  # compare data/p2 with the snapshot
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

import pandas as pd

from fintech_lab.p2_forecasting.config import DEFAULT_OUT, P2_ROOT
from fintech_lab.p2_forecasting.pipeline import ARTIFACTS

SNAPSHOT_DIR = P2_ROOT / "snapshot"
FILES = tuple(sorted({*ARTIFACTS, "manifest.json", "fct_daily_segment.parquet",
                      "fct_daily_merchant.parquet"}))


def write(src: Path = DEFAULT_OUT, dst: Path = SNAPSHOT_DIR) -> None:
    for f in FILES:
        (dst / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / f, dst / f)


def check(src: Path = DEFAULT_OUT, dst: Path = SNAPSHOT_DIR) -> list[str]:
    """Return the files whose content differs (floats compared with rtol 1e-6 across OSes)."""
    bad = []
    for f in FILES:
        a, b = src / f, dst / f
        if not b.exists():
            bad.append(f"{f}: missing from snapshot")
            continue
        try:
            if f.endswith(".json"):
                assert json.loads(a.read_text("utf-8")) == json.loads(b.read_text("utf-8"))
            else:
                pd.testing.assert_frame_equal(pd.read_parquet(a), pd.read_parquet(b),
                                              check_exact=False, rtol=1e-6)
        except AssertionError as e:
            bad.append(f"{f}: {str(e).splitlines()[0][:160]}")
    return bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="p2-snapshot", description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    if a.check:
        bad = check()
        print("\n".join(bad) if bad else f"snapshot matches pipeline output ({len(FILES)} files)")
        return 1 if bad else 0
    write()
    print(f"wrote {len(FILES)} files to {SNAPSHOT_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
