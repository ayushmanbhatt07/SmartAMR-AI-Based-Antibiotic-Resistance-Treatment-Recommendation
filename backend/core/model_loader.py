# core/model_loader.py

import os
import joblib
import gdown


# Get backend root directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Model path inside backend folder
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")

# Google Drive Direct Download Link
MODEL_URL = "https://drive.google.com/uc?id=1tLgDcskXXGJb6D02gyOZmIfb3uOHoRi5"

# Global model variable
model = None


def load_model():
    """
    Load model:
    1. Download from Google Drive if not exists
    2. Load sklearn model
    """

    global model

    # If model already loaded, return directly (performance optimization)
    if model is not None:
        return model

    # Download model if not exists
    if not os.path.exists(MODEL_PATH):
        print("Downloading model from Google Drive...")
        gdown.download(MODEL_URL, MODEL_PATH, quiet=False)

    print("Loading model...")

    model = joblib.load(MODEL_PATH)

    print("Model loaded successfully")

    return model