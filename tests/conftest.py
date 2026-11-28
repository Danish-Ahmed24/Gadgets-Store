"""Pytest fixtures: isolated temporary SQLite DB and FastAPI TestClient."""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

import pytest
from fastapi.testclient import TestClient

from backend.database import init_db, set_db_path
from backend.main import app
from backend.seed import reset_to_base_state


@pytest.fixture()
def client(tmp_path: Path) -> Iterator[TestClient]:
    """Isolated TestClient initialized cleanly at Base State BS-1."""
    db_file = tmp_path / "test_store.db"
    set_db_path(db_file)

    init_db()
    reset_to_base_state("BS-1")

    with TestClient(app) as tc:
        yield tc

    set_db_path(None)
