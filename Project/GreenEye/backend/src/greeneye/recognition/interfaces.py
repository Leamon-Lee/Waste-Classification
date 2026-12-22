import base64
from binascii import Error

from fastapi import APIRouter, HTTPException, UploadFile
from pydantic import BaseModel, Field

from ..shared.interfaces import Language, Services

router = APIRouter(tags=["Recognition"])
LIMIT = 10 * 1024 * 1024


class PredictRequest(BaseModel):
    image: str = Field(min_length=1, max_length=LIMIT)


class PredictResponse(BaseModel):
    success: bool
    label: str = ""
    display_name: str = ""
    category: str = ""
    category_info: dict = {}
    confidence: float = 0
    recognized: bool = False
    top_predictions: list = []
    guide: dict = {}
    inference_ms: float = 0
    message: str = ""


@router.post("/predict", response_model=PredictResponse)
def predict(data: PredictRequest, services: Services, lang: Language = "en"):
    try:
        raw = base64.b64decode(data.image, validate=True)
    except (Error, ValueError) as exc:
        raise HTTPException(400, "Invalid Base64 image data.") from exc
    return services.recognize.execute(raw, lang)


@router.post("/predict/upload", response_model=PredictResponse)
def upload(file: UploadFile, services: Services, lang: Language = "en"):
    raw = file.file.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise HTTPException(413, "Image exceeds the 10 MiB limit.")
    return services.recognize.execute(raw, lang)
