"""
prepare_pklot.py
================
Downloads the PKLot dataset in YOLOv8 format from Roboflow Universe
and prepares the train / val / test split.

Usage
-----
1. Get a free Roboflow API key at https://roboflow.com
2. Run:
       pip install roboflow
       python prepare_pklot.py --api-key YOUR_KEY

The script will create:
    data/
    ├── train/  (images + labels)
    ├── valid/
    └── test/

And write  data/dataset.yaml  which is consumed by train.py.

Alternative (no API key)
------------------------
Download manually from:
  https://universe.roboflow.com/parking-lot-detection/pklot-classification
Then extract into data/ and run:
  python prepare_pklot.py --local data/raw_pklot --no-download
"""

import argparse
import os
import shutil
import random
from pathlib import Path

WORKSPACE = "parking-lot-detection"
PROJECT   = "pklot-classification"
VERSION   = 1
LOCATION  = Path("data")

YAML_TEMPLATE = """\
path: {abs_path}
train: train/images
val:   valid/images
test:  test/images

nc: 2
names:
  0: space-empty
  1: space-occupied
"""


def download(api_key: str) -> None:
    from roboflow import Roboflow

    rf = Roboflow(api_key=api_key)
    project = rf.workspace(WORKSPACE).project(PROJECT)
    dataset = project.version(VERSION).download("yolov8", location=str(LOCATION))
    print(f"Dataset saved to {dataset.location}")


def write_yaml() -> None:
    yaml_path = LOCATION / "dataset.yaml"
    yaml_path.write_text(YAML_TEMPLATE.format(abs_path=LOCATION.resolve()))
    print(f"YAML written to {yaml_path}")


def verify() -> None:
    for split in ("train", "valid", "test"):
        imgs = list((LOCATION / split / "images").glob("*"))
        lbls = list((LOCATION / split / "labels").glob("*.txt"))
        print(f"  {split}: {len(imgs)} images, {len(lbls)} labels")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--api-key", default=os.getenv("ROBOFLOW_API_KEY", ""))
    parser.add_argument("--no-download", action="store_true")
    args = parser.parse_args()

    if not args.no_download:
        if not args.api_key:
            raise SystemExit(
                "Provide --api-key or set ROBOFLOW_API_KEY.\n"
                "Get a free key at https://roboflow.com"
            )
        download(args.api_key)

    write_yaml()
    verify()
    print("\nDataset ready. Run: python train.py")


if __name__ == "__main__":
    main()
