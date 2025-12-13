import pandas as pd
from collections import defaultdict
from typing import Dict, List
import numpy as np


def rank_features(df: pd.DataFrame, price_col: str, features_col: str, 
                  delimiter: str = "|", min_count: int = 20, clamp_z: float = 3.0):
    """
    Suskaiciuojha standartizuotus ivertinimus kiekvienam feature pagal kainos uplift
    Uplift yra vidutine to feature kaina minus vidutine visu objektu kaina,
    tai jei to feature kainu vidurkis didesnis nei bendras vidurkis - uplift bus teigiamas

    - Naudoja raw kainas uplift skaiciavimui
    - Uplift standartizuoja pagal z-score (z-score - kiek std kartu uplift nukrypes nuo vidurkio)
    - Atfiltruojam labai retus features, kuriu count < min_cont
    - Labai didelius z-score clampina [-clamp_z, clamp_z]

    Grazina pvz:
    feature_stats : dict
        {
            "Sea Views": {
                "count": 120,
                "avg_price_with": 650000,
                "uplift": 210000,
                "z_score": 1.8,
            },
            ...
        }

    global_avg_price : float
    """

    all_prices: List[float] = []
    feature_prices: Dict[str, List[float]] = defaultdict(list)

    # Collect prices per feature
    for _, row in df.iterrows():
        price = row[price_col]
        if not isinstance(price, (int, float)) or pd.isna(price):
            continue

        features_raw = str(row[features_col]) if row[features_col] is not None else ""
        features = [f.strip() for f in features_raw.split(delimiter) if f.strip()]

        all_prices.append(price)

        for feat in features:
            feature_prices[feat].append(price)

    if not all_prices:
        return {}, 0.0

    global_avg = float(np.mean(all_prices))

    # compute raw uplift per feature
    raw_stats = []
    for feat, prices in feature_prices.items():
        count = len(prices)
        avg_with = float(np.mean(prices))
        uplift = avg_with - global_avg
        raw_stats.append((feat, count, avg_with, uplift))

    # keep only features with enough data
    raw_stats = [t for t in raw_stats if t[1] >= min_count]

    if not raw_stats:
        return {}, global_avg

    uplifts = np.array([t[3] for t in raw_stats], dtype=float)

    # standardize to z-scores
    mean_uplift = float(np.mean(uplifts))
    std_uplift = float(np.std(uplifts)) or 1.0

    feature_stats: Dict[str, dict] = {}

    # save all unique feature names to txt file
    with open("data_processing/data/features.txt", "w") as f:
        for feat, _, _, _ in raw_stats:
            f.write(f"{feat}\n")

    for feat, count, avg_with, uplift in raw_stats:
        z = (uplift - mean_uplift) / std_uplift
        # clamp extremes
        if clamp_z is not None:
            z = max(-clamp_z, min(clamp_z, z))


        feature_stats[feat] = {
            "count": count,
            "avg_price_with": avg_with,
            "uplift": uplift,
            "z_score": z,
        }


    return feature_stats, global_avg



def apply_wealth_score(df: pd.DataFrame, features_col: str, feature_stats: Dict[str, dict],
                       delimiter: str = "|", score_col: str = "wealth_score",):
    """
    Prideda 'wealth_score' stulpeli
    - kiekvienai eilutei paskaiciuoja ju features vidutini z_score (kuo daugiau features kuriu z_score didesnis, tuo didesbis weralth_score)
    - jei neranda nei vieno feature tai score - 0
    """

    # feature -> z_score
    z_map = {feat: info["z_score"] for feat, info in feature_stats.items()}

    scores = []
    for _, row in df.iterrows(): # goes through each row
        features_raw = str(row[features_col]) if row[features_col] is not None else ""
        features = [f.strip() for f in features_raw.split(delimiter) if f.strip()]

        # basically from a list of features creates a list of z_values
        # [Beach, Big Windows, Needs Renovation] -> [1.2, 0.4, -2]
        z_values = [z_map.get(f, 0.0) for f in features] 
        if z_values:
            score = float(np.mean(z_values)) # calcs avg of the z_values [1.2, 0.4, -2] ~> 0.267
        else:
            score = 0.0

        scores.append(score)

    df = df.copy()
    df[score_col] = scores
    return df




def transform_single_property(
    features_string: str,
    feature_stats: Dict[str, dict],
    delimiter: str = "|",
) -> float:

    z_map = {feat: info["z_score"] for feat, info in feature_stats.items()}

    features = [f.strip() for f in str(features_string).split(delimiter) if f.strip()]
    z_values = [z_map.get(f, 0.0) for f in features]

    return float(np.mean(z_values)) if z_values else 0.0