"""Pytest fixtures: isolated temporary SQLite DB and FastAPI TestClient."""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

import pytest
from fastapi.testclient import TestClient

from backend import bugs_config
from backend.database import init_db, set_db_path
from backend.main import app
from backend.seed import reset_to_base_state


@pytest.fixture()
def client(tmp_path: Path) -> Iterator[TestClient]:
    """Clean client with all Build v1.0 bugs disabled (verifies FR-1..FR-19 compliance)."""
    db_file = tmp_path / "test_store.db"
    set_db_path(db_file)
    orig_flags = bugs_config.get_bug_flags()
    bugs_config.set_bug_flags(bug_01=False, bug_02=False, bug_03=False)

    init_db()
    reset_to_base_state("BS-1")

    with TestClient(app) as tc:
        yield tc

    bugs_config.set_bug_flags(
        bug_01=orig_flags["BUG-01"],
        bug_02=orig_flags["BUG-02"],
        bug_03=orig_flags["BUG-03"],
    )
    set_db_path(None)


@pytest.fixture()
def client_v1_bugs(tmp_path: Path) -> Iterator[TestClient]:
    """Client with all 3 Build v1.0 seeded defects enabled."""
    db_file = tmp_path / "test_store_v1.db"
    set_db_path(db_file)
    orig_flags = bugs_config.get_bug_flags()
    bugs_config.set_bug_flags(bug_01=True, bug_02=True, bug_03=True)

    init_db()
    reset_to_base_state("BS-1")

    with TestClient(app) as tc:
        yield tc

    bugs_config.set_bug_flags(
        bug_01=orig_flags["BUG-01"],
        bug_02=orig_flags["BUG-02"],
        bug_03=orig_flags["BUG-03"],
    )
    set_db_path(None)
