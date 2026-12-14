"""Ingestion: unduh dataset (retry + backoff), lalu muat per bulan dengan watermark.

Dataset aslinya statis. Pemuatan per bulan adalah SIMULASI data yang datang bertahap.
"""
import json
import logging
import shutil
import time
import zipfile
from pathlib import Path

import pandas as pd
import requests

from src.config import DATASET_URL, Paths

log = logging.getLogger("pipeline")

# Nama kolom pada file asli maupun nama pada halaman UCI
RENAME = {
    "Invoice": "invoice_no", "InvoiceNo": "invoice_no",
    "StockCode": "stock_code", "Description": "description",
    "Quantity": "quantity", "InvoiceDate": "invoice_date",
    "Price": "unit_price", "UnitPrice": "unit_price",
    "Customer ID": "customer_id", "CustomerID": "customer_id",
    "Country": "country",
}
COLUMNS = list(dict.fromkeys(RENAME.values()))


def download(url: str, target: Path, retries: int = 4, backoff: float = 2.0) -> Path:
    if target.exists():
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".part")
    for attempt in range(1, retries + 1):
        try:
            with requests.get(url, stream=True, timeout=(10, 120)) as r:
                r.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
            tmp.replace(target)
            return target
        except requests.RequestException as exc:
            if attempt == retries:
                raise
            wait = backoff ** attempt
            log.warning("Unduhan gagal (%s), coba lagi dalam %.0f detik", exc, wait)
            time.sleep(wait)


def standardize(df: pd.DataFrame) -> pd.DataFrame:
    df = df.rename(columns=RENAME)
    missing = set(COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Kolom wajib tidak ada: {sorted(missing)}")
    df = df[COLUMNS].copy()

    def as_text(value):
        if pd.isna(value):
            return None
        if isinstance(value, float) and value.is_integer():
            value = int(value)  # Excel membaca 536365 sebagai 536365.0
        return str(value).strip()

    for col in ["invoice_no", "stock_code", "description", "country"]:
        df[col] = df[col].map(as_text).astype("string")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df["customer_id"] = pd.to_numeric(df["customer_id"], errors="coerce").astype("Int64")
    df["invoice_date"] = pd.to_datetime(df["invoice_date"], errors="coerce")
    return df


def load_source(paths: Paths) -> pd.DataFrame:
    """Baca Excel sekali saja, simpan cache Parquet."""
    cache = paths.source / "source.parquet"
    if cache.exists():
        return pd.read_parquet(cache)
    xlsx = paths.source / "online_retail_II.xlsx"
    if not xlsx.exists():
        archive = download(DATASET_URL, paths.source / "online_retail_II.zip")
        with zipfile.ZipFile(archive) as z:
            z.extract("online_retail_II.xlsx", paths.source)
    sheets = pd.read_excel(xlsx, sheet_name=None, engine="calamine")
    df = standardize(pd.concat(sheets.values(), ignore_index=True))
    df.to_parquet(cache, index=False)
    return df


def ingest(paths: Paths, until: str | None = None, reset: bool = False) -> dict:
    """Muat bulan setelah watermark sampai `until` (format YYYY-MM, kosong = semua)."""
    state_file = paths.state / "watermark.json"
    if reset:
        for folder in (paths.raw, paths.valid, paths.quarantine, paths.state):
            shutil.rmtree(folder, ignore_errors=True)
    last = json.loads(state_file.read_text())["last_month"] if state_file.exists() else ""

    df = load_source(paths)
    month = df["invoice_date"].dt.strftime("%Y-%m").fillna("unknown")
    new = sorted(m for m in month.unique() if m != "unknown" and m > last
                 and (not until or m <= until))
    if not last and (month == "unknown").any():
        new.append("unknown")  # tetap disimpan agar bisa dikarantina

    rows = 0
    for m in new:
        part = paths.raw / f"month={m}"
        part.mkdir(parents=True, exist_ok=True)
        batch = df[month == m]
        batch.to_parquet(part / "data.parquet", index=False)  # menimpa = idempotent
        rows += len(batch)

    loaded = [m for m in new if m != "unknown"]
    if loaded:
        paths.state.mkdir(parents=True, exist_ok=True)
        state_file.write_text(json.dumps({"last_month": max(loaded)}))
    return {"new_months": len(loaded), "rows": rows,
            "watermark": max(loaded) if loaded else last}