import os
import uuid
import json
import shutil
from flask import Flask, render_template, request, jsonify

from data_processing.process_one import process_row
from ml_part.PredictPrice import predict_price


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data_processing", "data")
UPLOAD_DIR = os.path.join(BASE_DIR, "tmp_uploads")

os.makedirs(UPLOAD_DIR, exist_ok=True)


with open(os.path.join(DATA_DIR, "preprocessing.json"), "r") as f:
    CONFIG = json.load(f)


with open(os.path.join(DATA_DIR, "locations.txt"), "r", encoding="utf-8") as f:
    LOCATIONS = [line.strip() for line in f if line.strip()]

with open(os.path.join(DATA_DIR, "features.txt"), "r", encoding="utf-8") as f:
    FEATURES = [line.strip() for line in f if line.strip()]

with open(os.path.join(DATA_DIR, "types.txt"), "r", encoding="utf-8") as f:
    TYPES = [line.strip() for line in f if line.strip()]

# Build region → locations mapping
REGION_MAP = {}
for loc in LOCATIONS:
    if "," in loc:
        region = loc.split(",")[-1].strip()
        REGION_MAP.setdefault(region, []).append(loc)

# -------------------------------------------------
# Flask app
# -------------------------------------------------
app = Flask(__name__)



def replace_nan(obj):
    if isinstance(obj, dict):
        return {k: replace_nan(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [replace_nan(v) for v in obj]
    elif isinstance(obj, float) and obj != obj:  # NaN check
        return None
    return obj


# -------------------------------------------------
# Routes
# -------------------------------------------------
@app.route("/")
def index():
    return render_template(
        "index.html",
        regions=sorted(REGION_MAP.keys()),
        region_map=REGION_MAP,
        features_list=FEATURES,
        types_list=TYPES,
    )


@app.route("/predict", methods=["POST"])
def predict():
    # ---------- basic fields ----------
    location = request.form.get("location")
    property_type = request.form.get("property_type", "")
    title = request.form.get("title", "")
    description = request.form.get("description", "")
    features = request.form.get("features", "")

    bedrooms = request.form.get("bedrooms", type=int) or 0
    bathrooms = request.form.get("bathrooms", type=int) or 0
    indoor_area_sqm = request.form.get("indoor_area_sqm", type=float) or 0.0
    outdoor_area_sqm = request.form.get("outdoor_area_sqm", type=float) or 0.0

    # ---------- image handling ----------
    image_folder = None
    files = request.files.getlist("images")

    if files and files[0].filename != "":
        folder_id = str(uuid.uuid4())
        image_folder = os.path.join(UPLOAD_DIR, folder_id)
        os.makedirs(image_folder, exist_ok=True)

        for file in files:
            file.save(os.path.join(image_folder, file.filename))

    # ---------- assemble raw row ----------
    row_data = {
        "reference": "UI_INPUT",
        "location": location,
        "title": title,
        "type": property_type,
        "bedrooms": bedrooms,
        "bathrooms": bathrooms,
        "indoor_area_sqm": indoor_area_sqm,
        "outdoor_area_sqm": outdoor_area_sqm,
        "features": features,
        "description": description,
    }

    try:
        # ---------- PROCESS ----------
        df = process_row(
            row_data=row_data,
            config=CONFIG,
            image_folder=image_folder,
        )

        processed_features = df.iloc[0].to_dict()

        # ---------- PREDICT ----------
        price = predict_price(**processed_features)

    finally:
        if image_folder and os.path.exists(image_folder):
            shutil.rmtree(image_folder)

    # ---------- JSON-safe response ----------
    response = {
        "price": round(price, 2),
        "processed_features": processed_features,
        "raw_input": row_data,
    }

    return jsonify(replace_nan(response))


# -------------------------------------------------
# Run
# -------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
