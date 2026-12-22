"""Tests for what happens when the app starts."""

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Runs in a new Python process. In this one, other tests have already imported
# the models, which would hide a missing import in main.py.
START_APP = """
import sys
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect
from app import main

# Point startup at a temporary file so the real events.db is not touched.
main.engine = create_engine(f"sqlite:///{sys.argv[1]}")

# "with" runs the app's startup and shutdown.
with TestClient(main.app):
    print(inspect(main.engine).get_table_names())
"""


def test_starting_the_app_creates_the_tables(tmp_path):
    result = subprocess.run(
        [sys.executable, "-c", START_APP, str(tmp_path / "startup.db")],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "['events', 'users']"
