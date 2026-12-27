"""Pytest session setup: ensure repository root is importable and demo DBs exist."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@pytest.fixture(scope="session", autouse=True)
def ensure_demo_dbs():
    from scripts.build_demo_dbs import build_all

    build_all()
