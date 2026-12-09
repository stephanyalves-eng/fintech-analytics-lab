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
