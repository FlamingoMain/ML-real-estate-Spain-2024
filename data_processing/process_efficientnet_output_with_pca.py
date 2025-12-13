import pandas as pd
import joblib
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

EMB_CSV = "data_processing/data/image_embeddings.csv"
OUT_CSV = "data_processing/data/image_pca.csv"
PCA_MODEL_PATH = "data_processing/data/image_pca_model.joblib"

N_COMPONENTS = 10


def main():
    df = pd.read_csv(EMB_CSV)

    refs = df["reference"]
    X = df.drop(columns=["reference"])

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    pca = PCA(n_components=N_COMPONENTS, random_state=42)
    X_pca = pca.fit_transform(X_scaled)

    out = pd.DataFrame(
        X_pca,
        columns=[f"img_pca_{i+1}" for i in range(N_COMPONENTS)]
    )
    out.insert(0, "reference", refs.values)

    out.to_csv(OUT_CSV, index=False)

    joblib.dump(
        {
            "scaler": scaler,
            "pca": pca,
        },
        PCA_MODEL_PATH,
    )

    explained = pca.explained_variance_ratio_.sum()
    print(f"PCA components: {N_COMPONENTS}")
    print(f"Explained variance: {explained:.3f}")
    print("Saved:", OUT_CSV)


if __name__ == "__main__":
    main()
