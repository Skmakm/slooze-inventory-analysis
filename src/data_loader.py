from pathlib import Path
import pandas as pd
from typing import Dict
from src.constants import CSV_FILES, DATE_COLUMNS, DATA_DIR

from typing import Optional
from typing import Dict, Union

DTYPE_OVERRIDES: Dict[str, Dict[str, str]] = {
    'PurchasesFINAL12312016.csv': {
        'Store': 'int16', 'Brand': 'int16', 'VendorNumber': 'int16',
        'Quantity': 'int32', 'PurchasePrice': 'float32', 'Dollars': 'float32'
    },
    'SalesFINAL12312016.csv': {
        'Store': 'int16', 'Brand': 'int16', 'VendorNo': 'int16',
        'SalesQuantity': 'int32', 'SalesPrice': 'float32', 'SalesDollars': 'float32'
    }
}


def load_data(*names: str, data_dir=DATA_DIR):
    data_dir = Path(data_dir)
    dataframes = {}
    name_map = {n: n if n.endswith('.csv') else n + '.csv' for n in names}
    for name in names:
        csv_file = name_map[name]
        file_path = data_dir / csv_file
        if not file_path.exists():
            raise FileNotFoundError(f"Data file not found: {file_path}")
        dtype_hints = DTYPE_OVERRIDES.get(csv_file, {})
        df = pd.read_csv(file_path, dtype=dtype_hints or None)
        date_cols = DATE_COLUMNS.get(csv_file, [])
        for col in date_cols:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")
        dataframes[csv_file.replace(".csv", "")] = df
    return dataframes


def load_all_data(data_dir=DATA_DIR):
    return load_data(*CSV_FILES, data_dir=data_dir)
