"""
train.py
========
Fine-tunes YOLOv8n on the PKLot dataset.

Usage
-----
    python train.py [--epochs 50] [--batch 16] [--device cpu]

After training, the best weights are automatically copied to
../backend/models/best.pt so Docker Compose picks them up.

Requirements
------------
    pip install -r requirements.txt
    # Run prepare_pklot.py first to create data/
"""

import argparse
import shutil
from pathlib import Path

from ultralytics import YOLO

DATA_YAML     = Path("data/dataset.yaml")
BACKEND_MODEL = Path("../backend/models/best.pt")
RUNS_DIR      = Path("runs")


def train(epochs: int, batch: int, imgsz: int, device: str, patience: int) -> Path:
    if not DATA_YAML.exists():
        raise FileNotFoundError(
            f"{DATA_YAML} not found. Run prepare_pklot.py first."
        )

    model = YOLO("yolov8n.pt")  # Start from COCO-pretrained nano weights

    results = model.train(
        data=str(DATA_YAML.resolve()),
        epochs=epochs,
        batch=batch,
        imgsz=imgsz,
        device=device,
        patience=patience,
        project=str(RUNS_DIR),
        name="pklot",
        # Augmentation
        degrees=10,
        flipud=0.0,
        fliplr=0.5,
        mosaic=1.0,
        hsv_v=0.4,       # brightness jitter
        hsv_s=0.4,
        # Logging
        plots=True,
        save=True,
        save_period=10,
        verbose=True,
    )

    # Best weights path
    best = Path(results.save_dir) / "weights" / "best.pt"
    print(f"\nBest weights: {best}")
    return best


def copy_to_backend(best: Path) -> None:
    BACKEND_MODEL.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(best, BACKEND_MODEL)
    print(f"Copied to {BACKEND_MODEL}")


def evaluate(best: Path, data_yaml: Path) -> None:
    model = YOLO(str(best))
    metrics = model.val(data=str(data_yaml.resolve()), split="test")
    print("\n── Test-set metrics ──────────────────────────────")
    print(f"  mAP50     : {metrics.box.map50:.4f}")
    print(f"  mAP50-95  : {metrics.box.map:.4f}")
    print(f"  Precision : {metrics.box.mp:.4f}")
    print(f"  Recall    : {metrics.box.mr:.4f}")
    print("──────────────────────────────────────────────────\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Train YOLOv8 on PKLot")
    parser.add_argument("--epochs",   type=int,   default=50)
    parser.add_argument("--batch",    type=int,   default=16)
    parser.add_argument("--imgsz",    type=int,   default=640)
    parser.add_argument("--device",   type=str,   default="cpu",
                        help="cpu | cuda | 0 | mps")
    parser.add_argument("--patience", type=int,   default=10,
                        help="Early-stopping patience (epochs)")
    parser.add_argument("--skip-eval", action="store_true")
    args = parser.parse_args()

    print("Starting YOLOv8 training on PKLot …")
    best = train(args.epochs, args.batch, args.imgsz, args.device, args.patience)

    if not args.skip_eval:
        evaluate(best, DATA_YAML)

    copy_to_backend(best)
    print("\nDone! Start the API with:  docker compose up  (from project root)")


if __name__ == "__main__":
    main()
