"""Titik masuk tunggal. Contoh: python -m src.cli all"""
import argparse
import logging

from src.analytics.segment import run_analysis
from src.config import get_paths
from src.ingestion.ingest import ingest, load_source
from src.modeling.build import build_star_schema
from src.monitoring.monitor import monitored
from src.validation.run import run_validation


def main(argv=None) -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Pipeline Online Retail II")
    parser.add_argument("step", choices=["ingest", "validate", "model", "analyze", "all",
                                         "sample"])
    parser.add_argument("--until", default="", help="muat sampai bulan YYYY-MM")
    parser.add_argument("--reset", action="store_true", help="hapus watermark dan hasil muat")
    parser.add_argument("--min-valid-ratio", type=float, default=0.5)
    args = parser.parse_args(argv)
    paths = get_paths()

    if args.step == "sample":
        out = paths.data / "sample" / "sample.csv"
        out.parent.mkdir(parents=True, exist_ok=True)
        df = load_source(paths)
        df.sample(min(1000, len(df)), random_state=42).to_csv(out, index=False)
        print(f"Sampel ditulis ke {out}")
        return

    steps = {
        "ingest": lambda: ingest(paths, args.until or None, args.reset),
        "validate": lambda: run_validation(paths, args.min_valid_ratio),
        "model": lambda: build_star_schema(paths),
        "analyze": lambda: run_analysis(paths),
    }
    for name in steps if args.step == "all" else [args.step]:
        with monitored(name) as info:
            info.update(steps[name]())
        logging.info("%s selesai: %s", name, info)


if __name__ == "__main__":
    main()