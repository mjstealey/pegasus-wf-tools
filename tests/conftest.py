"""Shared test fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def fixtures_dir() -> Path:
    return FIXTURES_DIR


@pytest.fixture
def diamond_dir() -> Path:
    return FIXTURES_DIR / "diamond"


@pytest.fixture
def pipeline_dir() -> Path:
    return FIXTURES_DIR / "pipeline"


@pytest.fixture
def split_dir() -> Path:
    return FIXTURES_DIR / "split"


@pytest.fixture
def merge_dir() -> Path:
    return FIXTURES_DIR / "merge"


@pytest.fixture
def minimal_dir() -> Path:
    return FIXTURES_DIR / "minimal"


@pytest.fixture
def invalid_dir() -> Path:
    return FIXTURES_DIR / "invalid"
