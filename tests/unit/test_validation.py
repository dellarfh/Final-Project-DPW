import pandas as pd
import pytest

from src.ingestion.ingest import standardize
from src.validation.contract import validate

GOOD = {"Invoice": 536365, "StockCode": "85123A", "Description": "X", "Quantity": 6,
        "InvoiceDate": "2010-12-01 08:26", "Price": 2.55, "Customer ID": 17850.0,
        "Country": "United Kingdom"}


def check(**changes):
    return validate(standardize(pd.DataFrame([{**GOOD, **changes}])))


def test_good_row_passes():
    valid, bad = check()
    assert len(valid) == 1 and bad.empty


@pytest.mark.parametrize("changes, reason", [
    ({"Invoice": "C536365"}, "cancelled_invoice"),
    ({"Invoice": "A563185"}, "invalid_invoice_no"),
    ({"StockCode": "POST"}, "non_product_code"),
    ({"Quantity": -1}, "non_positive_quantity"),
    ({"Price": 0}, "non_positive_price"),
    ({"Customer ID": None}, "missing_customer_id"),
    ({"InvoiceDate": None}, "missing_invoice_date"),
])
def test_bad_row_is_quarantined_with_reason(changes, reason):
    valid, bad = check(**changes)
    assert valid.empty
    assert reason in bad["reasons"].iloc[0].split(";")


def test_duplicate_keeps_one():
    valid, bad = validate(standardize(pd.DataFrame([GOOD, GOOD])))
    assert len(valid) == 1 and bad["reasons"].tolist() == ["duplicate_row"]