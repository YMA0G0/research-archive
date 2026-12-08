"""Tests for the synthetic data generator (brief section 1)."""
from __future__ import annotations

import numpy as np
import torch

from pdo_lesion.data.synthetic import (
    SyntheticDataset,
    SyntheticSample,
    collate_synthetic,
    generate_split,
    save_sample_grid,
)


def test_sample_shapes_and_dtypes(data_cfg_64):
    ds = SyntheticDataset(data_cfg_64, split="train", seed=0)
    s = ds[0]
    assert isinstance(s, SyntheticSample)
    assert s.image.shape == (1, 64, 64) and s.image.dtype == torch.float32
    assert s.mask.shape == (1, 64, 64) and s.mask.dtype == torch.float32
    assert s.label.dtype == torch.int64
    assert s.radius.shape == (data_cfg_64.max_lesions,)
    assert s.cnr.shape == (data_cfg_64.max_lesions,)
    assert s.lesion_centers.shape == (data_cfg_64.max_lesions, 2)
    assert s.distractor_type.shape == (4,)
    assert s.distractor_center.shape == (4, 2)
    assert s.distractor_radius.shape == (4,)
    assert s.distractor_mask.shape == (1, 64, 64)


def test_image_size_128(data_cfg_128):
    ds = SyntheticDataset(data_cfg_128, split="train", seed=0)
    s = ds[0]
    assert s.image.shape == (1, 128, 128)


def test_determinism_same_seed(data_cfg_64):
    ds = SyntheticDataset(data_cfg_64, split="train", seed=0)
    a, b = ds[3], ds[3]
    assert torch.equal(a.image, b.image)
    assert torch.equal(a.mask, b.mask)
    assert torch.equal(a.radius, b.radius)
    assert a.beta == b.beta


def test_different_index_differs(data_cfg_64):
    ds = SyntheticDataset(data_cfg_64, split="train", seed=0)
    a, b = ds[0], ds[1]
    assert not torch.equal(a.image, b.image)


def test_label_and_lesion_consistency(data_cfg_64):
    ds = SyntheticDataset(data_cfg_64, split="train", seed=0)
    for i in range(len(ds)):
        s = ds[i]
        has_lesion = bool((s.radius > 0).any())
        assert int(s.label) == int(has_lesion)
        if has_lesion:
            assert float(s.mask.max()) > 0.5
            assert float(s.cnr[s.radius > 0].min()) >= data_cfg_64.cnr_range[0]
            assert float(s.cnr[s.radius > 0].max()) <= data_cfg_64.cnr_range[1]
            assert float(s.radius[s.radius > 0].min()) >= data_cfg_64.lesion_radius_range[0]
            assert float(s.radius[s.radius > 0].max()) <= data_cfg_64.lesion_radius_range[1]
        else:
            assert float(s.mask.max()) == 0.0


def test_positive_fraction(data_cfg_64):
    ds = SyntheticDataset(data_cfg_64, split="train", seed=0)
    labels = [int(ds[i].label) for i in range(len(ds))]
    frac = float(np.mean(labels))
    # lesion_prob=0.85; allow generous sampling noise
    assert 0.6 < frac < 1.0


def test_distractors_present_and_typed(data_cfg_64):
    ds = SyntheticDataset(data_cfg_64, split="train", seed=0)
    counts = {1: 0, 2: 0, 3: 0}
    for i in range(len(ds)):
        s = ds[i]
        for t in s.distractor_type.tolist():
            if t > 0:
                counts[t] += 1
    assert sum(counts.values()) > 0
    # all three types should appear across a reasonably large sample
    assert all(v > 0 for v in counts.values()), counts


def test_distractor_local_contrast_b_vs_c(data_cfg_64):
    """Type (b) blobs must be locally non-anomalous; type (c) locally anomalous."""
    ds = SyntheticDataset(data_cfg_64, split="train", seed=0)
    contrast = {2: [], 3: []}
    for i in range(len(ds)):
        s = ds[i]
        img = s.image[0].numpy()
        yy, xx = np.mgrid[0 : img.shape[0], 0 : img.shape[1]]
        for j, t in enumerate(s.distractor_type.tolist()):
            if t not in (2, 3):
                continue
            cx, cy = s.distractor_center[j].tolist()
            r = float(s.distractor_radius[j])
            blob = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) <= r
            bg = (np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) <= 3 * r) & ~blob
            if blob.sum() and bg.sum():
                contrast[t].append(float(img[blob].mean() - img[bg].mean()))
    assert len(contrast[2]) > 3 and len(contrast[3]) > 3
    assert np.mean(contrast[2]) < 0.03, np.mean(contrast[2])
    assert np.mean(contrast[3]) > 0.05, np.mean(contrast[3])
    assert np.mean(contrast[3]) > np.mean(contrast[2])


def test_distractor_mask_excludes_lesions(data_cfg_64):
    ds = SyntheticDataset(data_cfg_64, split="train", seed=0)
    for i in range(len(ds)):
        s = ds[i]
        if float(s.distractor_mask.max()) > 0:
            hard_lesion = (s.mask > 0.5).to(torch.float32)
            overlap = float((s.distractor_mask * hard_lesion).max())
            assert overlap == 0.0


def test_ood_parameters_differ(data_cfg_64):
    ds = SyntheticDataset(data_cfg_64, split="ood", seed=0)
    s = ds[0]
    assert s.noise_sigma == data_cfg_64.ood_noise_sigma
    radii = [float(r) for r in s.radius if r > 0]
    if radii:
        assert min(radii) >= data_cfg_64.ood_radius_range[0]


def test_collate_batch(data_cfg_64):
    ds = SyntheticDataset(data_cfg_64, split="train", seed=0)
    batch = collate_synthetic([ds[i] for i in range(4)])
    assert batch["image"].shape == (4, 1, 64, 64)
    assert batch["mask"].shape == (4, 1, 64, 64)
    assert batch["label"].shape == (4,)
    assert batch["radius"].shape == (4, data_cfg_64.max_lesions)


def test_generate_split_and_grid(data_cfg_64, tmp_path):
    out = generate_split(data_cfg_64, split="val", seed=0)
    assert out["image"].shape[0] == data_cfg_64.val_size
    assert "metadata" in out
    ds = SyntheticDataset(data_cfg_64, split="val", seed=0)
    path = tmp_path / "grid.png"
    save_sample_grid([ds[i] for i in range(4)], str(path), n=4)
    assert path.is_file() and path.stat().st_size > 0


def test_cache_roundtrip(data_cfg_64):
    ds1 = SyntheticDataset(data_cfg_64, split="train", seed=0)
    ds2 = SyntheticDataset(data_cfg_64, split="train", seed=0)
    assert torch.equal(ds1[5].image, ds2[5].image)
