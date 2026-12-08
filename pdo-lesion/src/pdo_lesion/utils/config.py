"""Configuration dataclasses and YAML loading for the PDO lesion pilot.

All stochastic and numerical behaviour is explicit here; nothing is read from
hidden global state.  The resolved configuration is stored with every run.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class DataConfig:
    image_size: int = 128
    train_size: int = 4000
    val_size: int = 500
    test_size: int = 1000
    ood_size: int = 1000
    split_seed_bases: dict[str, int] = field(
        default_factory=lambda: {"train": 100003, "val": 200003, "test": 300003, "ood": 400003}
    )
    beta_min: float = 1.5
    beta_max: float = 3.0
    noise_sigma: float = 0.10
    noise_type: str = "rician"
    n_blobs: int = 3
    blob_sigma_range: tuple[float, float] = (18.0, 45.0)
    bias_strength: float = 0.25
    bias_sigma: float = 35.0
    lesion_prob: float = 0.85
    max_lesions: int = 3
    lesion_radius_range: tuple[float, float] = (2.0, 14.0)
    lesion_edge_width_range: tuple[float, float] = (0.5, 1.5)
    cnr_range: tuple[float, float] = (0.5, 3.0)
    distractor_prob: float = 0.60
    distractor_types: tuple[str, ...] = ("a", "b", "c")
    ood_beta_range: tuple[float, float] = (3.2, 4.0)
    ood_noise_sigma: float = 0.20
    ood_radius_range: tuple[float, float] = (16.0, 20.0)
    ood_distractor_prob: float = 0.60
    cache_dir: str | None = ".cache/pdo_lesion"


@dataclass
class OpsConfig:
    kappa: float = 1.0
    sigma: float = 0.30
    m: int = 0
    gamma: float = 0.5
    eps: float = 1e-4
    rho_mode: str = "adaptive"
    rho_fixed: float = 3.0
    rho_c: float = 3.0
    pad_mode: str = "reflect"
    pad_frac: float = 0.5
    wavelet_b: float = 2.0
    wavelet_s0: float = 0.25
    wavelet_J: int = 4
    agg: str = "lp"
    agg_p: float = 2.0
    readout: str = "affine"


@dataclass
class ModelConfig:
    name: str = "M0"
    capacity: str = "small"
    width: int = 24
    depth: int = 3
    m4_width_search: tuple[int, ...] = (
        8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 36, 40, 48, 64
    )


@dataclass
class TrainConfig:
    epochs: int = 30
    batch_size: int = 64
    lr: float = 1e-3
    weight_decay: float = 1e-4
    pos_weight: float = 5.0
    bce_weight: float = 1.0
    dice_weight: float = 1.0
    lambda_x: float = 1e-4
    lambda_k: float = 1e-4
    grad_clip: float = 1.0
    amp: bool = True
    patience: int = 8
    num_workers: int = 4
    min_lr_frac: float = 0.01


@dataclass
class EvalConfig:
    froc_fp_rates: tuple[float, ...] = (0.1, 0.5, 1.0)
    radius_bins: tuple[float, ...] = (0.0, 4.0, 8.0, 12.0, 20.0, 25.0)
    cnr_bins: tuple[float, ...] = (0.0, 1.0, 2.0, 3.0, 4.0)
    threshold_grid: int = 64
    bootstrap_samples: int = 1000
    bootstrap_seed: int = 7


@dataclass
class ExperimentConfig:
    data: DataConfig = field(default_factory=DataConfig)
    ops: OpsConfig = field(default_factory=OpsConfig)
    model: ModelConfig = field(default_factory=ModelConfig)
    train: TrainConfig = field(default_factory=TrainConfig)
    eval: EvalConfig = field(default_factory=EvalConfig)
    run_name: str = "synthetic_main"
    output_dir: str = "outputs"
    device: str = "auto"


def _construct(dc: type, raw: dict[str, Any]) -> Any:
    """Construct a dataclass from a dict, ignoring unknown keys and filling defaults."""
    known = {f.name: f for f in dataclasses.fields(dc)}
    kwargs: dict[str, Any] = {}
    for key, value in (raw or {}).items():
        if key not in known:
            continue
        kwargs[key] = value
    obj = dc(**kwargs)
    # Normalise list/tuple YAML values into tuples where the annotation is a tuple.
    for f in dataclasses.fields(dc):
        val = getattr(obj, f.name)
        if isinstance(val, list):
            setattr(obj, f.name, tuple(val))
    return obj


def load_yaml(path: str | Path) -> dict[str, Any]:
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def load_config(path: str | Path) -> ExperimentConfig:
    raw = load_yaml(path)
    cfg = ExperimentConfig(
        data=_construct(DataConfig, raw.get("data")),
        ops=_construct(OpsConfig, raw.get("ops")),
        model=_construct(ModelConfig, raw.get("model")),
        train=_construct(TrainConfig, raw.get("train")),
        eval=_construct(EvalConfig, raw.get("eval")),
    )
    cfg.run_name = raw.get("run_name", cfg.run_name)
    cfg.output_dir = raw.get("output_dir", cfg.output_dir)
    cfg.device = raw.get("device", cfg.device)
    return cfg


def config_to_dict(cfg: ExperimentConfig) -> dict[str, Any]:
    return dataclasses.asdict(cfg)


def config_fingerprint(cfg: ExperimentConfig) -> str:
    payload = json.dumps(config_to_dict(cfg), sort_keys=True, default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def save_resolved_config(cfg: ExperimentConfig, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(config_to_dict(cfg), fh, sort_keys=False)


def apply_overrides(cfg: ExperimentConfig, overrides: list[str]) -> ExperimentConfig:
    """Apply CLI overrides of the form ``section.key=value`` (value parsed as YAML)."""
    for item in overrides:
        if "=" not in item:
            raise ValueError(f"override must be KEY=VALUE, got {item!r}")
        key, value = item.split("=", 1)
        parts = key.split(".")
        target: Any = cfg
        for part in parts[:-1]:
            if not hasattr(target, part):
                raise KeyError(f"unknown config section {part!r} in {key!r}")
            target = getattr(target, part)
        leaf = parts[-1]
        if not hasattr(target, leaf):
            raise KeyError(f"unknown config key {key!r}")
        setattr(target, leaf, yaml.safe_load(value))
    return cfg
