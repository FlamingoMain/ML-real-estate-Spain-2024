"""Extract EfficientNet embeddings for a single property and apply PCA transformation."""

import os
from typing import Dict

import torch
import torch.nn as nn
from torchvision import transforms, models
from PIL import Image
import joblib


DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


def load_efficientnet_model():
    """Load EfficientNet-B0 model"""
    model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1)
    model.classifier = nn.Identity()
    model.eval()
    return model.to(DEVICE)


def get_image_transform():
    """Return the standard ImageNet preprocessing transform."""
    return transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225],
        ),
    ])


def extract_embeddings_for_property(
    image_folder: str,
    model: nn.Module = None,
    transform = None,
) -> torch.Tensor:
    """
    Extract EfficientNet embeddings for all images in image_folder and return mean pooled vector.
    
    Parameters:
    image_folder : Path to folder containing property images (*.jpg).
    model : Pre-loaded EfficientNet model. If None, will load a new model.
    transform : Preprocessing transform. If None, will use default ImageNet transform.
    
    Returns embedding vector [1280] for the property. If no images found, returns zeros.
    """
    if model is None:
        model = load_efficientnet_model()
    if transform is None:
        transform = get_image_transform()
    
    if not os.path.isdir(image_folder):
        # No images folder, return zero vector
        return torch.zeros(1280)
    
    image_paths = [
        os.path.join(image_folder, f)
        for f in os.listdir(image_folder)
        if f.lower().endswith(".jpg")
    ]
    
    if not image_paths:
        # No images found
        return torch.zeros(1280)
    
    embeddings = []
    
    with torch.no_grad():
        for img_path in image_paths:
            try:
                img = Image.open(img_path).convert("RGB")
                img_tensor = transform(img).unsqueeze(0).to(DEVICE)
                emb = model(img_tensor)
                embeddings.append(emb.cpu().squeeze(0))
            except Exception as e:
                # Skip broken images
                print(f"Warning: failed to process {img_path}: {e}")
                continue
    
    if not embeddings:
        return torch.zeros(1280)
    
    # Mean pool across all images
    stacked = torch.stack(embeddings)
    mean_emb = stacked.mean(dim=0)
    
    return mean_emb


def apply_pca_transform(
    embedding: torch.Tensor,
    pca_model_path: str = "data_processing/data/image_pca_model.joblib",
) -> Dict[str, float]:
    """
    Apply saved PCA transformation to a 1280-d embedding and return 10 PCA components.
    
    Parameters:
    embedding : [1280] embedding vector.
    pca_model_path : Path to saved joblib file containing scaler and pca objects.
    
    Returns dict {"img_pca_1": val, "img_pca_2": val, ..., "img_pca_10": val}
    """
    # Load saved scaler and PCA
    models_dict = joblib.load(pca_model_path)
    scaler = models_dict["scaler"]
    pca = models_dict["pca"]
    
    # Convert to numpy and reshape for sklearn
    emb_np = embedding.numpy().reshape(1, -1)
    
    # Apply same transformation as training
    emb_scaled = scaler.transform(emb_np)
    emb_pca = pca.transform(emb_scaled)
    
    # Return as dict
    result = {f"img_pca_{i+1}": float(emb_pca[0, i]) for i in range(emb_pca.shape[1])}
    
    return result


def get_efficientnet_features(
    image_folder: str,
    pca_model_path: str = "data_processing/data/image_pca_model.joblib",
    model: nn.Module = None,
) -> Dict[str, float]:
    """
    Full pipeline: extract EfficientNet embeddings from image_folder and apply PCA.
    
    Parameters
    ----------
    image_folder : Path to folder with property images.
    pca_model_path : Path to saved PCA model joblib file.
    model : Pre-loaded EfficientNet model for efficiency if processing multiple properties.
    
    Returns dict {"img_pca_1": val, ..., "img_pca_10": val}
    """
    embedding = extract_embeddings_for_property(image_folder, model=model)
    pca_features = apply_pca_transform(embedding, pca_model_path)
    return pca_features
