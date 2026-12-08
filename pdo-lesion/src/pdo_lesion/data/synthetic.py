"""Procedural seeded synthetic dataset for the PDO-lesion pilot.

Deterministic: per-sample seed = ``config.split_seed_bases[split] + index``.
All randomness flows from that integer seed (numpy ``default_rng`` for scalar
draws, ``torch.Generator`` for tensor draws); no global RNG state is used.

Cache: ``<cache_dir>/<config_hash>_<split>.pt`` holds the generated tensors so
repeated runs are bit-identical and fast.
"""

from __future__ import annotations

import hashlib
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import torch
from scipy import ndimage

from pdo_lesion.utils.config import DataConfig

MAX_DISTRACTORS = 4


# ---------------------------------------------------------------------------
# Sample dataclass
# ---------------------------------------------------------------------------
@dataclass
class SyntheticSample:
    """One deterministic synthetic sample.

    Shapes
    ------
    image:            (1, H, W) float32
    mask:             (1, H, W) float32 in {0, 1} lesion union
    label:            scalar int64 (1 iff >= 1 lesion)
    radius:           (L,) float32 lesion radii, 0 where absent
    cnr:              (L,) float32 lesion CNR, 0 where absent
    lesion_centers:   (L, 2) float32 (x, y), 0 where absent
    distractor_type:  (D,) int64 codes 0=none, 1=a, 2=b, 3=c
    distractor_center:(D, 2) float32 (x, y)
    distractor_radius:(D,) float32
    distractor_mask:  (1, H, W) float32 union of distractor blob regions
    beta:             float
    noise_sigma:      float
    index:            int
    """

    image: torch.Tensor
    mask: torch.Tensor
    label: torch.Tensor
    radius: torch.Tensor
    cnr: torch.Tensor
    lesion_centers: torch.Tensor
    distractor_type: torch.Tensor
    distractor_center: torch.Tensor
    distractor_radius: torch.Tensor
    distractor_mask: torch.Tensor
    beta: float
    noise_sigma: float
    index: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "image": self.image,
            "mask": self.mask,
            "label": self.label,
            "radius": self.radius,
            "cnr": self.cnr,
            "lesion_centers": self.lesion_centers,
            "distractor_type": self.distractor_type,
            "distractor_center": self.distractor_center,
            "distractor_radius": self.distractor_radius,
            "distractor_mask": self.distractor_mask,
            "beta": self.beta,
            "noise_sigma": self.noise_sigma,
            "index": self.index,
        }


# ---------------------------------------------------------------------------
# Low-level deterministic generators
# ---------------------------------------------------------------------------
def _grf(shape: tuple[int, int], beta: float, seed: int) -> torch.Tensor:
    """Gaussian random field with power spectrum ~ 1/f^beta, zero mean, unit std.

    Returns ``(1, H, W)`` float32 on CPU.
    """
    h, w = shape
    gen = torch.Generator(device="cpu").manual_seed(int(seed))
    white = torch.randn(1, h, w, generator=gen, dtype=torch.float32)
    spec = torch.fft.rfft2(white, norm="ortho")
    fy = torch.fft.fftfreq(h, d=1.0)
    fx = torch.fft.rfftfreq(w, d=1.0)
    fy = fy.to(spec.dtype)
    fx = fx.to(spec.dtype)
    yy, xx = torch.meshgrid(fy, fx, indexing="ij")
    k = torch.sqrt(xx * xx + yy * yy)
    k = torch.where(k == 0, torch.ones_like(k), k)
    amp = k.pow(-beta / 2.0)
    amp = torch.where(k == 0, torch.zeros_like(amp), amp)
    spec = spec * amp
    field = torch.fft.irfft2(spec, s=(h, w), norm="ortho")
    field = field - field.mean()
    std = field.std()
    if std > 0:
        field = field / std
    return field.to(torch.float32)


def _gaussian_blob(
    h: int, w: int, cx: float, cy: float, sigma: float, amp: float, dtype=torch.float32
) -> torch.Tensor:
    yv, xv = torch.meshgrid(
        torch.arange(h, dtype=dtype), torch.arange(w, dtype=dtype), indexing="ij"
    )
    return amp * torch.exp(-((xv - cx) ** 2 + (yv - cy) ** 2) / (2.0 * sigma * sigma))


def _disk_mask(h, w, cx, cy, radius, edge_width, dtype=torch.float32) -> torch.Tensor:
    """Smooth-edged disk/ellipse mask in [0, 1] (1, H, W)."""
    yv, xv = torch.meshgrid(
        torch.arange(h, dtype=dtype), torch.arange(w, dtype=dtype), indexing="ij"
    )
    dist = torch.sqrt((xv - cx) ** 2 + (yv - cy) ** 2)
    # smooth step at the boundary with the requested edge width
    return torch.sigmoid((radius - dist) / max(edge_width, 1e-6)).to(dtype)


# ---------------------------------------------------------------------------
# Dataset
# ---------------------------------------------------------------------------
class SyntheticDataset(torch.utils.data.Dataset):
    """Deterministic procedural dataset.

    Parameters
    ----------
    config: DataConfig
    split: {"train", "val", "test", "ood"}
    seed: global seed offset (per-index seed = split base + index)
    cache_dir: optional cache directory
    """

    def __init__(
        self,
        config: DataConfig,
        split: str = "train",
        seed: int = 0,
        cache_dir: str | None = None,
    ):
        if split not in ("train", "val", "test", "ood"):
            raise ValueError(f"unknown split {split!r}")
        self.config = config
        self.split = split
        self.seed = int(seed)
        self.cache_dir = Path(cache_dir) if cache_dir else Path(".cache/pdo_lesion")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.n_samples = {
            "train": config.train_size,
            "val": config.val_size,
            "test": config.test_size,
            "ood": config.ood_size,
        }[split]

        cfg_hash = hashlib.md5(repr(config_to_dict(config)).encode()).hexdigest()[:10]
        self.cache_file = self.cache_dir / f"synth_{cfg_hash}_{split}.pt"

        self._samples: list[dict[str, Any]] | None = None
        if self.cache_file.is_file():
            try:
                payload = torch.load(str(self.cache_file), map_location="cpu", weights_only=False)
                if isinstance(payload, dict) and "samples" in payload:
                    self._samples = payload["samples"]
            except Exception:
                self._samples = None
        if self._samples is None:
            self._samples = [
                self._make_one_sample(self._base_seed() + i, i) for i in range(self.n_samples)
            ]
            try:
                torch.save({"samples": self._samples}, str(self.cache_file))
            except Exception:
                pass

    # -- helpers ----------------------------------------------------------
    def _base_seed(self) -> int:
        return int(self.config.split_seed_bases[self.split])

    def _params(self) -> dict[str, Any]:
        c = self.config
        if self.split == "ood":
            return {
                "beta_range": tuple(c.ood_beta_range),
                "noise_sigma": float(c.ood_noise_sigma),
                "radius_range": tuple(c.ood_radius_range),
                "distractor_prob": float(c.ood_distractor_prob),
                "noise_type": c.noise_type,
            }
        return {
            "beta_range": (float(c.beta_min), float(c.beta_max)),
            "noise_sigma": float(c.noise_sigma),
            "radius_range": tuple(c.lesion_radius_range),
            "distractor_prob": float(c.distractor_prob),
            "noise_type": c.noise_type,
        }

    # -- generation -------------------------------------------------------
    def _make_one_sample(self, sample_seed: int, idx: int) -> dict[str, Any]:
        c = self.config
        p = self._params()
        h = w = int(c.image_size)
        rng = np.random.default_rng(int(sample_seed))

        # 1) background GRF
        beta = float(rng.uniform(*p["beta_range"]))
        image = _grf((h, w), beta=beta, seed=int(sample_seed)) * 0.15 + 0.5

        # 2) large smooth anatomy-like blobs
        for _ in range(int(c.n_blobs)):
            sigma = float(rng.uniform(*c.blob_sigma_range))
            amp = float(rng.uniform(0.05, 0.20))
            cx = float(rng.uniform(0.15 * w, 0.85 * w))
            cy = float(rng.uniform(0.15 * h, 0.85 * h))
            image = image + _gaussian_blob(h, w, cx, cy, sigma, amp)

        # 3) multiplicative smooth bias field
        bias = _grf((h, w), beta=0.5, seed=int(sample_seed) + 777777)
        bias = bias - bias.mean()
        if bias.std() > 0:
            bias = bias / bias.std()
        bias = torch.from_numpy(
            ndimage.gaussian_filter(bias.squeeze(0).numpy(), sigma=float(c.bias_sigma))
        ).unsqueeze(0)
        image = image * (1.0 + float(c.bias_strength) * bias)

        # 4) noise
        gen = torch.Generator(device="cpu").manual_seed(int(sample_seed) + 12345)
        if p["noise_type"] == "rician":
            n1 = torch.randn(image.shape, generator=gen) * p["noise_sigma"]
            n2 = torch.randn(image.shape, generator=gen) * p["noise_sigma"]
            image = torch.sqrt(image.clamp(min=0) ** 2 + n1**2 + n2**2)
        else:
            image = image + torch.randn(image.shape, generator=gen) * p["noise_sigma"]

        # 5) lesions
        mask = torch.zeros(1, h, w)
        radii = torch.zeros(c.max_lesions)
        cnrs = torch.zeros(c.max_lesions)
        centers = torch.zeros(c.max_lesions, 2)
        is_positive = bool(rng.random() < float(c.lesion_prob))
        n_lesions = int(rng.integers(1, int(c.max_lesions) + 1)) if is_positive else 0
        for li in range(n_lesions):
            radius = float(np.exp(rng.uniform(np.log(p["radius_range"][0]), np.log(p["radius_range"][1]))))
            edge = float(rng.uniform(*c.lesion_edge_width_range))
            shape = str(rng.choice(["gaussian", "disk", "elliptical"]))
            margin = int(radius + edge + 3)
            cx = float(rng.uniform(margin, w - margin - 1))
            cy = float(rng.uniform(margin, h - margin - 1))
            lm = _disk_mask(h, w, cx, cy, radius, edge)
            if shape == "elliptical":
                # slight elongation: multiply by an anisotropic taper
                lm = lm * _disk_mask(h, w, cx, cy, radius * 1.25, edge)
            cnr = float(rng.uniform(*c.cnr_range))
            amp = cnr * p["noise_sigma"]
            image = image + amp * lm
            mask = torch.clamp(mask + lm, 0.0, 1.0)
            radii[li] = radius
            cnrs[li] = cnr
            centers[li] = torch.tensor([cx, cy])

        # 6) distractors (never added to the lesion mask)
        d_types = torch.zeros(MAX_DISTRACTORS, dtype=torch.int64)
        d_centers = torch.zeros(MAX_DISTRACTORS, 2)
        d_radii = torch.zeros(MAX_DISTRACTORS)
        d_mask = torch.zeros(1, h, w)
        if rng.random() < float(p["distractor_prob"]):
            n_d = int(rng.integers(1, 3))
            for di in range(min(n_d, MAX_DISTRACTORS)):
                dtype = int(rng.choice([1, 2, 3]))
                r = float(rng.uniform(4.0, 8.0))
                cx = float(rng.uniform(r + 5, w - r - 5))
                cy = float(rng.uniform(r + 5, h - r - 5))
                if dtype == 1:  # large bright structure
                    r = float(rng.uniform(18.0, 30.0))
                    amp = float(rng.uniform(0.20, 0.40))
                    bg_amp = 0.0
                    bg_sigma = 1.0
                elif dtype == 2:  # bright blob on strongly brighter background
                    amp = float(rng.uniform(0.20, 0.40))
                    bg_amp = float(rng.uniform(0.45, 0.80))  # brighter than the blob
                    bg_sigma = float(rng.uniform(15.0, 25.0))
                else:  # bright blob on dim background -> locally anomalous
                    amp = float(rng.uniform(0.30, 0.60))
                    bg_amp = float(rng.uniform(0.02, 0.10))
                    bg_sigma = float(rng.uniform(10.0, 20.0))
                if bg_amp > 0:
                    image = image + _gaussian_blob(h, w, cx, cy, bg_sigma, bg_amp)
                blob = _gaussian_blob(h, w, cx, cy, r, amp)
                image = image + blob
                dm = _disk_mask(h, w, cx, cy, r, 1.0)
                d_mask = torch.clamp(d_mask + dm, 0.0, 1.0)
                d_types[di] = dtype
                d_centers[di] = torch.tensor([cx, cy])
                d_radii[di] = r
        # distractor mask excludes any lesion pixels (use the hard lesion mask)
        hard_lesion = (mask > 0.5).to(torch.float32)
        d_mask = d_mask * (1.0 - hard_lesion)
        d_mask = (d_mask > 0.5).to(torch.float32)

        image = image.clamp(0.0, 1.0)
        return {
            "image": image.to(torch.float32),
            "mask": mask.to(torch.float32),
            "label": torch.tensor(1 if is_positive else 0, dtype=torch.int64),
            "radius": radii,
            "cnr": cnrs,
            "lesion_centers": centers,
            "distractor_type": d_types,
            "distractor_center": d_centers,
            "distractor_radius": d_radii,
            "distractor_mask": d_mask,
            "beta": beta,
            "noise_sigma": float(p["noise_sigma"]),
            "index": idx,
        }

    # -- Dataset API ------------------------------------------------------
    def __len__(self) -> int:
        return self.n_samples

    def __getitem__(self, idx: int) -> SyntheticSample:
        if idx < 0 or idx >= self.n_samples:
            raise IndexError(idx)
        s = self._samples[idx]  # type: ignore[index]
        return SyntheticSample(
            image=torch.as_tensor(s["image"], dtype=torch.float32),
            mask=torch.as_tensor(s["mask"], dtype=torch.float32),
            label=torch.as_tensor(s["label"], dtype=torch.int64),
            radius=torch.as_tensor(s["radius"], dtype=torch.float32),
            cnr=torch.as_tensor(s["cnr"], dtype=torch.float32),
            lesion_centers=torch.as_tensor(s["lesion_centers"], dtype=torch.float32),
            distractor_type=torch.as_tensor(s["distractor_type"], dtype=torch.int64),
            distractor_center=torch.as_tensor(s["distractor_center"], dtype=torch.float32),
            distractor_radius=torch.as_tensor(s["distractor_radius"], dtype=torch.float32),
            distractor_mask=torch.as_tensor(s["distractor_mask"], dtype=torch.float32),
            beta=float(s["beta"]),
            noise_sigma=float(s["noise_sigma"]),
            index=int(idx),
        )


# ---------------------------------------------------------------------------
# Collate / split helpers
# ---------------------------------------------------------------------------
def collate_synthetic(samples: Sequence[SyntheticSample]) -> dict[str, Any]:
    """Collate a list of :class:`SyntheticSample` into a batch dict."""
    batch: dict[str, Any] = {}
    for key in (
        "image",
        "mask",
        "radius",
        "cnr",
        "lesion_centers",
        "distractor_type",
        "distractor_center",
        "distractor_radius",
        "distractor_mask",
    ):
        batch[key] = torch.stack([getattr(s, key) for s in samples], dim=0)
    batch["label"] = torch.stack([s.label for s in samples], dim=0)
    batch["beta"] = torch.tensor([s.beta for s in samples])
    batch["noise_sigma"] = torch.tensor([s.noise_sigma for s in samples])
    batch["index"] = torch.tensor([s.index for s in samples])
    return batch


def generate_split(
    config: DataConfig, split: str, seed: int, cache_dir: str | None = None
) -> dict[str, Any]:
    """Generate a split and return stacked tensors plus metadata."""
    ds = SyntheticDataset(config, split=split, seed=seed, cache_dir=cache_dir)
    items = [ds[i] for i in range(len(ds))]
    batch = collate_synthetic(items)
    batch["metadata"] = [
        {
            "index": it.index,
            "beta": it.beta,
            "noise_sigma": it.noise_sigma,
            "label": int(it.label.item()),
            "radius": it.radius,
            "cnr": it.cnr,
            "distractor_type": it.distractor_type,
            "distractor_center": it.distractor_center,
            "distractor_radius": it.distractor_radius,
        }
        for it in items
    ]
    return batch


def split_is_disjoint(
    train_dataset: SyntheticDataset,
    val_dataset: SyntheticDataset,
    test_dataset: SyntheticDataset,
    ood_dataset: SyntheticDataset,
) -> dict[str, Any]:
    """Hash-based disjointness report for the four splits."""

    def hashes(ds: SyntheticDataset) -> set:
        out = set()
        for i in range(len(ds)):
            s = ds[i]
            out.add(
                hashlib.md5(
                    torch.cat(
                        [s.image.flatten(), s.mask.flatten(), s.radius.flatten()]
                    )
                    .numpy()
                    .tobytes()
                ).hexdigest()
            )
        return out

    th, vh, teh, oh = (
        hashes(train_dataset),
        hashes(val_dataset),
        hashes(test_dataset),
        hashes(ood_dataset),
    )
    overlaps = {
        "train_val": len(th & vh),
        "train_test": len(th & teh),
        "train_ood": len(th & oh),
        "val_test": len(vh & teh),
        "val_ood": len(vh & oh),
        "test_ood": len(teh & oh),
    }
    return {
        "train_size": len(th),
        "val_size": len(vh),
        "test_size": len(teh),
        "ood_size": len(oh),
        "overlaps": overlaps,
        "disjoint": all(v == 0 for v in overlaps.values()),
    }


def save_sample_grid(samples: Sequence[SyntheticSample], path: str, n: int = 8) -> None:
    """Save an example grid (image | mask | distractor overlay) for fig01."""
    n = min(n, len(samples))
    fig, axes = plt.subplots(n, 3, figsize=(9, 3 * n), squeeze=False)
    for i in range(n):
        s = samples[i]
        axes[i, 0].imshow(s.image[0].numpy(), cmap="gray", vmin=0, vmax=1)
        axes[i, 0].set_title(f"idx {s.index} label={int(s.label)} beta={s.beta:.2f}")
        axes[i, 0].axis("off")
        axes[i, 1].imshow(s.mask[0].numpy(), cmap="viridis", vmin=0, vmax=1)
        axes[i, 1].set_title("lesion mask")
        axes[i, 1].axis("off")
        axes[i, 2].imshow(s.image[0].numpy(), cmap="gray", vmin=0, vmax=1)
        if float(s.distractor_mask.max()) > 0:
            axes[i, 2].imshow(s.distractor_mask[0].numpy(), cmap="Reds", alpha=0.5, vmin=0, vmax=1)
        dtypes = [int(t) for t in s.distractor_type if int(t) > 0]
        axes[i, 2].set_title(f"distractors {dtypes}")
        axes[i, 2].axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
def config_to_dict(cfg: DataConfig) -> dict[str, Any]:
    from pdo_lesion.utils.config import config_to_dict as _c2d

    return _c2d(cfg)


__all__ = [
    "MAX_DISTRACTORS",
    "SyntheticSample",
    "SyntheticDataset",
    "collate_synthetic",
    "generate_split",
    "save_sample_grid",
    "split_is_disjoint",
]
