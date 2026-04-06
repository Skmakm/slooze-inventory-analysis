from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"

ABC_THRESHOLDS = {
    "A": 0.7,
    "B": 0.9,
    "C": 1.0
}

SERVICE_LEVEL_Z = {
    0.90: 1.28,
    0.95: 1.65,
    0.99: 2.33
}

CSV_FILES = [
    "SalesFINAL12312016.csv",
    "PurchasesFINAL12312016.csv",
    "BegInvFINAL12312016.csv",
    "EndInvFINAL12312016.csv",
    "InvoicePurchases12312016.csv",
    "2017PurchasePricesDec.csv",
]

DATE_COLUMNS = {
    "SalesFINAL12312016.csv": ["SalesDate"],
    "PurchasesFINAL12312016.csv": ["PODate", "ReceivingDate"],
    "BegInvFINAL12312016.csv": ["startDate"],
    "EndInvFINAL12312016.csv": ["endDate"],
    "InvoicePurchases12312016.csv": ["InvoiceDate", "PODate", "PayDate"],
    "2017PurchasePricesDec.csv": [],
}
