"""Lokasi folder dan konstanta pipeline."""
import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATASET_URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"


@dataclass(frozen=True)
class Paths:
    data: Path
    reports: Path

    @property
    def source(self): return self.data / "source"
    @property
    def raw(self): return self.data / "raw"
    @property
    def valid(self): return self.data / "valid"
    @property
    def quarantine(self): return self.data / "quarantine"
    @property
    def state(self): return self.data / "state"
    @property
    def logs(self): return self.data / "logs"
    @property
    def db(self): return self.data / "warehouse.duckdb"


def get_paths() -> Paths:
    return Paths(
        data=Path(os.getenv("DATA_DIR", ROOT / "data")),
        reports=Path(os.getenv("REPORTS_DIR", ROOT / "reports")),
    )