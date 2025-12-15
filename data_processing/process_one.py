import json
import pandas as pd

#rom functions.efficientnet_process_one import get_efficientnet_features
#from functions.description_features import extract_description_features
#from functions.clean_data import fill_missing_numeric, remove_outliers
#from functions.title_encoding import extract_type


from data_processing.functions.efficientnet_process_one import get_efficientnet_features
from data_processing.functions.description_features import extract_description_features
from data_processing.functions.clean_data import fill_missing_numeric
from data_processing.functions.title_encoding import extract_type

COLUMNS = [
    "reference",
    "location",
    "title",
    "type",
    "bedrooms",
    "bathrooms",
    "indoor_area_sqm",
    "outdoor_area_sqm",
    "features",
    "description",
]


def _normalize_row_dict(row_data: dict) -> dict:
    """Ensure all expected columns exist in the row dict."""
    return {col: row_data.get(col, "") for col in COLUMNS}


def process_row(
    row_data: dict,
    config: dict,
    image_folder: str = None,
    delimiter: str = "|",
):
    """
    Process a single property row coming from structured JSON/dict input.

    row_data should contain keys in COLUMNS.
    """
    row = row_data
    df = pd.DataFrame([row], columns=COLUMNS)

    # numeric conversions
    for col in ("bedrooms", "bathrooms", "indoor_area_sqm", "outdoor_area_sqm"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # wealth score
    from data_processing.functions.wealth_score import transform_single_property

    feature_stats = config["feature_stats"]

    df["wealth_score"] = df["features"].apply(
        lambda s: transform_single_property(s, feature_stats, delimiter)
    )

    # location encoding
    loc_means = config["location_mean_price"]
    global_avg = config["global_avg_price"]

    #check if location exists in loc_means, else use global_avg
    df["location_encoded"] = df["location"].apply(lambda loc: loc_means.get(loc, global_avg))

    # type encoding
    type_means = config["type_mean_price"]
    df["type"] = df["type"].fillna(df["title"].apply(extract_type))
    df["type_encoded"] = df["type"].apply(lambda t: type_means.get(t, global_avg))

    # image features (EfficientNet + PCA)
    if image_folder is not None:
        feats = get_efficientnet_features(image_folder)
    else:
        # No images, use zeros for all PCA components
        feats = {f"img_pca_{i}": 0.0 for i in range(1, 11)}

    for i in range(1, 11):
        df[f"img_pca_{i}"] = feats[f"img_pca_{i}"]

    # description features: prefer in-memory text
    if "description" in row and row["description"] != "":
        desc = extract_description_features(row["description"])
    else:
        desc = {"description_length_words": 0, "special_char_count": 0}

    df["description_length_words"] = desc["description_length_words"]
    df["special_char_count"] = desc["special_char_count"]

    # clean missing numeric
    df = fill_missing_numeric(df)

    # final output order (matching create_train_data.py structure)
    df = df[
        [
            "location_encoded",
            "type_encoded",
            "wealth_score",
            "img_pca_1",
            "img_pca_2",
            "img_pca_3",
            "img_pca_4",
            "img_pca_5",
            "img_pca_6",
            "img_pca_7",
            "img_pca_8",
            "img_pca_9",
            "img_pca_10",
            "description_length_words",
            "special_char_count",
            "bedrooms",
            "bathrooms",
            "indoor_area_sqm",
            "outdoor_area_sqm",
        ]
    ]

    return df


def process_object_json(
    object_json: str,
    config: dict,
    image_folder: str = None,
    delimiter: str = "|",
):
    row = json.loads(object_json)

    return process_row(
        row,
        config,
        image_folder=image_folder,
        delimiter=delimiter,
    )


if __name__ == "__main__":
    example = json.dumps({
        "reference": "R126116",
        "location": "Antequera, Costa del Sol",
        "title": "3 Bedroom Apartment",
        "type": "Apartment",
        "bedrooms": 3,
        "bathrooms": 2,
        "indoor_area_sqm": 120,
        "outdoor_area_sqm": None,
        "features": "Close to Shops|Electricity Utilities|Close to Town",
        "description": "A beautiful apartment in the heart of Antequera."
    })

    with open("data_processing/data/preprocessing.json", "r") as f:
        config = json.load(f)

    out = process_object_json(
        example,
        config,
        image_folder="data_processing/data/images/R19940",
    )

    print(out.to_dict(orient="records"))
