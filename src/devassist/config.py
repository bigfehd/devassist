"""Configuration management for devassist."""

import json
from pathlib import Path
from typing import Any


def get_config_dir() -> Path:
    """Get the devassist config directory."""
    config_dir = Path.home() / ".devassist"
    config_dir.mkdir(exist_ok=True)
    return config_dir


def get_config_file() -> Path:
    """Get the config file path."""
    return get_config_dir() / "config.json"


def load_config() -> dict[str, Any]:
    """Load configuration from file."""
    config_file = get_config_file()
    if config_file.exists():
        with open(config_file, "r") as f:
            return json.load(f)
    return {}


def save_config(config: dict[str, Any]) -> None:
    """Save configuration to file."""
    config_file = get_config_file()
    with open(config_file, "w") as f:
        json.dump(config, f, indent=2)


def get_config_value(key: str, default: Any = None) -> Any:
    """Get a config value."""
    config = load_config()
    return config.get(key, default)


def set_config_value(key: str, value: Any) -> None:
    """Set a config value."""
    config = load_config()
    config[key] = value
    save_config(config)


def get_default_model() -> str:
    """Get the default model from config."""
    return get_config_value("model", "claude-sonnet-4-20250514")


def set_default_model(model: str) -> None:
    """Set the default model in config."""
    set_config_value("model", model)
