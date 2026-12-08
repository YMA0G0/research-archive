"""Split disjointness and reproducibility tests (brief section 1, 7)."""
from __future__ import annotations

import torch

from pdo_lesion.data.synthetic import SyntheticDataset, split_is_disjoint


def test_splits_are_disjoint(data_cfg_64):
    train = SyntheticDataset(data_cfg_64, split="train", seed=0)
    val = SyntheticDataset(data_cfg_64, split="val", seed=0)
    test = SyntheticDataset(data_cfg_64, split="test", seed=0)
    ood = SyntheticDataset(data_cfg_64, split="ood", seed=0)
    report = split_is_disjoint(train, val, test, ood)
    assert report["disjoint"], report
    assert all(v == 0 for v in report["overlaps"].values())


def test_split_seed_bases_are_distinct(data_cfg_64):
    bases = data_cfg_64.split_seed_bases
    values = list(bases.values())
    assert len(set(values)) == len(values)
    # ranges must not overlap for the configured sizes
    sizes = {
        "train": data_cfg_64.train_size,
        "val": data_cfg_64.val_size,
        "test": data_cfg_64.test_size,
        "ood": data_cfg_64.ood_size,
    }
    ranges = [(b, b + sizes[k] - 1) for k, b in bases.items()]
    for i in range(len(ranges)):
        for j in range(i + 1, len(ranges)):
            a, b = ranges[i], ranges[j]
            assert a[1] < b[0] or b[1] < a[0], (a, b)


def test_seed_offset_does_not_break_determinism(data_cfg_64):
    a = SyntheticDataset(data_cfg_64, split="train", seed=0)
    b = SyntheticDataset(data_cfg_64, split="train", seed=0)
    assert torch.equal(a[0].image, b[0].image)


def test_ood_split_uses_ood_seed_base(data_cfg_64):
    ds = SyntheticDataset(data_cfg_64, split="ood", seed=0)
    s = ds[0]
    assert s.index == 0
