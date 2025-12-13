# rekomenduoju leisti tik and KTU serverio su GPU aplinka, 
# ant asmeniniu kompiuteriu galimai crashins arba veiks labai ilgai


import os
import csv
from collections import defaultdict

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms, models
from PIL import Image
from tqdm import tqdm
import pandas as pd


# conf
IMAGES_ROOT = "data_processing/data/images"              # images/<reference>/*.jpg
PROPERTIES_CSV = "data_processing/data/properties.csv"
OUT_CSV = "data_processing/data/image_embeddings.csv"

BATCH_SIZE = 256
NUM_WORKERS = 48
PIN_MEMORY = True
PREFETCH_FACTOR = 4

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


COL_NAMES = [
    "reference",
    "location",
    "price",
    "title",
    "bedrooms",
    "bathrooms",
    "indoor_area_sqm",
    "outdoor_area_sqm",
    "features",
]


# data
class ImageDataset(Dataset):
    def __init__(self, references, image_root):
        self.samples = []
        self.image_root = image_root

        for ref in references:
            folder = os.path.join(image_root, ref)
            if not os.path.isdir(folder):
                continue
            for f in os.listdir(folder):
                if f.lower().endswith(".jpg"):
                    self.samples.append((ref, os.path.join(folder, f)))

        self.transform = transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225],
            ),
        ])

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        ref, path = self.samples[idx]
        img = Image.open(path).convert("RGB")
        img = self.transform(img)
        return img, ref


# model
def load_model():
    model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1)
    model.classifier = nn.Identity()   # lieka 1280-d embedding
    model.eval()
    return model.to(DEVICE)


def main():
    print("Loading references")
    df = pd.read_csv(PROPERTIES_CSV, names=COL_NAMES)
    references = df["reference"].astype(str).tolist()

    dataset = ImageDataset(references, IMAGES_ROOT)

    loader = DataLoader(
        dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=NUM_WORKERS,
        pin_memory=PIN_MEMORY,
        prefetch_factor=PREFETCH_FACTOR,
        persistent_workers=True,
    )

    model = load_model()

    embeddings = defaultdict(list)

    print("Extracting embeddings")
    with torch.no_grad():
        for images, refs in tqdm(loader, desc="Images", unit="batch"):
            images = images.to(DEVICE, non_blocking=True)
            feats = model(images)            # [B, 1280]
            feats = feats.cpu()

            for f, r in zip(feats, refs):
                embeddings[r].append(f)

    print("Pooling per reference")
    rows = []
    for ref, vecs in embeddings.items():
        stacked = torch.stack(vecs)
        mean_vec = stacked.mean(dim=0)
        row = [ref] + mean_vec.tolist()
        rows.append(row)

    print("Saving CSV")
    header = ["reference"] + [f"eff_{i}" for i in range(len(rows[0]) - 1)]

    with open(OUT_CSV, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)

    print("DONE:", OUT_CSV)


if __name__ == "__main__":
    torch.backends.cudnn.benchmark = True
    main()
