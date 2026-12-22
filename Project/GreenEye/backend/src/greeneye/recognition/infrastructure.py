import logging
from io import BytesIO
from threading import Lock

from PIL import Image, ImageOps

from ..shared.database import Log
from .application import InvalidImage
from .domain import Confidence, Prediction


class SqlRecognitionRepository:
    def __init__(self, session):
        self.session = session

    def add(self, record):
        self.session.add(
            Log(
                label=record.label,
                display_name=record.display_name,
                category=record.category,
                confidence=round(record.confidence.value, 2),
                inference_ms=record.inference_ms,
            )
        )


class ConvNeXtClassifier:
    def __init__(self, model=None):
        self.model = model
        self.lock = Lock()

    def start(self):
        try:
            if self.model is None:
                from .classifier import GarbageClassifier

                self.model = GarbageClassifier()
            self.model.ensure_loaded()
        except Exception:
            logging.getLogger(__name__).exception(
                "Could not initialize the image classifier."
            )

    def classify(self, image):
        try:
            with Image.open(BytesIO(image)) as source:
                if source.width * source.height > 25000000:
                    raise InvalidImage("Images must not exceed 25 megapixels.")
                picture = ImageOps.exif_transpose(source).convert("RGB")
        except InvalidImage:
            raise
        except Exception as exc:
            raise InvalidImage(
                "Cannot decode image. Choose a valid image file."
            ) from exc
        if self.model is None:
            return []
        with self.lock:
            rows = self.model.predict(picture)
        return [
            Prediction(row["label"], Confidence(float(row["score"]))) for row in rows
        ]
