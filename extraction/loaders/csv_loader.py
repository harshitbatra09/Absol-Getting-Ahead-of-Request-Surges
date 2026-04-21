from pathlib import Path

import pandas as pd


def load_csv(path: Path, encoding: str = "utf-8") -> pd.DataFrame:
    for enc in [encoding, "latin-1", "cp1252"]:
        try:
            df = pd.read_csv(path, encoding=enc, low_memory=False)
            return df
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Could not decode {path} with any known encoding")
