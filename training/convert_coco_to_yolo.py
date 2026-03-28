"""
convert_coco_to_yolo.py
=======================
Converts COCO-format annotations (_annotations.coco.json) to YOLO .txt labels.

Run once before training:
    python convert_coco_to_yolo.py

What it does:
  data/train/_annotations.coco.json  →  data/train/labels/*.txt
  data/valid/_annotations.coco.json  →  data/valid/labels/*.txt
  data/test/_annotations.coco.json   →  data/test/labels/*.txt

Also rewrites data/dataset.yaml to point at the correct folders.
"""

import json
import os
from pathlib import Path

DATA_DIR = Path("data")
SPLITS   = ["train", "valid", "test"]


def convert_split(split: str) -> None:
    ann_file = DATA_DIR / split / "_annotations.coco.json"
    img_dir  = DATA_DIR / split
    lbl_dir  = DATA_DIR / split / "labels"
    lbl_dir.mkdir(exist_ok=True)

    with open(ann_file) as f:
        coco = json.load(f)

    # Map image_id → (file_name, width, height)
    images = {
        img["id"]: img
        for img in coco["images"]
    }

    # Map category_id → zero-based class index
    # Sort by id to keep order stable
    sorted_cats = sorted(coco["categories"], key=lambda c: c["id"])
    cat_to_idx  = {cat["id"]: idx for idx, cat in enumerate(sorted_cats)}
    class_names = [cat["name"] for cat in sorted_cats]

    # Group annotations by image_id
    ann_by_image: dict[int, list] = {}
    for ann in coco["annotations"]:
        ann_by_image.setdefault(ann["image_id"], []).append(ann)

    count = 0
    for img_id, img_info in images.items():
        w = img_info["width"]
        h = img_info["height"]
        fname = Path(img_info["file_name"]).stem  # strip extension

        lines = []
        for ann in ann_by_image.get(img_id, []):
            cls_idx = cat_to_idx[ann["category_id"]]
            x, y, bw, bh = ann["bbox"]          # COCO: top-left x,y + w,h (pixels)

            # Convert to YOLO: cx, cy, w, h  (all normalised 0-1)
            cx = (x + bw / 2) / w
            cy = (y + bh / 2) / h
            nw = bw / w
            nh = bh / h

            # Clamp to [0, 1] in case of annotation noise
            cx = max(0.0, min(1.0, cx))
            cy = max(0.0, min(1.0, cy))
            nw = max(0.0, min(1.0, nw))
            nh = max(0.0, min(1.0, nh))

            lines.append(f"{cls_idx} {cx:.6f} {cy:.6f} {nw:.6f} {nh:.6f}")

        label_file = lbl_dir / f"{fname}.txt"
        label_file.write_text("\n".join(lines))
        count += 1

    print(f"  [{split}] {count} label files written → {lbl_dir}")
    print(f"         classes: {class_names}")


def write_yaml(class_names: list[str]) -> None:
    abs_path = (DATA_DIR.resolve()).as_posix()
    yaml_content = f"""path: {abs_path}
train: train/images
val:   valid/images
test:  test/images

nc: {len(class_names)}
names:
"""
    for i, name in enumerate(class_names):
        yaml_content += f"  {i}: {name}\n"

    yaml_path = DATA_DIR / "dataset.yaml"
    yaml_path.write_text(yaml_content)
    print(f"\ndataset.yaml written → {yaml_path}")


def rename_image_dirs() -> None:
    """
    YOLO expects images in a subfolder called 'images/'.
    If the split folder contains .jpg/.png files directly,
    move them into a subfolder called images/.
    """
    for split in SPLITS:
        split_dir = DATA_DIR / split
        img_dir   = split_dir / "images"

        # Check if images are sitting directly in split_dir
        images = (
            list(split_dir.glob("*.jpg")) +
            list(split_dir.glob("*.jpeg")) +
            list(split_dir.glob("*.png"))
        )
        if images and not img_dir.exists():
            img_dir.mkdir()
            for img in images:
                img.rename(img_dir / img.name)
            print(f"  [{split}] moved {len(images)} images → {img_dir}")
        elif img_dir.exists():
            print(f"  [{split}] images/ folder already exists, skipping move")
        else:
            print(f"  [{split}] no loose images found")


def get_class_names() -> list[str]:
    ann_file = DATA_DIR / "train" / "_annotations.coco.json"
    with open(ann_file) as f:
        coco = json.load(f)
    sorted_cats = sorted(coco["categories"], key=lambda c: c["id"])
    return [cat["name"] for cat in sorted_cats]


def main() -> None:
    print("── Step 1: Organising image folders ──────────────────")
    rename_image_dirs()

    print("\n── Step 2: Converting COCO → YOLO labels ─────────────")
    for split in SPLITS:
        convert_split(split)

    print("\n── Step 3: Writing dataset.yaml ──────────────────────")
    class_names = get_class_names()
    write_yaml(class_names)

    print("\n✓ Done. You can now run:  python train.py --epochs 50 --device cpu")


if __name__ == "__main__":
    main()
