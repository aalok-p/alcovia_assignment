import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

@pytest.fixture(autouse=True)
def log(monkeypatch, tmp_path):
    monkeypatch.setenv("ALCOVIA_ACTIONS_LOG", str(tmp_path / "actions_log.jsonl"))

@pytest.fixture
def client(log):
    with TestClient(app) as test_client:
        test_client.post("/reset")
        yield test_client
        test_client.post("/reset")

@pytest.fixture
def post(client):
    def send(tool, caller_id, role, args):
        return client.post(
            f"/tools/{tool}",
            json={"caller_id": caller_id, "role": role, "args": args}
        ).json()
    return send

@pytest.fixture
def call(post):
    def send(tool, caller_id, role, **args):
        return post(tool, caller_id, role, args)
    return send

@pytest.fixture(scope="session")
def samples():
    calls = json.loads((DATA_DIR / "sample_calls.json").read_text(encoding="utf-8"))
    return {sample["tool"]: sample for sample in calls}
