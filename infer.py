"""
infer.py — standalone CLI for parking lot analysis
===================================================
Runs inference on one image and writes:
  • an annotated PNG
  • a JSON results file

Usage
-----
    # from project root
    pip install ultralytics opencv-python
    python infer.py --image path/to/lot.jpg --model backend/models/best.pt

    # Override output paths
    python infer.py --image lot.jpg --out-img result.png --out-json result.json

    # Adjust confidence threshold
    python infer.py --image lot.jpg --conf 0.40
"""

import argparse
import json
import sys
from pathlib import Path

# Allow running from any working directory
sys.path.insert(0, str(Path(__file__).parent / "backend"))

from app.detector import ParkingDetector


def main() -> None:
    parser = argparse.ArgumentParser(description="Smart Parking — CLI inference")
    parser.add_argument("--image",    required=True, help="Input image path (JPEG or PNG)")
    parser.add_argument("--model",    default="backend/models/best.pt", help="Path to best.pt")
    parser.add_argument("--out-img",  default="", help="Output annotated image path (default: <input>_annotated.png)")
    parser.add_argument("--out-json", default="", help="Output JSON path (default: <input>_result.json)")
    parser.add_argument("--conf",     type=float, default=0.50, help="Confidence threshold (0-1)")
    args = parser.parse_args()

    image_path = Path(args.image)
    if not image_path.exists():
        sys.exit(f"Error: image not found: {image_path}")

    model_path = Path(args.model)
    if not model_path.exists():
        sys.exit(
            f"Error: model not found at {model_path}\n"
            "Run  python training/train.py  first, or copy best.pt manually."
        )

    out_img  = Path(args.out_img)  if args.out_img  else image_path.with_name(image_path.stem + "_annotated.png")
    out_json = Path(args.out_json) if args.out_json else image_path.with_name(image_path.stem + "_result.json")

    print(f"Loading model  : {model_path}")
    detector = ParkingDetector(str(model_path), confidence=args.conf)

    print(f"Analyzing      : {image_path}")
    result = detector.analyze(str(image_path), str(out_img))

    out_json.write_text(json.dumps(result, indent=2))

    print(f"\n── Results ─────────────────────────────────")
    print(f"  Total spots  : {result['total_spots']}")
    print(f"  Occupied     : {result['occupied']}")
    print(f"  Free         : {result['free']}")
    print(f"  Annotated    → {out_img}")
    print(f"  JSON         → {out_json}")
    print(f"────────────────────────────────────────────\n")


if __name__ == "__main__":
    main()
