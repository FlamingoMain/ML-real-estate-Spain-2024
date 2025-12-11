import pandas as pd
import re

def load_real_estate_csv(path):

    # Assign correct column names
    col_names = [
        "reference",
        "location",
        "price",
        "title",
        "bedrooms",
        "bathrooms",
        "indoor_area_sqm",
        "outdoor_area_sqm",
        "features"
    ]

    # Load CSV without header
    df = pd.read_csv(path, header=None, names=col_names)


    # "€1,295,000.00" -> "1295000"
    df["price"] = (
        df["price"]
        .astype(str)
        .apply(lambda s: int("".join(re.findall(r"\d+", s))) if re.findall(r"\d+", s) else None)
    )

    return df
