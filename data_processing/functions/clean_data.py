import pandas as pd

NUM_COLS = [
    "bedrooms",
    "bathrooms",
    "indoor_area_sqm",
    "outdoor_area_sqm",
]

def fill_missing_numeric(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    for col in NUM_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    return df

def remove_outliers(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["bedrooms"] = df["bedrooms"].clip(0, 20)
    df["bathrooms"] = df["bathrooms"].clip(0, 20)
    df["indoor_area_sqm"] = df["indoor_area_sqm"].clip(0, 2000)
    df["outdoor_area_sqm"] = df["outdoor_area_sqm"].clip(0, 50000)

    return df