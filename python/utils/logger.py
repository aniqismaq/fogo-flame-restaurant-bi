"""Structured console and file logger for the Fogo & Flame BI pipeline."""
from __future__ import annotations

import logging
import sys
from pathlib import Path

from python.utils.config_loader import get_project_root


def get_logger(name: str, run_id: str | None = None, level: int = logging.INFO) -> logging.Logger:
    """Return a configured logger writing to stdout and outputs/logs/."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(level)
    fmt = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(fmt)
    logger.addHandler(stream_handler)

    log_dir = get_project_root() / "outputs" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_name = f"pipeline_{run_id}.log" if run_id else "pipeline_latest.log"
    file_handler = logging.FileHandler(Path(log_dir) / log_name, encoding="utf-8")
    file_handler.setFormatter(fmt)
    logger.addHandler(file_handler)

    logger.propagate = False
    return logger
