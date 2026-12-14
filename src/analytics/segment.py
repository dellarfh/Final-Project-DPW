"""RFM + K-Means. Semua angka diambil dari Star Schema hasil pipeline."""
import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.cluster import KMeans  # noqa: E402
from sklearn.metrics import silhouette_score  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

from src.config import Paths  # noqa: E402

FEATURES = ["recency", "frequency", "monetary"]

RFM_SQL = """
SELECT c.customer_id,
       date_diff('day', CAST(max(f.invoice_ts) AS DATE),
                 (SELECT CAST(max(invoice_ts) AS DATE) + 1 FROM fact_sales)) AS recency,
       count(DISTINCT f.invoice_no) AS frequency,
       round(sum(f.revenue), 2) AS monetary
FROM fact_sales f JOIN dim_customer c USING (customer_key)
GROUP BY c.customer_id
ORDER BY c.customer_id
"""


def cluster(rfm: pd.DataFrame, k_choice=range(3, 7)) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Kembalikan (rfm berlabel segmen, skor silhouette untuk k = 2..8)."""
    if len(rfm) < 10:
        raise ValueError("Pelanggan terlalu sedikit untuk segmentasi (minimal 10)")
    # log1p mengurangi pengaruh outlier; scaling menyamakan skala
    x = StandardScaler().fit_transform(np.log1p(rfm[FEATURES]))
    models, scores = {}, []
    for k in range(2, min(9, len(rfm))):
        model = KMeans(n_clusters=k, n_init=10, random_state=42).fit(x)
        score = silhouette_score(x, model.labels_, sample_size=min(5000, len(x)),
                                 random_state=42)
        models[k] = model
        scores.append({"k": k, "silhouette": round(float(score), 4)})
    scores = pd.DataFrame(scores)
    allowed = scores[scores["k"].isin(k_choice)]
    best = int(allowed.loc[allowed["silhouette"].idxmax(), "k"])
    labels = models[best].labels_

    # Peringkat: recency kecil, frequency & monetary besar = nilai lebih tinggi
    z = pd.DataFrame(x, columns=FEATURES)
    value = (-z["recency"] + z["frequency"] + z["monetary"]).groupby(labels).mean()
    rank = {label: i + 1 for i, label in enumerate(value.sort_values(ascending=False).index)}
    out = rfm.copy()
    out["segment"] = [rank[label] for label in labels]
    scores["dipilih"] = scores["k"] == best
    return out, scores


def run_analysis(paths: Paths) -> dict:
    figures = paths.reports / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(paths.db)) as con:
        rfm = con.execute(RFM_SQL).df()
        segments, scores = cluster(rfm)
        con.execute("CREATE OR REPLACE TABLE customer_segment AS SELECT * FROM segments")
        monthly = con.execute(
            "SELECT strftime(invoice_ts, '%Y-%m') AS month, sum(revenue) AS revenue "
            "FROM fact_sales GROUP BY 1 ORDER BY 1").df()
        countries = con.execute(
            "SELECT n.country_name, sum(f.revenue) AS revenue FROM fact_sales f "
            "JOIN dim_country n USING (country_key) GROUP BY 1 ORDER BY 2 DESC LIMIT 10").df()

    summary = segments.groupby("segment").agg(
        customers=("customer_id", "size"),
        recency_median=("recency", "median"),
        frequency_median=("frequency", "median"),
        monetary_median=("monetary", "median"),
        monetary_total=("monetary", "sum"),
    ).reset_index()
    summary["revenue_share_pct"] = (
        100 * summary["monetary_total"] / summary["monetary_total"].sum()).round(2)
    summary.to_csv(paths.reports / "segment_summary.csv", index=False)
    scores.to_csv(paths.reports / "silhouette_scores.csv", index=False)

    def save(name):
        plt.tight_layout()
        plt.savefig(figures / name, dpi=130)
        plt.close()

    plt.figure(figsize=(10, 4))
    plt.plot(monthly["month"], monthly["revenue"], marker="o")
    plt.xticks(rotation=60)
    plt.title("Pendapatan per bulan (data valid)")
    save("monthly_revenue.png")

    plt.figure(figsize=(8, 4))
    plt.barh(countries["country_name"][::-1], countries["revenue"][::-1])
    plt.xscale("log")
    plt.title("10 negara dengan pendapatan tertinggi (skala log)")
    save("top_countries.png")

    plt.figure(figsize=(7, 5))
    for seg, group in segments.groupby("segment"):
        plt.scatter(group["recency"], group["monetary"], s=8, alpha=0.5, label=f"Segmen {seg}")
    plt.yscale("log")
    plt.xlabel("Recency (hari)")
    plt.ylabel("Monetary (GBP, skala log)")
    plt.legend()
    plt.title("Segmen pelanggan")
    save("segments.png")
    return {"rows": len(segments), "k": int(scores.loc[scores["dipilih"], "k"].iloc[0])}