import os
from pathlib import Path

import pytest

from minisweagent.run.utilities.config import configure_llm_log_dir


def _clear_log_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in (
        "MSWEA_LLM_LOG_ENABLED",
        "MSWEA_LLM_LOG_DIR",
        "MSWEA_LLM_LOG_SESSION",
    ):
        monkeypatch.delenv(name, raising=False)


def test_accept_default_log_directory(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    _clear_log_environment(monkeypatch)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "minisweagent.run.utilities.config.prompt",
        lambda *args, **kwargs: kwargs["default"],
    )

    selected = configure_llm_log_dir(interactive=True)

    expected = tmp_path / "llm_exchanges"
    assert selected == expected
    assert os.environ["MSWEA_LLM_LOG_DIR"] == str(expected)


def test_override_configured_log_directory(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    _clear_log_environment(monkeypatch)
    old_dir = tmp_path / "old"
    new_dir = tmp_path / "new"
    monkeypatch.setenv("MSWEA_LLM_LOG_DIR", str(old_dir))
    monkeypatch.setattr(
        "minisweagent.run.utilities.config.prompt",
        lambda *args, **kwargs: str(new_dir),
    )

    selected = configure_llm_log_dir(interactive=True)

    assert selected == new_dir
    assert os.environ["MSWEA_LLM_LOG_DIR"] == str(new_dir)


def test_reject_file_as_log_directory(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    _clear_log_environment(monkeypatch)
    invalid = tmp_path / "not-a-directory"
    invalid.write_text("file")
    selected_dir = tmp_path / "logs"
    responses = iter((str(invalid), str(selected_dir)))
    monkeypatch.setattr(
        "minisweagent.run.utilities.config.prompt",
        lambda *args, **kwargs: next(responses),
    )

    selected = configure_llm_log_dir(interactive=True)

    assert selected == selected_dir
    assert os.environ["MSWEA_LLM_LOG_DIR"] == str(selected_dir)


def test_explicit_disable_skips_prompt(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    _clear_log_environment(monkeypatch)
    monkeypatch.setenv("MSWEA_LLM_LOG_ENABLED", "off")
    monkeypatch.setenv("MSWEA_LLM_LOG_DIR", str(tmp_path / "logs"))

    def fail_prompt(*args, **kwargs):
        raise AssertionError("prompt should not be called when logging is disabled")

    monkeypatch.setattr("minisweagent.run.utilities.config.prompt", fail_prompt)

    assert configure_llm_log_dir(interactive=True) is None


def test_noninteractive_run_uses_effective_path_without_prompt(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    _clear_log_environment(monkeypatch)
    configured = tmp_path / "configured"
    monkeypatch.setenv("MSWEA_LLM_LOG_DIR", str(configured))

    def fail_prompt(*args, **kwargs):
        raise AssertionError("prompt should not be called in a non-interactive run")

    monkeypatch.setattr("minisweagent.run.utilities.config.prompt", fail_prompt)

    assert configure_llm_log_dir(interactive=False) == configured
    assert os.environ["MSWEA_LLM_LOG_DIR"] == str(configured)
