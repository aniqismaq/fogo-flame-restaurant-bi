"""Fail-fast schema validator checking raw CSVs against validation_rules.yaml."""
from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pandas as pd

from python.utils.config_loader import load_validation_rules


class SchemaValidationError(ValueError):
    """Raised when an incoming raw file violates required column contracts."""


def validate_file_schema(domain: str, file_path: Path) -> List[str]:
    """Validate header columns of a CSV file without loading the full table."""
    rules = load_validation_rules()["schema_rules"]
    if domain not in rules:
        raise SchemaValidationError(f"Unknown domain '{domain}' not in validation_rules.yaml")

    required_cols = rules[domain]["required_columns"]
    header_cols = list(pd.read_csv(file_path, nrows=0).columns)
    missing = [c for c in required_cols if c not in header_cols]
    if missing:
        raise SchemaValidationError(
            f"[{domain}] Missing required columns in {file_path.name}: {missing}"
        )
    return header_cols


def validate_all_schemas(discovered_files: Dict[str, Path]) -> Dict[str, List[str]]:
    """Validate schemas for all discovered raw domain files."""
    validated: Dict[str, List[str]] = {}
    for domain, path in discovered_files.items():
        validated[domain] = validate_file_schema(domain, path)
    return validated
