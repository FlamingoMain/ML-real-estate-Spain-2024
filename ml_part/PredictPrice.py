import joblib
import pandas as pd
import numpy as np
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")

clf2 = joblib.load(MODEL_PATH)


def predict_price(
    location_encoded,
    type_encoded,
    wealth_score,
    img_pca_1, img_pca_2, img_pca_3, img_pca_4, img_pca_5,
    img_pca_6, img_pca_7, img_pca_8, img_pca_9, img_pca_10,
    description_length_words,
    special_char_count,
    bedrooms,
    bathrooms,
    indoor_area_sqm,
    outdoor_area_sqm
):
    input_df = pd.DataFrame([{
        "location_encoded": location_encoded,
        "type_encoded": type_encoded,
        "wealth_score": wealth_score,
        "img_pca_1": img_pca_1,
        "img_pca_2": img_pca_2,
        "img_pca_3": img_pca_3,
        "img_pca_4": img_pca_4,
        "img_pca_5": img_pca_5,
        "img_pca_6": img_pca_6,
        "img_pca_7": img_pca_7,
        "img_pca_8": img_pca_8,
        "img_pca_9": img_pca_9,
        "img_pca_10": img_pca_10,
        "description_length_words": description_length_words,
        "special_char_count": special_char_count,
        "bedrooms": bedrooms,
        "bathrooms": bathrooms,
        "indoor_area_sqm": indoor_area_sqm,
        "outdoor_area_sqm": outdoor_area_sqm,
    }])

    log_price = clf2.predict(input_df)[0]
    return np.expm1(log_price)
