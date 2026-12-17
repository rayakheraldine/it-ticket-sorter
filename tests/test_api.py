from fastapi.testclient import TestClient
from src import api, classifier
from src.schema import TicketLabel

client = TestClient(api.app)

def test_classify_ok(monkeypatch):
    fake = TicketLabel(category="Hardware", priority="P3", team="Desktop Support")
    monkeypatch.setattr(classifier, "classify", lambda text, dept, vip: fake)

    r = client.post("/classify", json={"text": "laptop slow", "dept": "Sales", "vip": False})

    assert r.status_code == 200
    assert r.json()["category"] == "Hardware"

def test_empty_text_returns_422():
    r = client.post("/classify", json={"text": "", "dept": "Sales", "vip": False})
    assert r.status_code == 422

def test_classifier_failure_returns_503(monkeypatch):
    def fake(text, dept, vip):
        raise classifier.ClassificationError("boom")
    monkeypatch.setattr(classifier, "classify", fake)

    r = client.post("/classify", json={"text": "laptop slow", "dept": "Sales", "vip": False})

    assert r.status_code == 503
    assert "boom" not in r.text