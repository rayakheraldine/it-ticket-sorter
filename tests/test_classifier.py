import pytest
from src import classifier
from src.classifier import classify,ClassificationError
from google.genai import errors

VALID = '{"category": "Software & Apps", "base_priority": "P2", "has_deadline": false, "reasoning": "Excel crashes for one user"}'
class FakeResponse:
    def __init__(self, text):
        self.text = text          

def test_retries_then_succeeds(monkeypatch):
    replies = ["not json", "not json", VALID]   
    calls = []

    def fake_generate_content(**kwargs):
        calls.append(1)
        return FakeResponse(replies[len(calls) - 1])

    monkeypatch.setattr(classifier.client.models, "generate_content", fake_generate_content)
    monkeypatch.setattr(classifier.time, "sleep", lambda s: None)   

    label = classifier.classify("Excel crashes", "Finance", vip=False)

    assert len(calls) == 3
    assert label.priority == "P2"


def test_always_bad_json_raises(monkeypatch):
    calls = []

    def fake_generate_content(**kwargs):
        calls.append(1)
        return FakeResponse("bad json")          

    monkeypatch.setattr(classifier.client.models, "generate_content", fake_generate_content)
    monkeypatch.setattr(classifier.time, "sleep", lambda s: None)

    with pytest.raises(ClassificationError):              # which error does classify() raise at the end?
        classifier.classify("Excel crashes", "Finance", vip=False)

    assert len(calls) == 3           

def test_bad_key_fails_immediately(monkeypatch):
    calls = []

    def fake_generate_content(**kwargs):
        calls.append(1)
        raise errors.ClientError(401, {"error": {"message": "bad key"}})

    monkeypatch.setattr(classifier.client.models, "generate_content", fake_generate_content)
    monkeypatch.setattr(classifier.time, "sleep", lambda s: None)

    with pytest.raises(errors.ClientError):              # hint: your code re-raises the original
        classifier.classify("Excel crashes", "Finance", vip=False)

    assert len(calls) == 1
