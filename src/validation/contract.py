"""Kontrak data. Setiap aturan mengembalikan True untuk baris yang MELANGGAR."""
import pandas as pd

# Aturan ini dibaca bersama docs/data_dictionary.md
RULES = {
    "missing_invoice_date": lambda d: d["invoice_date"].isna(),
    "cancelled_invoice": lambda d: d["invoice_no"].str.startswith("C").fillna(False),
    "invalid_invoice_no": lambda d: ~d["invoice_no"].str.fullmatch(r"C?\d{6}").fillna(False),
    "non_product_code": lambda d: ~d["stock_code"].str.fullmatch(r"\d{5}[A-Za-z]*").fillna(False),
    "non_positive_quantity": lambda d: ~(d["quantity"] > 0),
    "non_positive_price": lambda d: ~(d["unit_price"] > 0),
    "missing_customer_id": lambda d: d["customer_id"].isna(),
    "missing_country": lambda d: d["country"].isna(),
    "duplicate_row": lambda d: d.duplicated(keep="first"),
}


def validate(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Pisahkan data menjadi (valid, karantina beserta alasannya)."""
    flags = pd.DataFrame(
        {name: rule(df).to_numpy(dtype=bool, na_value=True) for name, rule in RULES.items()},
        index=df.index,
    )
    bad = flags.any(axis=1)
    quarantine = df[bad].copy()
    quarantine["reasons"] = [
        ";".join(flags.columns[row]) for row in flags[bad].to_numpy()
    ]
    return df[~bad].copy(), quarantine