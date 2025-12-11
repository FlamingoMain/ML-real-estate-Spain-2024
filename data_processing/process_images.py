from functions.load_data import load_real_estate_csv
from functions.image_features import add_image_features_to_df


def main():

    # load dataset
    df = load_real_estate_csv("data_processing/data/properties.csv")

    # image features
    df = add_image_features_to_df(df, base_image_dir="data_processing/data/images", workers=5)

    # keep cols
    df = df[
        [
            "reference",
            "white_ratio",
            "beige_ratio",
            "brown_ratio",
            "blue_ratio",
            "green_ratio",
            "dark_ratio",
            "mean_brightness",
            "mean_saturation",
        ]
    ]

    df.to_csv("data_processing/data/image_data.csv", index=False)


if __name__ == "__main__":
    main()
