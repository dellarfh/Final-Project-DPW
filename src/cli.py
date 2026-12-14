"""Titik masuk pipeline. Contoh: python -m src.cli ingest"""
import argparse
import logging

from src.config import get_paths
from src.ingestion.ingest import ingest, load_source


def main(argv=None) -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Pipeline Online Retail II")
    parser.add_argument("step", choices=["ingest", "sample"])
    parser.add_argument("--until", default="", help="muat sampai bulan YYYY-MM")
    parser.add_argument("--reset", action="store_true", help="hapus watermark dan hasil muat")
    args = parser.parse_args(argv)
    paths = get_paths()

    if args.step == "sample":
        out = paths.data / "sample" / "sample.csv"
        out.parent.mkdir(parents=True, exist_ok=True)
        df = load_source(paths)
        df.sample(min(1000, len(df)), random_state=42).to_csv(out, index=False)
        logging.info("Sampel ditulis ke %s", out)
        return

    info = ingest(paths, args.until or None, args.reset)
    logging.info("ingest selesai: %s", info)


if __name__ == "__main__":
    main()