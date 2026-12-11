import tempfile
from pathlib import Path

import pytest


@pytest.fixture
def db_path():
    with tempfile.TemporaryDirectory() as directory:
        yield Path(directory) / "test.sqlite3"
