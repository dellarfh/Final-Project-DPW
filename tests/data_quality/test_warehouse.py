"""Menjalankan pipeline penuh pada data test, lalu memeriksa kualitas warehouse."""
import duckdb
import pytest

from src.cli import main


def scalar(paths, sql):
    with duckdb.connect(str(paths.db)) as con:
        return con.execute(sql).fetchone()[0]


def test_star_schema_quality_and_idempotency(seeded):
    main(["all"])
    rows = scalar(seeded, "SELECT count(*) FROM fact_sales")
    assert rows > 0
    for dim, key in [("dim_date", "date_key"), ("dim_customer", "customer_key"),
                     ("dim_product", "product_key"), ("dim_country", "country_key")]:
        assert scalar(seeded, f"SELECT count(*) - count(DISTINCT {key}) FROM {dim}") == 0
        assert scalar(seeded, f"SELECT count(*) FROM fact_sales f ANTI JOIN {dim} d "
                              f"USING ({key})") == 0
    assert scalar(seeded, "SELECT count(*) FROM fact_sales "
                          "WHERE quantity <= 0 OR unit_price <= 0") == 0
    assert scalar(seeded, "SELECT count(*) FROM customer_segment") == 30
    main(["all"])
    assert scalar(seeded, "SELECT count(*) FROM fact_sales") == rows


def test_quality_gate_failure_writes_alert(seeded):
    main(["ingest"])
    with pytest.raises(ValueError, match="Quality gate"):
        main(["validate", "--min-valid-ratio", "1.01"])
    assert "Quality gate" in (seeded.logs / "alerts.log").read_text()