from pathlib import Path

import pytest

from minisweagent.utils.llm_exchange_capture import LLMExchangeCapture


def _clear_log_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in (
        "MSWEA_LLM_LOG_ENABLED",
        "MSWEA_LLM_LOG_DIR",
        "MSWEA_LLM_LOG_SESSION",
    ):
        monkeypatch.delenv(name, raising=False)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (None, True),
        ("", True),
        ("1", True),
        ("true", True),
        ("YES", True),
        ("on", True),
        ("unexpected", True),
        ("0", False),
        ("false", False),
        ("NO", False),
        ("off", False),
    ],
)
def test_from_env_enabled_by_default(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    value: str | None,
    expected: bool,
) -> None:
    _clear_log_environment(monkeypatch)
    monkeypatch.chdir(tmp_path)
    if value is not None:
        monkeypatch.setenv("MSWEA_LLM_LOG_ENABLED", value)

    capture = LLMExchangeCapture.from_env("test-model")

    assert capture.enabled is expected
    if expected:
        assert capture.root is not None
        assert capture.root == tmp_path / "llm_exchanges"
        assert capture.session
    else:
        assert capture.root is None
        assert capture.session is None


def test_log_dir_selects_root_but_explicit_disable_wins(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    _clear_log_environment(monkeypatch)
    log_dir = tmp_path / "captured"
    monkeypatch.setenv("MSWEA_LLM_LOG_DIR", str(log_dir))

    capture = LLMExchangeCapture.from_env("test-model")
    assert capture.enabled is True
    assert capture.root == log_dir

    monkeypatch.setenv("MSWEA_LLM_LOG_ENABLED", "off")
    capture = LLMExchangeCapture.from_env("test-model")
    assert capture.enabled is False
    assert capture.root is None

    monkeypatch.setenv("MSWEA_LLM_LOG_ENABLED", "on")
    capture = LLMExchangeCapture.from_env("test-model")
    assert capture.enabled is True
    assert capture.root == log_dir
