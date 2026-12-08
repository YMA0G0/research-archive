"""Provenance and environment capture for run directories."""
from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import torch


def git_hash(root: str | None = None) -> str | None:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=root or os.getcwd(),
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    return None


def environment_info() -> dict[str, Any]:
    info: dict[str, Any] = {
        "python": sys.version,
        "platform": platform.platform(),
        "torch": torch.__version__,
        "cuda_available": torch.cuda.is_available(),
        "cuda_version": torch.version.cuda,
        "cudnn_version": torch.backends.cudnn.version() if torch.backends.cudnn.is_available() else None,
        "device_count": torch.cuda.device_count(),
        "devices": [
            torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())
        ],
        "numpy": _version("numpy"),
        "scipy": _version("scipy"),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "pid": os.getpid(),
    }
    return info


def _version(pkg: str) -> str | None:
    try:
        import importlib.metadata as md

        return md.version(pkg)
    except Exception:
        return None


def write_provenance(
    run_dir: str | Path,
    config: Any = None,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Write provenance.json with environment, git hash and optional config/extra."""
    run_dir = Path(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] = environment_info()
    payload["git_hash"] = git_hash()
    if config is not None:
        from .config import config_fingerprint, config_to_dict

        payload["config"] = config_to_dict(config)
        payload["config_fingerprint"] = config_fingerprint(config)
    if extra:
        payload.update(extra)
    path = run_dir / "provenance.json"
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, sort_keys=True, default=str)
    return payload
