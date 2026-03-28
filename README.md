# 🅿️ Smart Parking AI — Detection System

Automatic parking space detection and occupancy classification using **YOLOv8** trained on the **PKLot** dataset.  
No manual coordinate mapping. One model detects and classifies every spot in a single forward pass.

---

## Project Structure

```
smart-parking/
├── backend/                # FastAPI inference server
│   ├── app/
│   │   ├── detector.py     # YOLOv8 wrapper + OpenCV annotation
│   │   └── schemas.py      # Pydantic response models
│   ├── main.py             # FastAPI app + /analyze-image endpoint
│   ├── models/             # Place best.pt here after training
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/               # React + Vite dashboard
│   ├── src/
│   │   ├── App.jsx
│   │   ├── components/
│   │   │   ├── DropZone.jsx
│   │   │   ├── StatsBar.jsx
│   │   │   └── ResultPanel.jsx
│   │   └── index.css
│   ├── nginx.conf          # Reverse-proxies /analyze-image → backend
│   ├── Dockerfile
│   └── package.json
│
├── training/               # Dataset prep + YOLOv8 training
│   ├── prepare_pklot.py    # Download PKLot via Roboflow
│   ├── train.py            # Fine-tune YOLOv8n; copies best.pt to backend
│   └── requirements.txt
│
├── infer.py                # Standalone CLI — no API needed
├── outputs/                # Annotated images written here at runtime
└── docker-compose.yml
```

---

## Quick Start

### 1 — Train the model

```bash
cd training
pip install -r requirements.txt

# Download PKLot (free Roboflow account required)
python prepare_pklot.py --api-key YOUR_ROBOFLOW_KEY

# Train  (GPU recommended; CPU works but is slow)
python train.py --epochs 50 --device cuda   # or --device cpu
```

After training, `best.pt` is automatically copied to `backend/models/best.pt`.

> **No GPU?**  
> You can download a pre-trained PKLot YOLOv8 weight from Roboflow Universe  
> and drop it into `backend/models/best.pt` manually, then skip training.

---

### 2 — Run with Docker Compose (recommended)

```bash
# From the project root
docker compose up --build
```

| Service  | URL                        |
|----------|----------------------------|
| Frontend | http://localhost           |
| API      | http://localhost:8000      |
| Health   | http://localhost:8000/health |

---

### 3 — Run locally (dev mode)

**Backend**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend**
```bash
cd frontend
npm install
npm run dev        # → http://localhost:5173
```

---

### 4 — CLI (no server needed)

```bash
# From project root
python infer.py --image path/to/parking_lot.jpg

# Custom model / confidence
python infer.py --image lot.jpg --model backend/models/best.pt --conf 0.45
```

Outputs:
- `lot_annotated.png` — colour-coded bounding boxes
- `lot_result.json`   — structured spot data

---

## API Reference

### `POST /analyze-image`

| Field  | Type            | Description         |
|--------|-----------------|---------------------|
| image  | multipart file  | JPEG or PNG image   |

**Response**
```json
{
  "total_spots":    20,
  "occupied":       12,
  "free":            8,
  "spots": [
    { "id": "P1", "status": "occupied", "confidence": 0.94 },
    { "id": "P2", "status": "free",     "confidence": 0.98 }
  ],
  "image_url":     "/outputs/annotated_abc123.png",
  "processing_ms":  420
}
```

### `GET /health`
```json
{ "status": "ok", "model_loaded": true }
```

---

## How Detection Works

1. Image uploaded → resized to **640×640**, normalized  
2. **YOLOv8n** (trained on PKLot) runs a single forward pass  
3. Outputs bounding boxes + class (`space-empty` / `space-occupied`) + confidence  
4. Boxes below threshold (0.50) are discarded  
5. Remaining spots sorted left→right, top→bottom → assigned **P1, P2 …**  
6. OpenCV draws **green** (free) or **red** (occupied) overlays + legend  
7. Annotated PNG saved; JSON response returned  

No manual parking lot layout. No per-lot calibration. It just works.

---

## Model Details

| Parameter     | Value                              |
|---------------|------------------------------------|
| Architecture  | YOLOv8n (nano)                     |
| Dataset       | PKLot — ~12,700 images             |
| Classes       | `space-empty`, `space-occupied`    |
| Input size    | 640 × 640 px                       |
| Epochs        | 50 (early stopping, patience 10)   |
| Target mAP50  | ≥ 0.85                             |

---

## Tech Stack

| Layer          | Technology                    |
|----------------|-------------------------------|
| AI / CV        | Python 3.11 · YOLOv8 · OpenCV |
| API            | FastAPI · Uvicorn              |
| Frontend       | React 18 · Vite               |
| Containerization | Docker · Docker Compose · Nginx |

---

## Milestones

- [x] Phase 1 — Dataset preparation script (`prepare_pklot.py`)
- [x] Phase 2 — Model training script (`train.py`)
- [x] Phase 3 — Inference script (`infer.py` + `detector.py`)
- [x] Phase 4 — REST API (`main.py`)
- [x] Phase 5 — Visualization output (OpenCV overlays + legend)
- [x] Phase 6 — Web dashboard (React frontend)
- [x] Phase 7 — Docker deployment (`docker-compose.yml`)
