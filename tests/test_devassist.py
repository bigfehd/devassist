"""Tests for devassist."""

import pytest

from devassist.config import (
    load_config,
    save_config,
    get_config_value,
    set_config_value,
    get_default_model,
)
from devassist.core import get_api_key, read_file
from devassist.rate_limiter import RateLimiter, is_rate_limited, record_call, reset
from devassist.db import init_db, save_conversation, get_session_history


@pytest.fixture
def temp_config_dir(tmp_path, monkeypatch):
    """Create a temporary config directory."""
    config_dir = tmp_path / ".devassist"
    config_dir.mkdir()
    monkeypatch.setenv("HOME", str(tmp_path))
    return config_dir


@pytest.fixture
def temp_api_key(monkeypatch):
    """Set a temporary API key."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-api-key-123")


class TestConfig:
    """Test configuration management."""

    def test_config_save_and_load(self, temp_config_dir):
        """Test saving and loading config."""
        config = {"model": "claude-opus-4-1-20250805"}
        save_config(config)

        loaded = load_config()
        assert loaded["model"] == "claude-opus-4-1-20250805"

    def test_config_value_get_set(self, temp_config_dir):
        """Test getting and setting individual config values."""
        set_config_value("model", "test-model")
        value = get_config_value("model")
        assert value == "test-model"

    def test_default_model(self, temp_config_dir):
        """Test getting default model."""
        model = get_default_model()
        assert model == "claude-sonnet-4-20250514"

    def test_config_default_value(self, temp_config_dir):
        """Test getting config with default value."""
        value = get_config_value("nonexistent", "default")
        assert value == "default"


class TestCore:
    """Test core functionality."""

    def test_missing_api_key(self, monkeypatch):
        """Test helpful error when API key is missing."""
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

        with pytest.raises(SystemExit):
            get_api_key()

    def test_api_key_present(self, temp_api_key):
        """Test getting API key when present."""
        key = get_api_key()
        assert key == "test-api-key-123"

    def test_read_file_exists(self, tmp_path):
        """Test reading an existing file."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("Hello, World!")

        content = read_file(str(test_file))
        assert content == "Hello, World!"

    def test_read_file_not_exists(self):
        """Test reading a non-existent file."""
        with pytest.raises(SystemExit):
            read_file("/nonexistent/file.txt")


class TestRateLimiter:
    """Test rate limiting."""

    def test_rate_limiter_init(self):
        """Test rate limiter initialization."""
        limiter = RateLimiter(max_calls=5, time_window=60)
        assert limiter.max_calls == 5
        assert limiter.time_window == 60

    def test_rate_limiter_not_limited(self):
        """Test rate limiter when not limited."""
        reset()
        assert not is_rate_limited()

    def test_rate_limiter_limited(self):
        """Test rate limiting after max calls."""
        reset()

        for _ in range(10):
            record_call()

        assert is_rate_limited()

    def test_rate_limiter_reset(self):
        """Test resetting rate limiter."""
        reset()

        for _ in range(10):
            record_call()

        assert is_rate_limited()

        reset()
        assert not is_rate_limited()


class TestDatabase:
    """Test SQLite database."""

    def test_init_db(self, temp_config_dir):
        """Test database initialization."""
        init_db()

        db_path = temp_config_dir / "history.db"
        assert db_path.exists()

    def test_save_conversation(self, temp_config_dir):
        """Test saving conversation."""
        init_db()

        save_conversation(
            session_id="test-session",
            user_message="Hello",
            ai_response="Hi there!",
            tokens_used=10,
            model="claude-sonnet-4-20250514",
        )

        history = get_session_history("test-session")
        assert len(history) == 1
        assert history[0]["user_message"] == "Hello"

    def test_get_session_history(self, temp_config_dir):
        """Test getting session history."""
        init_db()

        save_conversation(
            session_id="test-session-2",
            user_message="Question 1",
            ai_response="Answer 1",
            tokens_used=5,
            model="claude-sonnet-4-20250514",
        )

        save_conversation(
            session_id="test-session-2",
            user_message="Question 2",
            ai_response="Answer 2",
            tokens_used=8,
            model="claude-sonnet-4-20250514",
        )

        history = get_session_history("test-session-2")
        assert len(history) == 2


class TestCLIStructure:
    """Test CLI basic structure."""

    def test_cli_imports(self):
        """Test that CLI imports successfully."""
        from devassist.cli import main
        assert main is not None

    def test_commands_exist(self):
        """Test that all commands exist and are callable."""
        from devassist import cli
        assert callable(cli.main)
        # Just verify the module loads without errors
        assert hasattr(cli, 'ask')
        assert hasattr(cli, 'review')
        assert hasattr(cli, 'commit')
        assert hasattr(cli, 'summarise')
        assert hasattr(cli, 'chat')

