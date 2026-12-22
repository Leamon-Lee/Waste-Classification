import logging
from collections.abc import Callable
from contextlib import AbstractContextManager
from time import perf_counter
from typing import Protocol

from ..knowledge.application import Knowledge
from .domain import Prediction, RecognitionRecord, RecognitionRepository


class ImageClassifier(Protocol):
    def classify(self, image: bytes) -> list[Prediction]: ...


class InvalidImage(ValueError):
    pass


class RecognizeImage:
    def __init__(
        self,
        classifier: ImageClassifier,
        knowledge: Knowledge,
        transaction: Callable[[], AbstractContextManager[RecognitionRepository]],
    ):
        self.classifier = classifier
        self.knowledge = knowledge
        self.transaction = transaction

    def execute(self, raw, lang):
        start = perf_counter()
        results = self.classifier.classify(raw)
        ms = round((perf_counter() - start) * 1000, 1)
        if not results:
            return {
                "success": False,
                "message": "No prediction available. Check the model or try another image.",
                "inference_ms": ms,
            }
        best = results[0]
        guide = self.knowledge.lookup(best.label, lang)
        if best.confidence.recordable:
            # Keep the original database keys so old and new rows aggregate together.
            original = self.knowledge.lookup(best.label, "zh")
            record = RecognitionRecord(
                best.label, original.name, original.category, best.confidence, ms
            )
            try:
                with self.transaction() as repo:
                    repo.add(record)
            except Exception:
                logging.getLogger(__name__).exception(
                    "Could not save the recognition record."
                )
        return {
            "success": True,
            "label": best.label,
            "display_name": guide.name,
            "category": guide.category,
            "category_info": guide.info,
            "guide": guide.public(),
            "confidence": best.confidence.percentage,
            "recognized": best.confidence.recognized,
            "inference_ms": ms,
            "top_predictions": [
                {
                    "label": p.label,
                    "display_name": self.knowledge.lookup(p.label, lang).name,
                    "score": p.confidence.percentage,
                }
                for p in results
            ],
        }
