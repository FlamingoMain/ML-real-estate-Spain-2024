import os
import numpy as np
from PIL import Image
from sklearn.cluster import KMeans
import colorsys
from multiprocessing import Pool


# basic color grouping
def classify_color(rgb):
    r, g, b = rgb
    bright = (r + g + b) / 3
    h, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)

    if bright > 200 and s < 0.25: return "white"
    if r > 80 and g < 100 and b < 100: return "brown"
    if r > 180 and g > 150 and b < 120: return "beige"
    if b > 120 and b > r and b > g: return "blue"
    if g > 100 and g > r and g > b: return "green"
    if bright < 80: return "dark"
    return "other"


# one image -> buckets + brightness + saturation
def process_image(path, k=3):
    try:
        img = Image.open(path).convert("RGB").resize((150, 150))
        data = np.array(img).reshape(-1, 3)

        km = KMeans(n_clusters=k, n_init=3).fit(data)
        centers = km.cluster_centers_
        props = np.bincount(km.labels_, minlength=k) / len(data)

        bucket_counts = {
            "white": 0, "beige": 0, "brown": 0,
            "blue": 0, "green": 0, "dark": 0, "other": 0
        }

        for rgb, p in zip(centers, props):
            bucket_counts[classify_color(rgb)] += p

        # brightness + saturation, convert to float to avoid overflow
        n = min(500, len(data))
        sample = data[np.random.choice(len(data), n, replace=False)].astype(np.float32)

        bright = sample.mean(axis=1).mean()
        sat = (sample.max(axis=1) - sample.min(axis=1)).mean()

        return bucket_counts, bright, sat

    except Exception:
        return None, None, None


# folder -> aggregate features
def get_image_features(folder_path):
    if not os.path.isdir(folder_path):
        return {
            "white_ratio": 0, "beige_ratio": 0, "brown_ratio": 0,
            "blue_ratio": 0, "green_ratio": 0, "dark_ratio": 0,
            "mean_brightness": 0, "mean_saturation": 0,
        }

    totals = {k: 0 for k in ["white","beige","brown","blue","green","dark","other"]}
    br_list, sat_list = [], []

    files = [f for f in os.listdir(folder_path) if f.lower().endswith(".jpg")]
    if not files:
        return {
            "white_ratio": 0, "beige_ratio": 0, "brown_ratio": 0,
            "blue_ratio": 0, "green_ratio": 0, "dark_ratio": 0,
            "mean_brightness": 0, "mean_saturation": 0,
        }

    for fn in files:
        bkt, br, st = process_image(os.path.join(folder_path, fn))
        if bkt is None:
            continue

        for k, v in bkt.items():
            totals[k] += v
        br_list.append(br)
        sat_list.append(st)

    total_sum = sum(totals.values()) or 1

    out = {
        f"{k}_ratio": totals[k] / total_sum
        for k in ["white","beige","brown","blue","green","dark"]
    }
    out["mean_brightness"] = float(np.mean(br_list)) if br_list else 0
    out["mean_saturation"] = float(np.mean(sat_list)) if sat_list else 0
    return out


# used by multiprocessing
def _parallel_worker(args):
    ref, base_dir = args
    folder = os.path.join(base_dir, ref)
    return ref, get_image_features(folder)


# df -> add image feature columns
def add_image_features_to_df(df, base_image_dir, workers=8):
    refs = df["reference"].tolist()
    args = [(ref, base_image_dir) for ref in refs]
    total = len(args)
    res = {}

    with Pool(processes=workers) as pool:
        for i, (ref, feats) in enumerate(pool.imap_unordered(_parallel_worker, args), 1):
            res[ref] = feats
            print(f"Processed {i} / {total}")

    for key in [
        "white_ratio","beige_ratio","brown_ratio",
        "blue_ratio","green_ratio","dark_ratio",
        "mean_brightness","mean_saturation",
    ]:
        df[key] = df["reference"].map(lambda r: res[r][key])

    return df
