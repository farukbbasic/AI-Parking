from pydantic import BaseModel


class SpotResult(BaseModel):
    id: str
    status: str       # "occupied" | "free"
    confidence: float


class AnalysisResponse(BaseModel):
    total_spots: int
    occupied: int
    free: int
    spots: list[SpotResult]
    image_url: str
    processing_ms: int
