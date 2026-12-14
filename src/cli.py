"""Titik masuk pipeline. Contoh: python -m src.cli ingest"""
import argparse
import logging

from src.analytics.segment import run_analysis
from src.config import get_paths
from src.ingestion.ingest import ingest, load_source
from src.modeling.build import build_star_schema
from src.validation.run import run_validation


def main(argv=None) -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Pipeline Online Retail II")
    parser.add_argument("step", choices=["ingest", "validate", "model", "analyze", "sample"])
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
        logging.info("Sampel ditulis ke %s", out)
        return

    if args.step == "ingest":
        info = ingest(paths, args.until or None, args.reset)
    elif args.step == "validate":
        info = run_validation(paths, args.min_valid_ratio)
    elif args.step == "model":
        info = build_star_schema(paths)
    else:
        info = run_analysis(paths)
    logging.info("%s selesai: %s", args.step, info)


if __name__ == "__main__":
    main()