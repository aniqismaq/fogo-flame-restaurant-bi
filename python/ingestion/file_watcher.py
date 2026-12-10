"""Incoming raw file discovery & inventory module."""
from __future__ import annotations

from pathlib import Path
from typing import Dict, List

from python.utils.config_loader import load_settings, load_validation_rules, resolve_path


def discover_raw_files(drop_dir: Path | None = None) -> Dict[str, Path]:
    """Discover raw CSV files matching configured domains."""
    settings = load_settings()
    rules = load_validation_rules()
    target_dir = drop_dir if drop_dir is not None else resolve_path(settings["paths"]["raw_dir"])

    if not target_dir.exists():
        raise FileNotFoundError(f"Raw/drop directory does not exist: {target_dir}")

    expected_domains = list(rules.get("schema_rules", {}).keys())
    found: Dict[str, Path] = {}
    for domain in expected_domains:
        candidate = target_dir / f"{domain}.csv"
        if candidate.exists():
            found[domain] = candidate
    return found


def list_missing_domains(found: Dict[str, Path]) -> List[str]:
    """Return any schema_rules domains not present in discovered files."""
    rules = load_validation_rules()
    expected = list(rules.get("schema_rules", {}).keys())
    return [d for d in expected if d not in found]
