import pytest
import requests

from src.ingestion import ingest as mod


def raw_rows(paths):
    import pandas as pd
    return sum(len(pd.read_parquet(f)) for f in paths.raw.glob("month=*/data.parquet"))


def test_incremental_and_rerun_has_no_duplicates(seeded):
    first = mod.ingest(seeded, until="2010-03")
    assert first["watermark"] == "2010-03"
    second = mod.ingest(seeded)
    assert second["new_months"] > 0
    total = raw_rows(seeded)
    assert first["rows"] + second["rows"] == total
    assert mod.ingest(seeded)["rows"] == 0
    assert raw_rows(seeded) == total


def test_download_retries_then_fails(tmp_path, monkeypatch):
    calls = []

    def fake_get(*args, **kwargs):
        calls.append(1)
        raise requests.ConnectionError("putus")

    monkeypatch.setattr(mod.requests, "get", fake_get)
    monkeypatch.setattr(mod.time, "sleep", lambda s: None)
    with pytest.raises(requests.ConnectionError):
        mod.download("http://x", tmp_path / "a.zip", retries=3)
    assert len(calls) == 3