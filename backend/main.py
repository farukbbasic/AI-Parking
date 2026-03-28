import time
import uuid
import shutil
import logging
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.detector import ParkingDetector
from app.schemas import AnalysisResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Smart Parking Detection API",
    description="Automatically detect and classify parking spaces using YOLOv8.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

OUTPUTS_DIR = Path("outputs")
OUTPUTS_DIR.mkdir(exist_ok=True)
TMP_DIR = Path("/tmp/parking_uploads")
TMP_DIR.mkdir(exist_ok=True)

MODEL_PATH = Path("models/best.pt")

# Load detector once at startup
detector: ParkingDetector | None = None


@app.on_event("startup")
async def startup():
    global detector
    if not MODEL_PATH.exists():
        logger.warning(
            "Model file not found at %s. "
            "Run training/train.py first, then copy best.pt to models/.",
            MODEL_PATH,
        )
        return
    detector = ParkingDetector(str(MODEL_PATH))
    logger.info("Detector loaded from %s", MODEL_PATH)


app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": detector is not None}


@app.post("/analyze-image", response_model=AnalysisResponse)
async def analyze_image(image: UploadFile = File(...)):
    if image.content_type not in ("image/jpeg", "image/png", "image/jpg"):
        raise HTTPException(status_code=400, detail="Only JPEG / PNG images are accepted.")

    if detector is None:
        raise HTTPException(
            status_code=503,
            detail="Model not loaded. Place models/best.pt and restart the server.",
        )

    img_id = str(uuid.uuid4())[:10]
    suffix = Path(image.filename or "image.jpg").suffix or ".jpg"
    input_path = TMP_DIR / f"input_{img_id}{suffix}"
    output_filename = f"annotated_{img_id}.png"
    output_path = OUTPUTS_DIR / output_filename

    try:
        with open(input_path, "wb") as f:
            shutil.copyfileobj(image.file, f)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save upload: {e}")

    t0 = time.perf_counter()
    try:
        result = detector.analyze(str(input_path), str(output_path))
    except Exception as e:
        logger.exception("Inference failed")
        raise HTTPException(status_code=500, detail=f"Inference error: {e}")
    finally:
        input_path.unlink(missing_ok=True)

    processing_ms = int((time.perf_counter() - t0) * 1000)

    return AnalysisResponse(
        total_spots=result["total_spots"],
        occupied=result["occupied"],
        free=result["free"],
        spots=result["spots"],
        image_url=f"/outputs/{output_filename}",
        processing_ms=processing_ms,
    )
