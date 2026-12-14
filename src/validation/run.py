"""Validasi semua partisi mentah, tulis hasil valid, karantina, dan laporan kualitas."""
import json
import shutil
from collections import Counter

import pandas as pd

from src.config import Paths
from src.validation.contract import validate


def run_validation(paths: Paths, min_valid_ratio: float = 0.5) -> dict:
    files = sorted(paths.raw.glob("month=*/data.parquet"))
    if not files:
        raise FileNotFoundError("Belum ada data mentah. Jalankan ingestion dulu.")
    for folder in (paths.valid, paths.quarantine):
        shutil.rmtree(folder, ignore_errors=True)

    total = valid_total = 0
    reasons: Counter = Counter()
    for file in files:
        df = pd.read_parquet(file)
        valid, bad = validate(df)
        for frame, base in ((valid, paths.valid), (bad, paths.quarantine)):
            out = base / file.parent.name
            out.mkdir(parents=True, exist_ok=True)
            frame.to_parquet(out / "data.parquet", index=False)
        total += len(df)
        valid_total += len(valid)
        for text in bad["reasons"]:
            reasons.update(text.split(";"))

    report = {
        "total_rows": total,
        "valid_rows": valid_total,
        "quarantined_rows": total - valid_total,
        "valid_ratio": round(valid_total / total, 4) if total else 0.0,
        # satu baris bisa melanggar lebih dari satu aturan
        "violations_by_rule": dict(reasons.most_common()),
    }
    paths.reports.mkdir(parents=True, exist_ok=True)
    (paths.reports / "quality_report.json").write_text(json.dumps(report, indent=2))

    # Quality gate: hentikan pipeline bila data valid terlalu sedikit
    if report["valid_ratio"] < min_valid_ratio:
        raise ValueError(
            f"Quality gate gagal: rasio valid {report['valid_ratio']} < {min_valid_ratio}"
        )
    return {"rows": valid_total, "quarantined": total - valid_total}