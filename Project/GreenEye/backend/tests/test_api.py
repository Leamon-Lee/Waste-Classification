import base64
import json
import re
import sqlite3
from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from backend.src.greeneye.bootstrap import ROOT, Settings
from server import create_app

LABEL = "厨余垃圾-八宝粥"


class Model:
    pipeline = object()
    device = "cpu"

    def ensure_loaded(self):
        return True

    def predict(self, image):
        return [
            {"label": LABEL, "score": 0.89},
            {"label": "可回收物-手机", "score": 0.09},
        ]


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(Settings(db=tmp_path / "db"), Model())) as client:
        yield client


def picture():
    data = BytesIO()
    Image.new("RGB", (32, 32)).save(data, "PNG")
    return data.getvalue()


@pytest.mark.parametrize("prefix", ["/api", "/api/v1"])
def test_english(client, prefix):
    guides = client.get(prefix + "/guides").json()
    assert len(guides) == 265
    assert {g["label"] for g in guides} == set(
        json.loads((ROOT / "data" / "model_labels.json").read_text(encoding="utf8"))[
            "labels"
        ]
    )
    for guide in guides:
        guide.pop("label")
        assert not re.search("[一-鿿]", json.dumps(guide, ensure_ascii=False))
    assert len(client.get(prefix + "/categories").json()) == 4
    assert client.get(prefix + "/guides/search?q=porridge").json()[0]["label"] == LABEL
    data = client.post(
        prefix + "/predict", json={"image": base64.b64encode(picture()).decode()}
    ).json()
    assert data["recognized"] and data["display_name"] == "Eight-treasure porridge"
    assert data["top_predictions"][1]["display_name"] == "Mobile phone"
    assert (
        client.post(
            prefix + "/predict/upload", files={"file": ("sample.png", picture())}
        ).json()["confidence"]
        == 89
    )
    stats = client.get(prefix + "/stats").json()
    assert stats["total"] == 2 and stats["unique_items"] == 1
    assert stats["categories"][0]["category"] == "Food waste"
    assert (
        client.get(prefix + "/stats/export").json()[0]["display_name"]
        == data["display_name"]
    )
    assert (
        client.get(prefix + "/guides/" + LABEL + "?lang=zh").json()["display_name"]
        == "八宝粥"
    )


def test_errors(client):
    for value in ["中文", "abcd", "", None]:
        response = client.post("/api/predict?lang=zh", json={"image": value})
        assert response.status_code in (400, 422)
        assert not re.search("[一-鿿]", response.text)
    assert client.get("/api/stats?days=0").status_code == 422
    assert client.get("/api/guides/test").status_code == 404
    assert client.get("/openapi.json").status_code == 200


def test_existing_database(tmp_path):
    path = tmp_path / "existing.db"
    with sqlite3.connect(path) as conn:
        conn.execute("""CREATE TABLE recognition_log(id INTEGER PRIMARY KEY AUTOINCREMENT,
          label TEXT NOT NULL, display_name TEXT NOT NULL, category TEXT NOT NULL,
          confidence REAL NOT NULL, inference_ms REAL NOT NULL DEFAULT 0,
          created_at TEXT NOT NULL DEFAULT(datetime('now','localtime')))""")
        conn.execute(
            "INSERT INTO recognition_log(label,display_name,category,confidence) VALUES (?,?,?,?)",
            (LABEL, "八宝粥", "厨余垃圾", 0.95),
        )
    conn.close()
    for _ in range(2):
        with TestClient(create_app(Settings(db=path), Model())) as client:
            data = client.get("/api/stats").json()
            assert (
                data["total"] == 1
                and data["top_items"][0]["display_name"] == "Eight-treasure porridge"
            )
            assert (
                client.get("/api/stats?lang=zh").json()["top_items"][0]["display_name"]
                == "八宝粥"
            )
    with sqlite3.connect(path) as conn:
        assert conn.execute("SELECT display_name FROM recognition_log").fetchall() == [
            ("八宝粥",)
        ]
    conn.close()


def test_web_and_statistics_ranges(client):
    assert client.get("/api/health").json()["status"] == "ok"
    for url in (
        "/",
        "/stats",
        "/static/app.js",
        "/static/style.css",
        "/static/names.js",
    ):
        response = client.get(url)
        assert response.status_code == 200 and response.content
    file = BytesIO()
    Image.new("RGB", (16, 16)).save(file, "JPEG")
    image = base64.b64encode(file.getvalue()).decode()
    result = client.post("/api/predict", json={"image": image}).json()
    assert result["confidence"] == result["top_predictions"][0]["score"] == 89
    assert result["guide"]["tips"]
    for days in (1, 7, 14, 30, 90, 365):
        data = client.get(f"/api/stats?days={days}").json()
        assert data["total"] == data["daily"][0]["count"] == 1
        assert data["top_items"][0]["label"] == result["label"]
        assert data["category_info"][result["category"]]["color"]
