import joblib
import pandas as pd
import numpy as np

# Load model once (recommended)
clf2 = joblib.load("model.pkl")

def predict_price(
    location_encoded,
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
    """
    Predicts the true price using a trained model.
    Returns the expm1-transformed prediction.
    """

    # Create one-row DataFrame with correct column order
    input_df = pd.DataFrame([{
        'location_encoded': location_encoded,
        'wealth_score': wealth_score,
        'img_pca_1': img_pca_1,
        'img_pca_2': img_pca_2,
        'img_pca_3': img_pca_3,
        'img_pca_4': img_pca_4,
        'img_pca_5': img_pca_5,
        'img_pca_6': img_pca_6,
        'img_pca_7': img_pca_7,
        'img_pca_8': img_pca_8,
        'img_pca_9': img_pca_9,
        'img_pca_10': img_pca_10,
        'description_length_words': description_length_words,
        'special_char_count': special_char_count,
        'bedrooms': bedrooms,
        'bathrooms': bathrooms,
        'indoor_area_sqm': indoor_area_sqm,
        'outdoor_area_sqm': outdoor_area_sqm
    }])

    # Predict log-price
    log_prediction = clf2.predict(input_df)[0]

    # Transform back to true price
    true_price = np.expm1(log_prediction)

    return true_price


print(predict_price(12, 0.87, 0.12, 0.03, 0.44,
                    0.01, 0.22, 0.18, 0.05, 0.11,
                    0.09, 0.02, 120, 3, 3, 2,
                    95, 20))