"""
ParkingDetector — wraps YOLOv8 inference for parking-space detection.

Expected model classes (from PKLot training):
  0 → space-empty
  1 → space-occupied

The model produces bounding boxes + class + confidence for every
detected parking space in one forward pass.
"""

import logging
from typing import Any

import cv2
import numpy as np
from ultralytics import YOLO

logger = logging.getLogger(__name__)

# BGR colours
_COLOR_FREE: tuple[int, int, int] = (34, 197, 94)    # green
_COLOR_OCC: tuple[int, int, int] = (59, 59, 239)     # red  (BGR)
_ALPHA = 0.30                                          # overlay transparency
_FONT = cv2.FONT_HERSHEY_SIMPLEX


def _is_occupied(class_name: str) -> bool:
    return "occupied" in class_name.lower()


class ParkingDetector:
    def __init__(self, model_path: str, confidence: float = 0.50):
        self.model = YOLO(model_path)
        self.confidence = confidence
        logger.info(
            "YOLOv8 model loaded | classes: %s | conf threshold: %.2f",
            self.model.names,
            confidence,
        )

    # ------------------------------------------------------------------ #
    #  Public                                                              #
    # ------------------------------------------------------------------ #

    def analyze(self, image_path: str, output_path: str) -> dict[str, Any]:
        """Run inference and produce an annotated image.

        Returns a dict with total_spots, occupied, free, spots[].
        """
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not read image: {image_path}")

        results = self.model(img, conf=self.confidence, verbose=False)[0]

        # Sort detections left-to-right, top-to-bottom (row ≈ 50 px bands)
        boxes_sorted = sorted(
            results.boxes,
            key=lambda b: (int(float(b.xyxy[0][1]) // 50), float(b.xyxy[0][0])),
        )

        spots: list[dict] = []
        annotated = img.copy()

        for idx, box in enumerate(boxes_sorted):
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            class_name = self.model.names[cls_id]
            occupied = _is_occupied(class_name)
            color = _COLOR_OCC if occupied else _COLOR_FREE
            status = "occupied" if occupied else "free"
            spot_id = f"P{idx + 1}"

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            # Semi-transparent fill
            overlay = annotated.copy()
            cv2.rectangle(overlay, (x1, y1), (x2, y2), color, thickness=-1)
            cv2.addWeighted(overlay, _ALPHA, annotated, 1 - _ALPHA, 0, annotated)

            # Solid border
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, thickness=2)

            # Label background + text
            label = f"{spot_id}"
            (tw, th), baseline = cv2.getTextSize(label, _FONT, 0.50, 1)
            cv2.rectangle(annotated, (x1, y1), (x1 + tw + 6, y1 + th + baseline + 4), color, -1)
            cv2.putText(
                annotated, label,
                (x1 + 3, y1 + th + 2),
                _FONT, 0.50, (255, 255, 255), 1, cv2.LINE_AA,
            )

            spots.append({"id": spot_id, "status": status, "confidence": round(conf, 3)})

        # Legend overlay (top-right corner)
        annotated = self._draw_legend(annotated, spots)

        cv2.imwrite(output_path, annotated)
        logger.info("Annotated image saved to %s", output_path)

        occupied_count = sum(1 for s in spots if s["status"] == "occupied")
        return {
            "total_spots": len(spots),
            "occupied": occupied_count,
            "free": len(spots) - occupied_count,
            "spots": spots,
        }

    # ------------------------------------------------------------------ #
    #  Helpers                                                             #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _draw_legend(img: np.ndarray, spots: list[dict]) -> np.ndarray:
        h, w = img.shape[:2]
        occupied = sum(1 for s in spots if s["status"] == "occupied")
        free = len(spots) - occupied

        lines = [
            f"Total : {len(spots)}",
            f"Occupied : {occupied}",
            f"Free : {free}",
        ]
        box_x, box_y = w - 175, 10
        box_w, box_h = 165, len(lines) * 24 + 12

        # Dark background
        roi = img[box_y: box_y + box_h, box_x: box_x + box_w]
        dark = np.zeros_like(roi)
        cv2.addWeighted(dark, 0.55, roi, 0.45, 0, roi)
        img[box_y: box_y + box_h, box_x: box_x + box_w] = roi

        colors_legend = [(255, 255, 255), _COLOR_OCC, _COLOR_FREE]
        for i, (line, col) in enumerate(zip(lines, colors_legend)):
            cv2.putText(
                img, line,
                (box_x + 8, box_y + 20 + i * 24),
                _FONT, 0.52, col, 1, cv2.LINE_AA,
            )
        return img
