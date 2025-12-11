import json
import pandas as pd

from functions.load_data import load_real_estate_csv
from functions.wealth_score import rank_features, apply_wealth_score
from functions.description_features import add_description_features_to_df
from functions.clean_data import fill_missing_numeric, remove_outliers


def main():
    df = load_real_estate_csv("data_processing/data/properties.csv")

    # wealth score
    feature_stats, global_avg = rank_features(df, price_col="price", features_col="features", min_count=10)
    df = apply_wealth_score(df, "features", feature_stats)

    # location encoding
    location_mean_price = df.groupby("location")["price"].mean().to_dict()
    df["location_encoded"] = df["location"].map(location_mean_price).fillna(global_avg)

    # load precomputed image data
    img_df = pd.read_csv("data_processing/data/image_data.csv")

    # merge on reference
    df = df.merge(img_df, on="reference", how="left")

    df = add_description_features_to_df(df, base_dir="data_processing/data/descriptions")

    df = fill_missing_numeric(df)

    df = remove_outliers(df)

    # keep final columns
    df = df[
        [
            "reference",
            "location_encoded",
            "wealth_score",
            "white_ratio",
            #"beige_ratio",
            #"brown_ratio", 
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
            "price",
        ]
    ]

    df.to_csv("data_processing/data/train_processed.csv", index=False)

    preprocessing_config = {
        "feature_stats": feature_stats,
        "location_mean_price": location_mean_price,
        "global_avg_price": global_avg,
    }

    with open("data_processing/data/preprocessing.json", "w") as f:
        json.dump(preprocessing_config, f, indent=2)

if __name__ == "__main__":
    main()
