"""Committed snapshot of the P2 artifacts the dashboard reads (derived from synthetic data).

Hosted runs read this snapshot instead of running the pipeline on a shared CPU. CI regenerates
the artifacts and `--check` fails if the snapshot drifts from them.

The snapshot is built on Linux, like CI and the hosted app: CI uploads it as the
`p2-snapshot-linux` artifact of each run. Mart tables are exact aggregations and match on any OS;
model outputs (ETS/SARIMA fits under backtest/) depend on the platform's BLAS and optimizer, so
they are compared only on the OS that built the snapshot and skipped elsewhere.

    python -m fintech_lab.p2_forecasting.snapshot              # refresh from data/p2
    python -m fintech_lab.p2_forecasting.snapshot --dst DIR    # write to DIR instead
    python -m fintech_lab.p2_forecasting.snapshot --check      # compare data/p2 with it
"""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import sys
from pathlib import Path

import pandas as pd

from fintech_lab.p2_forecasting.config import DEFAULT_OUT, P2_ROOT
from fintech_lab.p2_forecasting.pipeline import ARTIFACTS

SNAPSHOT_DIR = P2_ROOT / "snapshot"
# describes the machine that built the files (OS, Python and library versions), not the data
MACHINE_KEYS = ("environment",)
RTOL = 1e-6
MODEL_PREFIX = "backtest/"
# wall-clock time of each fit: a property of the machine, not of the model output
TIMING_COLUMNS = ("sec_per_fit",)
FILES = tuple(sorted({*ARTIFACTS, "manifest.json", "fct_daily_segment.parquet",
                      "fct_daily_merchant.parquet"}))


def write(src: Path = DEFAULT_OUT, dst: Path = SNAPSHOT_DIR) -> None:
    for f in FILES:
        (dst / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / f, dst / f)


def _assert_frames_close(a: pd.DataFrame, b: pd.DataFrame, rtol: float) -> None:
    """Same columns, rows and non-float values; floats within rtol (message gives the gap)."""
    a, b = (x.drop(columns=[c for c in TIMING_COLUMNS if c in x]) for x in (a, b))
    assert list(a.columns) == list(b.columns), "columns differ"
    assert len(a) == len(b), f"row count {len(a)} vs {len(b)}"
    for col in a.columns:
        x, y = a[col], b[col]
        if pd.api.types.is_float_dtype(x) and pd.api.types.is_float_dtype(y):
            assert x.isna().equals(y.isna()), f"column {col}: missing values differ"
            num = (x - y).abs()
            den = y.abs().where(y.abs() > 1e-9, 1.0)
            worst = float((num / den).max()) if num.notna().any() else 0.0
            assert worst <= rtol, f"column {col}: max relative difference {worst:.2e} > {rtol:.0e}"
        else:
            assert x.equals(y), f"column {col}: values differ"


def built_on(dst: Path = SNAPSHOT_DIR) -> str:
    """OS that built the snapshot ('Linux', 'Windows', ...), from its manifest."""
    env = json.loads((dst / "manifest.json").read_text("utf-8")).get("environment", {})
    return str(env.get("platform", "")).split("-")[0]


def models_comparable(dst: Path = SNAPSHOT_DIR) -> bool:
    return built_on(dst) == platform.system()


def check(src: Path = DEFAULT_OUT, dst: Path = SNAPSHOT_DIR) -> list[str]:
    """Return the files whose content differs (floats within rtol 1e-6). Model outputs are
    compared only when this OS built the snapshot (see the module docstring)."""
    bad = []
    skip_models = not models_comparable(dst)
    for f in FILES:
        if skip_models and f.startswith(MODEL_PREFIX):
            continue
        a, b = src / f, dst / f
        if not b.exists():
            bad.append(f"{f}: missing from snapshot")
            continue
        try:
            if f.endswith(".json"):
                ja, jb = (json.loads(x.read_text("utf-8")) for x in (a, b))
                diff = sorted(k for k in ja.keys() | jb.keys()
                              if k not in MACHINE_KEYS and ja.get(k) != jb.get(k))
                assert not diff, f"keys differ: {', '.join(diff)}"
            else:
                _assert_frames_close(pd.read_parquet(a), pd.read_parquet(b), RTOL)
        except AssertionError as e:
            msg = (str(e).splitlines() or ["content differs"])[0]
            bad.append(f"{f}: {msg[:160]}")
    return bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="p2-snapshot", description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dst", type=Path, default=SNAPSHOT_DIR)
    a = ap.parse_args(argv)
    if a.check:
        bad = check(dst=a.dst)
        print("\n".join(bad) if bad else f"snapshot matches pipeline output ({len(FILES)} files)")
        if not models_comparable(a.dst):
            print(f"model outputs ({MODEL_PREFIX}) not compared: snapshot built on "
                  f"{built_on(a.dst) or 'an unknown OS'}, this is {platform.system()}")
        return 1 if bad else 0
    write(dst=a.dst)
    print(f"wrote {len(FILES)} files to {a.dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
