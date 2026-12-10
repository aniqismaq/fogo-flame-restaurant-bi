"""YAML configuration loader and workspace path resolver."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def get_project_root() -> Path:
    """Return the root path of the project workspace."""
    return PROJECT_ROOT


def load_yaml_config(relative_path: str) -> Dict[str, Any]:
    """Load a YAML file relative to the project root."""
    path = PROJECT_ROOT / relative_path
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")
    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    return data or {}


def load_settings() -> Dict[str, Any]:
    """Load config/settings.yaml."""
    return load_yaml_config("config/settings.yaml")


def load_source_mapping() -> Dict[str, Any]:
    """Load config/source_mapping.yaml."""
    return load_yaml_config("config/source_mapping.yaml")


def load_validation_rules() -> Dict[str, Any]:
    """Load config/validation_rules.yaml."""
    return load_yaml_config("config/validation_rules.yaml")


def resolve_path(relative_or_abs: str | Path) -> Path:
    """Resolve a path relative to PROJECT_ROOT unless already absolute."""
    p = Path(relative_or_abs)
    return p if p.is_absolute() else PROJECT_ROOT / p
