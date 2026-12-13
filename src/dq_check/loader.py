from pathlib import Path

import pandas as pd


def load_csv(path: str) -> pd.DataFrame:
    """Load a CSV file as strings so type problems can be detected later."""
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    return pd.read_csv(file_path, dtype=str, keep_default_na=True)