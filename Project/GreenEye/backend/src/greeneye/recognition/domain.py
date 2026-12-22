from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Confidence:
    value: float

    def __post_init__(self):
        if not 0 <= self.value <= 1:
            raise ValueError("Confidence must be between 0 and 1.")

    @property
    def percentage(self):
        return round(self.value * 100, 1)

    @property
    def recognized(self):
        return self.percentage >= 50

    @property
    def recordable(self):
        return self.value >= 0.05


@dataclass(frozen=True)
class Prediction:
    label: str
    confidence: Confidence


@dataclass(frozen=True)
class RecognitionRecord:
    label: str
    display_name: str
    category: str
    confidence: Confidence
    inference_ms: float


class RecognitionRepository(Protocol):
    def add(self, record: RecognitionRecord) -> None: ...
