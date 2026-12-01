"""Tests for the OpenAI wrapper, using a fake client (no network, no real key)."""
import pytest

from llm_client import DEFAULT_MODEL, load_llm, make_openai_llm


class FakeResponse:
    def __init__(self, text="ok", status="completed"):
        self.output_text = text
        self.status = status


class FakeClient:
    def __init__(self, response=None):
        self.response = response or FakeResponse()
        self.calls = []
        self.timeout = None

    def with_options(self, timeout):
        self.timeout = timeout
        return self

    @property
    def responses(self):
        return self

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return self.response


def test_request_keeps_instructions_and_input_separate():
    client = FakeClient()
    llm = make_openai_llm(client, "m1")
    assert llm("INSTR", '{"a": 1}', 4) == "ok"
    call = client.calls[0]
    assert call["instructions"] == "INSTR"
    assert call["input"] == '{"a": 1}'
    assert call["model"] == "m1"
    assert client.timeout == 4


def test_incomplete_response_raises():
    llm = make_openai_llm(FakeClient(FakeResponse("", status="incomplete")), "m1")
    with pytest.raises(RuntimeError):
        llm("i", "d", 5)


def test_no_key_means_template_only(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    llm, note = load_llm(use_env_file=False)
    assert llm is None
    assert "OFF" in note


def test_key_builds_llm_and_note_never_shows_key(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-secret")
    monkeypatch.delenv("OPENAI_MODEL", raising=False)
    llm, note = load_llm(use_env_file=False, client_factory=lambda key: FakeClient())
    assert llm is not None
    assert DEFAULT_MODEL in note
    assert "sk-secret" not in note


def test_model_can_be_overridden(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-x")
    monkeypatch.setenv("OPENAI_MODEL", "custom")
    client = FakeClient()
    llm, note = load_llm(use_env_file=False, client_factory=lambda key: client)
    llm("i", "d", 5)
    assert client.calls[0]["model"] == "custom"