"""Bangun Star Schema di DuckDB."""
import duckdb

from src.config import ROOT, Paths


def build_star_schema(paths: Paths) -> dict:
    valid_glob = (paths.valid / "month=*" / "data.parquet").as_posix().replace("'", "''")
    sql = (ROOT / "sql" / "star_schema.sql").read_text(encoding="utf-8")
    with duckdb.connect(str(paths.db)) as con:
        con.execute(sql.replace("{valid_glob}", valid_glob))
        rows = con.execute("SELECT count(*) FROM fact_sales").fetchone()[0]
        expected = con.execute("SELECT count(*) FROM stg").fetchone()[0]
    if rows != expected:
        raise ValueError(f"Baris fact_sales ({rows}) tidak sama dengan data valid ({expected})")
    return {"rows": rows} 