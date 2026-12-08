"""Shared fixtures for the PDO-lesion test suite."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from pdo_lesion.utils.config import DataConfig  # noqa: E402


@pytest.fixture
def data_cfg_64() -> DataConfig:
    return DataConfig(
        image_size=64,
        train_size=64,
        val_size=32,
        test_size=32,
        ood_size=32,
        lesion_prob=0.85,
        max_lesions=3,
        distractor_prob=0.7,
        split_seed_bases={"train": 100003, "val": 200003, "test": 300003, "ood": 400003},
        cache_dir=".cache/pdo_lesion_test",
    )


@pytest.fixture
def data_cfg_128() -> DataConfig:
    return DataConfig(
        image_size=128,
        train_size=16,
        val_size=8,
        test_size=8,
        ood_size=8,
        cache_dir=".cache/pdo_lesion_test",
    )
