import os

# Must be set before the app is imported. Tests use an in-memory-style SQLite file, never MySQL.
os.environ.setdefault("JWT_SECRET", "test-secret-not-for-production-use-0123456789")
os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")
os.environ.setdefault("APP_ENV", "test")

import pytest
from fastapi.testclient import TestClient

from app.database import Base, SessionLocal, engine
from app.main import app
from app.services import code_execution
from app.services.code_execution import ExecResult
from app.utils.ratelimit import auth_limiter, run_limiter


@pytest.fixture(autouse=True)
def fresh_db():
    import app.models  # noqa: F401
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    auth_limiter.reset(); run_limiter.reset()
    yield


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def db():
    with SessionLocal() as s:
        yield s


@pytest.fixture
def fake_exec(monkeypatch):
    """Replace the Judge0 call. The fake 'interprets' the program text: it echoes a canned answer
    so the full submit pipeline (scoring, progression) runs without an execution service."""
    state = {"fn": lambda src, stdin: ExecResult("ok", "", "", "", 0.01, 100)}

    def fake(runtime, src, stdin="", time_limit=5.0, memory_limit_kb=128000, client=None):
        return state["fn"](src, stdin)

    monkeypatch.setattr("app.routers.exercises.execute", fake)
    monkeypatch.setattr("app.services.evaluation.execute", fake)
    return state


def register(client, name="Ada Lovelace", username="ada", email="ada@example.com", password="Passw0rdx"):
    r = client.post("/api/auth/register", json={
        "full_name": name, "username": username, "email": email, "password": password, "confirm_password": password})
    return r


def auth_headers(client, **kw):
    r = register(client, **kw)
    assert r.status_code == 201, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
