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


def test_model_outputs_are_compared_only_on_the_os_that_built_the_snapshot(tmp_path):
    import json
    import shutil

    import pandas as pd

    src, dst = tmp_path / "out", tmp_path / "snap"
    shutil.copytree(SNAPSHOT_DIR, src)
    shutil.copytree(SNAPSHOT_DIR, dst)
    f = src / "backtest" / "fct_backtest_forecast.parquet"
    df = pd.read_parquet(f)
    df["yhat"] = df["yhat"] * 1.03  # the size of the Windows vs Linux gap seen in CI
    df.to_parquet(f)
    man = dst / "manifest.json"
    m = json.loads(man.read_text("utf-8"))
    m["environment"] = {"platform": "OtherOS-1.0"}
    man.write_text(json.dumps(m), encoding="utf-8")
    assert check(src, dst) == []  # built elsewhere: model outputs skipped, marts still compared
    m["environment"] = json.loads((SNAPSHOT_DIR / "manifest.json").read_text("utf-8"))[
        "environment"]
    man.write_text(json.dumps(m), encoding="utf-8")
    bad = check(src, dst)  # this OS built it: the gap is reported
    assert len(bad) == 1
    assert bad[0].startswith("backtest/fct_backtest_forecast.parquet: column yhat")
