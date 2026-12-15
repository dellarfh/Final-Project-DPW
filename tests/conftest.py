"""Data kecil buatan KHUSUS UNTUK TEST. Bukan dataset proyek."""
import pandas as pd
import pytest

from src.config import Paths


def make_rows() -> pd.DataFrame:
    rows = []
    for c in range(30):
        for order in range(1 + c % 5):
            rows.append({
                "Invoice": 500000 + c * 10 + order, "StockCode": f"{10000 + c % 7}",
                "Description": f"ITEM {c % 7}", "Quantity": 1 + c,
                "InvoiceDate": pd.Timestamp("2010-01-05") + pd.Timedelta(days=c * 9 + order),
                "Price": 1.5 + order, "Customer ID": 12000 + c, "Country": "United Kingdom",
            })
    return pd.DataFrame(rows)


@pytest.fixture
def paths(tmp_path, monkeypatch) -> Paths:
    monkeypatch.setenv("DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("REPORTS_DIR", str(tmp_path / "reports"))
    monkeypatch.delenv("ALERT_WEBHOOK_URL", raising=False)
    p = Paths(tmp_path / "data", tmp_path / "reports")
    p.source.mkdir(parents=True)
    return p


@pytest.fixture
def seeded(paths) -> Paths:
    from src.ingestion.ingest import standardize

    standardize(make_rows()).to_parquet(paths.source / "source.parquet", index=False)
    return paths