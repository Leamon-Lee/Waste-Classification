import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.src.greeneye.bootstrap import Settings
from server import create_app


@pytest.mark.skipif(
    not os.getenv("GREENEYE_TEST_IMAGE"),
    reason="Set GREENEYE_TEST_IMAGE for CPU/GPU integration testing.",
)
def test_live_model(tmp_path):
    with TestClient(create_app(Settings(db=tmp_path / "model.db"))) as client:
        assert client.get("/api/health").json()["classifier_loaded"]
        model = client.app.state.services.classifier.model
        assert set(model.get_labels()) == set(
            client.get("/api/labels").json()["labels"]
        )
        raw = Path(os.environ["GREENEYE_TEST_IMAGE"]).read_bytes()
        data = client.post(
            "/api/v1/predict/upload", files={"file": ("test.jpg", raw)}
        ).json()
        assert data["success"]
        print(data["display_name"], data["category"], data["confidence"])
        for p in data["top_predictions"]:
            assert p["display_name"].isascii() and p["display_name"] != "Unknown item"
        assert client.get("/api/stats").json()["total"] == int(data["confidence"] >= 5)
