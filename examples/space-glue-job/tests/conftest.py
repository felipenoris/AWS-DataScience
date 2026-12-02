from __future__ import annotations

import json
from pathlib import Path

import pytest
from fakes import VALUES


@pytest.fixture
def values_file(tmp_path: Path) -> Path:
    """space_values.json as the space writes it."""
    path = tmp_path / "space_values.json"
    path.write_text(json.dumps(VALUES), encoding="utf-8")
    return path
