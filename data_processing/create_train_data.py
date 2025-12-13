import json
import pandas as pd

from functions.load_data import load_real_estate_csv
from functions.wealth_score import rank_features, apply_wealth_score
from functions.clean_data import change_location_letters, fill_missing_numeric, remove_outliers
from functions.title_encoding import add_types_to_df, encode_types_by_price


def main():
    df = load_real_estate_csv("data_processing/data/properties.csv")

    df = change_location_letters(df)

    df = remove_outliers(df)

    # write unique locations to txt file
    unique_locations = df["location"].dropna().unique().tolist()
    with open("data_processing/data/locations.txt", "w") as f:
        f.write("\n".join(unique_locations))

    unique_features = df["features"].dropna().unique().tolist()
    with open("data_processing/data/features.txt", "w") as f:
        f.write("\n".join(unique_features))

    # wealth score
    feature_stats, global_avg = rank_features(df, price_col="price", features_col="features", min_count=10)
    df = apply_wealth_score(df, "features", feature_stats)

    # location encoding
    location_mean_price = df.groupby("location")["price"].mean().to_dict()
    df["location_encoded"] = df["location"].map(location_mean_price).fillna(global_avg)

    # property type encoding
    df = add_types_to_df(df)
    unique_types = df["type"].dropna().unique().tolist()
    with open("data_processing/data/types.txt", "w") as f:
        f.write("\n".join(unique_types))
    df, type_mean_price, _ = encode_types_by_price(df)

    # load precomputed image data
    img_df = pd.read_csv("data_processing/data/image_pca.csv")

    # merge on reference
    df = df.merge(img_df, on="reference", how="left")

    desc_df = pd.read_csv("data_processing/data/description_features.csv")

    df = df.merge(desc_df, on="reference", how="left")

    df = fill_missing_numeric(df)

    

    # keep final columns
    df = df[
        [
            "reference",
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
            "price",
        ]
    ]

    df.to_csv("data_processing/data/train_processed.csv", index=False)

    preprocessing_config = {
        "feature_stats": feature_stats,
        "location_mean_price": location_mean_price,
        "global_avg_price": global_avg,
        "type_mean_price": type_mean_price,
    }

    with open("data_processing/data/preprocessing.json", "w") as f:
        json.dump(preprocessing_config, f, indent=2)

if __name__ == "__main__":
    main()
