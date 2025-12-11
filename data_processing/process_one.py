import csv
import io
import json
import pandas as pd

from functions.image_features import get_image_features
from functions.description_features import get_description_features
from functions.clean_data import fill_missing_numeric, remove_outliers

COLUMNS = [
    "reference",
    "location",
    "title",
    "bedrooms",
    "bathrooms",
    "indoor_area_sqm",
    "outdoor_area_sqm",
    "features",
]


def process_row_csv( row_csv: str, config: dict, image_folder: str = None, 
                    description_folder: str = None, delimiter: str = "|"):

    # parse csv row
    reader = csv.reader(io.StringIO(row_csv))
    parsed = next(reader)
    if parsed is None:
        raise ValueError("empty row")

    if len(parsed) < len(COLUMNS):
        parsed += [""] * (len(COLUMNS) - len(parsed))

    row = {COLUMNS[i]: parsed[i] for i in range(len(COLUMNS))}
    df = pd.DataFrame([row], columns=COLUMNS)

    # numeric conversions
    for col in ("bedrooms", "bathrooms", "indoor_area_sqm", "outdoor_area_sqm"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # wealth score
    from functions.wealth_score import transform_single_property
    feature_stats = config["feature_stats"]

    df["wealth_score"] = df["features"].apply(
        lambda s: transform_single_property(s, feature_stats, delimiter)
    )

    # location encoding
    loc_means = config["location_mean_price"]
    global_avg = config["global_avg_price"]

    df["location_encoded"] = df["location"].apply(
        lambda loc: loc_means.get(loc, global_avg)
    )

    # image features
    if image_folder is not None:
        feats = get_image_features(image_folder)
    else:
        feats = {
            "white_ratio": 0,
            "blue_ratio": 0,
            "green_ratio": 0,
            "dark_ratio": 0,
            "mean_brightness": 0,
            "mean_saturation": 0,
        }

    df["white_ratio"] = feats["white_ratio"]
    df["blue_ratio"] = feats["blue_ratio"]
    df["green_ratio"] = feats["green_ratio"]
    df["dark_ratio"] = feats["dark_ratio"]
    df["mean_brightness"] = feats["mean_brightness"]
    df["mean_saturation"] = feats["mean_saturation"]

    # description features
    if description_folder is not None:
        desc = get_description_features(df["reference"].iloc[0], description_folder)
        df["description_length_words"] = desc["description_length_words"]
        df["special_char_count"] = desc["special_char_count"]
    else:
        df["description_length_words"] = 0
        df["special_char_count"] = 0

    # clean missing numeric
    df = fill_missing_numeric(df)

    # clip outliers
    df = remove_outliers(df)

    # final output order
    df = df[
        [
            "location_encoded",
            "wealth_score",
            "white_ratio",
            "blue_ratio",
            "green_ratio",
            "dark_ratio",
            "mean_brightness",
            "mean_saturation",
            "description_length_words",
            "special_char_count",
            "bedrooms",
            "bathrooms",
            "indoor_area_sqm",
            "outdoor_area_sqm",
        ]
    ]

    return df


if __name__ == "__main__":
    example = 'R126116,"Nueva Andalucía, Costa del Sol",3 Bedroom Apartment,3,2,120,NA,Close to Shops|Electricity Utilities|Close to Town'

    with open("data_processing/data/preprocessing.json", "r") as f:
        config = json.load(f)

    out = process_row_csv(
        example,
        config,
        image_folder="data_processing/data/images/R19940",
        description_folder="data_processing/data/descriptions"
    )

    print(out.to_dict(orient="records"))
