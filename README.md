# Pipeline Data End-to-End: Segmentasi Pelanggan Retail Online

## Masalah
Bagaimana mengelompokkan pelanggan toko online berdasarkan perilaku belanja agar strategi
pemasarannya bisa dibedakan?

## Dataset
[Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), Daqing Chen,
UCI, lisensi CC BY 4.0, periode 01/12/2009 - 09/12/2011. Skema: [kamus data](docs/data_dictionary.md).
Sampel: `data/sample/sample.csv`.

## Arsitektur
Lihat [diagram arsitektur dan data flow](docs/architecture.md).

## Teknologi
Python 3.11, Pandas, Parquet, DuckDB, scikit-learn, Apache Airflow 2.10.5, pytest, ruff,
GitHub Actions, Docker Compose.

## Instalasi
    py -3.11 -m venv .venv
    .venv\Scripts\python -m pip install -r requirements-dev.txt

## Menjalankan
Tanpa Airflow:

    .venv\Scripts\python -m src.cli all
    .venv\Scripts\python -m pytest -v

Dengan Airflow: `docker compose up --build`, buka http://localhost:8080 (user `admin`),
lalu jalankan DAG `retail_segmentation_pipeline` (manual atau terjadwal harian).

## Hasil
- 1.067.371 baris: 776.577 valid (72,76%), 290.794 dikarantina
- 5.852 pelanggan dalam 4 segmen; segmen terbaik (20,4%) menyumbang 73,5% pendapatan

![Segmen pelanggan](reports/figures/segments.png)

Selengkapnya: [laporan akhir](reports/final_report.md) · [deployment](docs/deployment.md)