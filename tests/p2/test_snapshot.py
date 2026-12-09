import pytest

from fintech_lab.p2_forecasting.config import DEFAULT_OUT, P2_ROOT
from fintech_lab.p2_forecasting.dashboard_data import load_bundle
from fintech_lab.p2_forecasting.pipeline import artifacts_ready
from fintech_lab.p2_forecasting.snapshot import FILES, SNAPSHOT_DIR, check


def test_snapshot_is_complete_and_loads():
    assert all((SNAPSHOT_DIR / f).exists() for f in FILES)
    assert artifacts_ready(SNAPSHOT_DIR)
    b = load_bundle(str(SNAPSHOT_DIR), str(P2_ROOT / "configs"))
    assert len(b["total"]) > 0


@pytest.mark.skipif(not artifacts_ready(DEFAULT_OUT), reason="run the P2 pipeline first")
def test_snapshot_matches_pipeline_output():
    assert check() == []


def test_check_ignores_machine_metadata_but_not_data(tmp_path):
    import json
    import shutil

    src = tmp_path / "out"
    shutil.copytree(SNAPSHOT_DIR, src)
    man = src / "manifest.json"
    m = json.loads(man.read_text("utf-8"))
    m["environment"] = {"platform": "Linux", "python": "3.12.16"}  # a CI runner
    man.write_text(json.dumps(m), encoding="utf-8")
    assert check(src, SNAPSHOT_DIR) == []
    m["as_of"] = "2025-10-31"
    man.write_text(json.dumps(m), encoding="utf-8")
    assert check(src, SNAPSHOT_DIR) == ["manifest.json: keys differ: as_of"]


def test_model_outputs_are_compared_by_structure_and_marts_by_value(tmp_path):
    import shutil

    import pandas as pd

    src = tmp_path / "out"
    shutil.copytree(SNAPSHOT_DIR, src)
    f = src / "backtest" / "fct_backtest_forecast.parquet"
    df = pd.read_parquet(f)
    df["yhat"] = df["yhat"] * 1.04  # the size of the gap seen between two CI runners
    df.to_parquet(f)
    assert check(src, SNAPSHOT_DIR) == []  # fitted values are not compared

    df["model"] = df["model"].where(df.index > 0, "other")  # a structural change is
    df.to_parquet(f)
    assert check(src, SNAPSHOT_DIR) == [
        "backtest/fct_backtest_forecast.parquet: column model: values differ"]

    shutil.copyfile(SNAPSHOT_DIR / "backtest" / "fct_backtest_forecast.parquet", f)
    m = src / "fct_monthly.parquet"
    mart = pd.read_parquet(m)
    col = next(c for c in mart.columns if pd.api.types.is_float_dtype(mart[c]))
    mart[col] = mart[col] * (1 + 1e-4)  # marts are compared value by value
    mart.to_parquet(m)
    bad = check(src, SNAPSHOT_DIR)
    assert len(bad) == 1 and bad[0].startswith(f"fct_monthly.parquet: column {col}")
