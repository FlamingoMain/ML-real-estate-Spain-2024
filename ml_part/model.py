import pandas as pd
import numpy as np
import joblib

from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_absolute_percentage_error as mape

print("##########################################")
print("Training model with FULL feature schema")
print("##########################################")

# -------------------------------------------------
# Load processed training data
# -------------------------------------------------
df = pd.read_csv("data_processing/data/train_processed.csv")

# -------------------------------------------------
# Basic sanity check (IMPORTANT)
# -------------------------------------------------
EXPECTED_FEATURES = [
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

missing = [c for c in EXPECTED_FEATURES if c not in df.columns]
if missing:
    raise ValueError(f"Missing required features in training data: {missing}")

# -------------------------------------------------
# Remove price outliers (IQR)
# -------------------------------------------------
Q1 = df["price"].quantile(0.25)
Q3 = df["price"].quantile(0.75)
IQR = Q3 - Q1

lower = Q1 - 1.5 * IQR
upper = Q3 + 1.5 * IQR

df = df[(df["price"] >= lower) & (df["price"] <= upper)]

# -------------------------------------------------
# Train / test split
# -------------------------------------------------
train_df = df.sample(frac=0.8, random_state=42)
test_df = df.drop(train_df.index)

X_train = train_df[EXPECTED_FEATURES]
y_train = train_df["price"]

X_test = test_df[EXPECTED_FEATURES]
y_test = test_df["price"]

# -------------------------------------------------
# Log transform target
# -------------------------------------------------
y_train_log = np.log1p(y_train)
y_test_log = np.log1p(y_test)

# -------------------------------------------------
# Model definition
# -------------------------------------------------
model = HistGradientBoostingRegressor(
    learning_rate=0.05,
    max_depth=12,
    max_leaf_nodes=31,
    min_samples_leaf=20,
    l2_regularization=1.0,
    max_iter=800,
    early_stopping=True,
    random_state=42,
)

# -------------------------------------------------
# Train
# -------------------------------------------------
model.fit(X_train, y_train_log)

# -------------------------------------------------
# Evaluate
# -------------------------------------------------
train_pred = model.predict(X_train)
test_pred = model.predict(X_test)

print("Train MAE (log):", mean_absolute_error(y_train_log, train_pred))
print("Test MAE (log):", mean_absolute_error(y_test_log, test_pred))
print("Train MAPE (log):", mape(y_train_log, train_pred))
print("Test MAPE (log):", mape(y_test_log, test_pred))

# -------------------------------------------------
# Save model (COMPATIBLE WITH FLASK)
# -------------------------------------------------
joblib.dump(model, "ml_part/model.pkl", compress=3)

print("Model trained and saved successfully.")
print("Feature order used:")
print(model.feature_names_in_)