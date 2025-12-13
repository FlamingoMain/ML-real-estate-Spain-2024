import os


def _load_text(path):
    if not os.path.isfile(path):
        return ""
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception:
        return ""


def extract_description_features(text: str):
    """Extract simple description stats from raw text."""
    text = text or ""
    words = text.split()

    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,")
    special_count = sum(1 for ch in text if ch not in allowed and not ch.isspace())

    return {
        "description_length_words": len(words),
        "special_char_count": special_count,
    }


def get_description_features(reference, base_dir):
    """Read description file for a reference and compute features."""
    path = os.path.join(base_dir, f"{reference}.txt")
    text = _load_text(path)
    return extract_description_features(text)


def add_description_features_to_df(df, base_dir):
    refs = df["reference"].tolist()

    words_list = []
    special_list = []
    total = len(refs)

    for i, ref in enumerate(refs, 1):
        feats = get_description_features(ref, base_dir)
        words_list.append(feats["description_length_words"])
        special_list.append(feats["special_char_count"])
        print(f"Processed {i}/{total}")

    df = df.copy()
    df["description_length_words"] = words_list
    df["special_char_count"] = special_list

    return df