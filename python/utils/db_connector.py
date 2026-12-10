"""DuckDB database connector and SQL execution helpers with cloud cold-start bootstrap."""
from __future__ import annotations

import os
import tempfile
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Generator, Iterable

import duckdb
import pandas as pd

from python.utils.config_loader import load_settings, resolve_path

_BOOTSTRAP_LOCK = threading.Lock()
_ACTIVE_DB_PATH: Path | None = None


def _can_write_dir(directory: Path) -> bool:
    try:
        directory.mkdir(parents=True, exist_ok=True)
        probe = directory / ".write_test"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        return True
    except OSError:
        return False


def ensure_warehouse_ready(force_path: Path | None = None) -> Path:
    """Return a ready DuckDB path, bootstrapping from Parquet exports on cold cloud boot."""
    global _ACTIVE_DB_PATH
    if force_path is None and _ACTIVE_DB_PATH is not None and _ACTIVE_DB_PATH.exists():
        return _ACTIVE_DB_PATH

    settings = load_settings()
    configured_path = force_path if force_path is not None else resolve_path(settings["paths"]["duckdb_path"])
    if configured_path.exists() and configured_path.stat().st_size > 0:
        if force_path is None:
            _ACTIVE_DB_PATH = configured_path
        return configured_path

    with _BOOTSTRAP_LOCK:
        if force_path is None and _ACTIVE_DB_PATH is not None and _ACTIVE_DB_PATH.exists():
            return _ACTIVE_DB_PATH

        target_path = configured_path
        if not _can_write_dir(target_path.parent):
            target_path = Path(tempfile.gettempdir()) / "fogo_flame_bi.duckdb"

        if not target_path.exists() or target_path.stat().st_size == 0:
            export_dir = resolve_path(settings["paths"]["powerbi_export_dir"])
            views_dir = resolve_path(settings["paths"]["views_dir"])
            parquet_files = sorted(export_dir.glob("*.parquet"))
            if not parquet_files:
                raise FileNotFoundError(
                    f"Neither DuckDB ({configured_path}) nor Parquet exports ({export_dir}) exist."
                )
            tmp_build = target_path.with_suffix(".duckdb.tmp")
            if tmp_build.exists():
                tmp_build.unlink()
            conn = duckdb.connect(str(tmp_build), read_only=False)
            try:
                conn.execute("SET memory_limit='768MB'")
                for pq in parquet_files:
                    tbl = pq.stem
                    pq_posix = pq.as_posix()
                    conn.execute(f"CREATE OR REPLACE TABLE {tbl} AS SELECT * FROM read_parquet('{pq_posix}')")
                execute_sql_files(conn, views_dir.glob("*.sql"))
            finally:
                conn.close()
            if target_path.exists():
                target_path.unlink()
            os.replace(tmp_build, target_path)

        if force_path is None:
            _ACTIVE_DB_PATH = target_path
        return target_path


def get_db_path() -> Path:
    """Return the configured (or bootstrapped) DuckDB file path."""
    settings = load_settings()
    configured = resolve_path(settings["paths"]["duckdb_path"])
    if configured.exists():
        return configured
    return ensure_warehouse_ready()


@contextmanager
def get_connection(read_only: bool = False) -> Generator[duckdb.DuckDBPyConnection, None, None]:
    """Context manager yielding a DuckDB connection."""
    if read_only:
        db_path = ensure_warehouse_ready()
    else:
        settings = load_settings()
        db_path = resolve_path(settings["paths"]["duckdb_path"])
        db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = duckdb.connect(str(db_path), read_only=read_only)
    try:
        yield conn
    finally:
        conn.close()


def execute_sql_file(conn: duckdb.DuckDBPyConnection, sql_path: Path) -> None:
    """Execute a SQL script file against an open DuckDB connection."""
    if not sql_path.exists():
        raise FileNotFoundError(f"SQL file not found: {sql_path}")
    sql_text = sql_path.read_text(encoding="utf-8")
    conn.execute(sql_text)


def execute_sql_files(conn: duckdb.DuckDBPyConnection, paths: Iterable[Path]) -> None:
    """Execute multiple SQL files in sequence."""
    for path in sorted(paths):
        execute_sql_file(conn, path)


def query_df(sql: str, params: list | None = None, read_only: bool = True) -> pd.DataFrame:
    """Run a read-only SQL query and return a pandas DataFrame."""
    with get_connection(read_only=read_only) as conn:
        if params:
            return conn.execute(sql, params).df()
        return conn.execute(sql).df()
