from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "artifacts" / "baseline_tfidf_logreg.joblib"


@pytest.fixture(scope="module")
def client():
    assert MODEL.exists(), "Run python eval/train_baseline.py first"
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("MODEL_PATH", str(MODEL))
        mp.setenv("IMAGE_DIR", str(ROOT / "data" / "images" / "originals"))
        with TestClient(app) as c:
            yield c


@pytest.mark.parametrize("script,text", [
    ("ar", "محلنا يفتح كل يوم من الثامنة صباحا"),
    ("arabizi", "Chnowa el jaw lyoum fi sidi bouzid ya s7ab"),
    ("fr", "Le service était très lent hier soir"),
])
def test_moderate_text(client, script, text):
    response = client.post("/moderate/text", json={"text": text})
    assert response.status_code == 200
    body = response.json()
    assert body["script"] == script
    assert body["label"] == max(body["probabilities"], key=body["probabilities"].get)
    assert body["confidence"] == max(body["probabilities"].values())
    assert sum(body["probabilities"].values()) == pytest.approx(1, abs=0.01)


@pytest.mark.parametrize("payload", [{"text": ""}, {"text": "  \n "}, {}])
def test_empty_text_is_422(client, payload):
    assert client.post("/moderate/text", json=payload).status_code == 422


def test_known_image_is_reused(client):
    path = ROOT / "data" / "images" / "originals" / "img01.png"
    body = client.post("/moderate/image", files={"file": path.read_bytes()}).json()
    assert body["reused"] is True and body["distance"] == 0
    assert body["needs_review"] is True


def test_bad_image_is_422(client):
    response = client.post("/moderate/image", files={"file": b"not an image"})
    assert response.status_code == 422


@pytest.mark.parametrize("content", [None, b"not a model"])
def test_bad_model_stops_startup(tmp_path, monkeypatch, content):
    path = tmp_path / "model.joblib"
    if content:
        path.write_bytes(content)
    monkeypatch.setenv("MODEL_PATH", str(path))
    with pytest.raises(RuntimeError, match="Cannot load model"):
        with TestClient(app):
            pass


@pytest.mark.parametrize("text", [
    "Ab3ath 20dt lel 22 333 444 tawa",
    "Payez les frais sur www.example.com",
    "ابعث 10 دنانير للرقم [NUM]",
])
def test_rules_catch_money_requests(client, text):
    body = client.post("/moderate/text", json={"text": text}).json()
    assert body["step"] == "rules"
    assert body["label"] == "scam_or_fraud"


def test_phone_number_alone_is_not_flagged_by_rules(client):
    body = client.post("/moderate/text", json={"text": "Commandez au 22 333 444"}).json()
    assert body["step"] != "rules"
