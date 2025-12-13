import pandas as pd
import os

from functions.load_data import load_real_estate_csv
from functions.description_features import add_description_features_to_df

def main():
    df = load_real_estate_csv("data_processing/data/properties.csv")
    df = df[["reference"]]
    df = add_description_features_to_df(df, base_dir="data_processing/data/descriptions")

    df.to_csv("data_processing/data/description_features.csv", index=False)

if __name__ == "__main__":
    main()