from contextlib import contextmanager
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

from .knowledge.application import Knowledge
from .knowledge.infrastructure import JsonGuideRepository
from .recognition.application import RecognizeImage
from .recognition.infrastructure import ConvNeXtClassifier, SqlRecognitionRepository
from .shared.database import database, migrate
from .statistics.application import Statistics
from .statistics.infrastructure import SqlStatisticsReader

ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="GREENEYE_")
    db: Path = ROOT / "greeneye_stats.db"


class Container:
    def __init__(self, settings, model=None):
        self.settings = settings
        self.knowledge = Knowledge(JsonGuideRepository(ROOT / "data"))
        self.sessions, self.engine = database(settings.db)
        self.classifier = ConvNeXtClassifier(model)
        self.recognize = RecognizeImage(
            self.classifier, self.knowledge, self.transaction
        )
        self.statistics = Statistics(SqlStatisticsReader(self.sessions), self.knowledge)

    @contextmanager
    def transaction(self):
        with self.sessions.begin() as session:
            yield SqlRecognitionRepository(session)

    def start(self):
        migrate(self.engine)
        self.classifier.start()
