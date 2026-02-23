"""
Download MediaPipe model files required for gesture detection.
Run this once before starting the app.
"""

import os
import urllib.request
import sys

MODELS_DIR = "models"

MODELS = {
    "hand_landmarker.task": "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task",
    "pose_landmarker.task": "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task",
}


def download_models():
    """Download all required MediaPipe models."""
    os.makedirs(MODELS_DIR, exist_ok=True)

    for filename, url in MODELS.items():
        filepath = os.path.join(MODELS_DIR, filename)

        if os.path.exists(filepath):
            size_mb = os.path.getsize(filepath) / (1024 * 1024)
            print(f"  [SKIP] {filename} (already exists, {size_mb:.1f} MB)")
            continue

        print(f"  [DOWNLOADING] {filename}...")
        try:
            urllib.request.urlretrieve(url, filepath)
            size_mb = os.path.getsize(filepath) / (1024 * 1024)
            print(f"  [OK] {filename} ({size_mb:.1f} MB)")
        except Exception as e:
            print(f"  [ERROR] Failed to download {filename}: {e}")
            sys.exit(1)

    print("\nAll models downloaded successfully!")


if __name__ == "__main__":
    print("Downloading MediaPipe models...\n")
    download_models()
