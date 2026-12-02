import os
import shutil
import random
from pathlib import Path

random.seed(42)

RAW_DIR = Path("data/raw/NEU-DET")
PROCESSED_DIR = Path("data/processed")
CLASSES = ["crazing", "inclusion", "patches", "pitted_surface", "rolled-in_scale", "scratches"]

def split_dataset():
    for split in ["train", "val", "test"]:
        for cls in CLASSES:
            (PROCESSED_DIR / split / cls).mkdir(parents=True, exist_ok=True)

    print("\n--- Veri Seti Bölünme Özeti (Train / Val / Test / Toplam) ---")
    for cls in CLASSES:
        images = []
        for sub in ["train/images", "validation/images"]:
            cls_dir = RAW_DIR / sub / cls
            if cls_dir.exists():
                images.extend([f for f in cls_dir.iterdir() if f.suffix.lower() in [".jpg", ".jpeg", ".png", ".bmp"]])

        images.sort()
        random.shuffle(images)

        n_total = len(images)
        n_train = int(n_total * 0.70)
        n_val = int(n_total * 0.15)

        splits = {
            "train": images[:n_train],
            "val": images[n_train:n_train + n_val],
            "test": images[n_train + n_val:]
        }

        for split_name, files in splits.items():
            for f in files:
                shutil.copy2(f, PROCESSED_DIR / split_name / cls / f.name)

        print(f"{cls:<18}: {len(splits['train'])} / {len(splits['val'])} / {len(splits['test'])} (Toplam: {n_total})")

if __name__ == "__main__":
    split_dataset()
