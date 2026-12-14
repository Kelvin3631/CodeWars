import httpx
import pytest

from app.config import Settings
from app.services.ai_tutor import AITutorUnavailable, _chat_completions_url, _extract_feedback, generate_feedback


def test_gemini_chat_completions_url():
    assert _chat_completions_url("https://generativelanguage.googleapis.com/v1beta/openai/") == (
        "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
    )
    assert _chat_completions_url("https://example.test/v1/chat/completions") == (
        "https://example.test/v1/chat/completions"
    )


def test_extract_feedback_validates_response():
    assert _extract_feedback({"choices": [{"message": {"content": "  Good work  "}}]}) == "Good work"
    with pytest.raises(ValueError):
        _extract_feedback({"choices": []})


def test_missing_ai_key_is_reported(monkeypatch):
    monkeypatch.setattr(
        "app.services.ai_tutor.get_settings",
        lambda: Settings(jwt_secret="test-secret", ai_api_key=""),
    )
    with pytest.raises(AITutorUnavailable, match="AI_API_KEY"):
        generate_feedback(
            language="Python", exercise_title="Test", description="", instructions="",
            source_code="print(1)", status="passed", score=100, passed_tests=1,
            total_tests=1, compile_output="", error_output="", visible_failures=[],
        )


def test_provider_401_gives_actionable_error(monkeypatch):
    settings = Settings(
        jwt_secret="test-secret", ai_api_key="fake-key",
        ai_base_url="https://generativelanguage.googleapis.com/v1beta/openai",
        ai_model="gemini-2.5-flash",
    )
    monkeypatch.setattr("app.services.ai_tutor.get_settings", lambda: settings)

    class FakeClient:
        def __init__(self, **kwargs):
            pass
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def post(self, *args, **kwargs):
            request = httpx.Request("POST", "https://example.test/chat/completions")
            response = httpx.Response(401, request=request, text="invalid api key")
            return response

    monkeypatch.setattr("app.services.ai_tutor.httpx.Client", FakeClient)
    with pytest.raises(AITutorUnavailable, match="AI_API_KEY"):
        generate_feedback(
            language="Python", exercise_title="Test", description="", instructions="",
            source_code="print(1)", status="passed", score=100, passed_tests=1,
            total_tests=1, compile_output="", error_output="", visible_failures=[],
        )
