import pandas as pd
import unicodedata

def fill_missing_numeric(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # fill all numeric columns with median
    for col in df.select_dtypes(include=["float64", "int64"]).columns:
        df[col] = df[col].fillna(df[col].median())

    return df

def remove_outliers(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["bedrooms"] = df["bedrooms"].clip(0, 20)
    df["bathrooms"] = df["bathrooms"].clip(0, 20)
    df["indoor_area_sqm"] = df["indoor_area_sqm"].clip(0, 2000)
    df["outdoor_area_sqm"] = df["outdoor_area_sqm"].clip(0, 50000)

    # remove price outliers based on z-score
    price_mean = df["price"].mean()
    price_std = df["price"].std()
    z_scores = (df["price"] - price_mean) / price_std

    df = df[z_scores.abs() < 3]

    return df

def change_location_letters(df: pd.DataFrame, column: str = "location") -> pd.DataFrame:
    """
    Ensure all location names are in English letters only.
    Example: í → i, č → c, š → s, ą → a
    """
    df = df.copy()

    def normalize(text):
        if pd.isna(text):
            return text
        return (
            unicodedata
            .normalize("NFKD", str(text))
            .encode("ascii", "ignore")
            .decode("ascii")
        )

    df[column] = df[column].apply(normalize)
    return df
