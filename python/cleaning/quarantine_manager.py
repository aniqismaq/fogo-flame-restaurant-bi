"""Quarantine manager writing every rejected row to data/rejected/."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Dict

import pandas as pd

from python.utils.config_loader import load_settings, resolve_path


class QuarantineManager:
    """Collects rejected records per domain and writes structured CSV audit logs."""

    def __init__(self, run_id: str) -> None:
        self.run_id = run_id
        settings = load_settings()
        self.rejected_dir: Path = resolve_path(settings["paths"]["rejected_dir"])
        self.rejected_dir.mkdir(parents=True, exist_ok=True)
        self.summary_counts: Dict[str, int] = {}

    def quarantine(
        self,
        domain: str,
        df_bad: pd.DataFrame,
        rule_id: str,
        reason: str,
    ) -> int:
        """Append rejected rows with metadata to data/rejected/<domain>_rejected_<run_id>.csv."""
        if df_bad.empty:
            return 0

        out = df_bad.copy()
        out["rule_id"] = rule_id
        out["rejection_reason"] = reason
        out["raw_row_number"] = out.index.to_numpy() + 2  # +2 accounts for 1-based CSV + header
        out["batch_id"] = self.run_id
        out["rejected_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        out_path = self.rejected_dir / f"{domain}_rejected_{self.run_id}.csv"
        if out_path.exists():
            prev = pd.read_csv(out_path, dtype=str)
            merged = pd.concat([prev, out.astype(str)], ignore_index=True)
            merged.to_csv(out_path, index=False)
        else:
            out.to_csv(out_path, index=False)

        self.summary_counts[domain] = self.summary_counts.get(domain, 0) + len(out)
        return len(out)
