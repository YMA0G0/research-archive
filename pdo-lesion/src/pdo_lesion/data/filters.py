"""Smoothing and local-contrast helpers for the synthetic data package.

These helpers are deliberately self-contained (no import of ``ops``) so the
data generator has no dependency on the operator package.  All functions are
deterministic and operate on CPU/GPU tensors without touching global RNG.

Conventions
-----------
* Images are ``float32`` tensors of shape ``(H, W)``, ``(1, H, W)`` or
  ``(B, C, H, W)``; blurs act on the last two dimensions and preserve shape.
* The local background estimate is a Gaussian blur with reflect padding.
* Local contrast is relative: ``(I - bg) / (|bg| + eps)``.
"""
from __future__ import annotations

import math

import torch
import torch.nn.functional as F

__all__ = [
    "default_background_sigma",
    "gaussian_blur_2d",
    "local_background_estimate",
    "local_contrast",
    "local_contrast_at",
]


def _gaussian_kernel1d(
    sigma: float, radius: int, device: torch.device, dtype: torch.dtype
) -> torch.Tensor:
    """Return a normalised 1-D Gaussian kernel of length ``2*radius + 1``."""
    x = torch.arange(-radius, radius + 1, device=device, dtype=dtype)
    kernel = torch.exp(-0.5 * (x / float(sigma)) ** 2)
    return kernel / kernel.sum()


def gaussian_blur_2d(
    image: torch.Tensor, sigma: float, padding: str = "reflect"
) -> torch.Tensor:
    """Separable Gaussian blur with reflect padding, preserving the input shape.

    Args:
        image: ``(H, W)``, ``(1, H, W)`` or ``(B, C, H, W)`` tensor.
        sigma: Gaussian standard deviation in pixels.  Non-positive values return
            a copy of the input.
        padding: ``"reflect"`` (default) or ``"replicate"``.  Reflect padding is
            used to avoid periodic edge artefacts; it falls back to replicate
            padding when the kernel radius exceeds the image size.

    Returns:
        Tensor with the same shape and dtype as ``image``.
    """
    if sigma <= 0:
        return image.clone()
    original_shape = image.shape
    if image.dim() == 2:
        x = image.reshape(1, 1, *image.shape)
    elif image.dim() == 3:
        x = image.unsqueeze(0)
    elif image.dim() == 4:
        x = image
    else:
        raise ValueError(f"expected a 2-D, 3-D or 4-D tensor, got shape {tuple(image.shape)}")

    batch, channels, height, width = x.shape
    radius = int(math.ceil(3.0 * sigma))
    radius = max(1, min(radius, height - 1, width - 1))
    mode = padding
    if mode == "reflect" and (radius >= height or radius >= width):
        mode = "replicate"
    kernel = _gaussian_kernel1d(sigma, radius, x.device, x.dtype)
    x = F.pad(x, (radius, radius, radius, radius), mode=mode)
    k_x = kernel.view(1, 1, 1, -1).expand(channels, 1, 1, -1)
    k_y = kernel.view(1, 1, -1, 1).expand(channels, 1, -1, 1)
    x = F.conv2d(x, k_x, groups=channels)
    x = F.conv2d(x, k_y, groups=channels)
    return x.reshape(original_shape)


def default_background_sigma(radius: float) -> float:
    """Local-background blur scale used by the distractor construction.

    ``sigma_bg = max(20, 3 * radius)`` pixels: large enough to consistently
    capture broad pedestals for all distractor radii, while still following
    local anatomy for large radii.
    """
    return float(max(20.0, 3.0 * float(radius)))


def local_background_estimate(image: torch.Tensor, sigma: float) -> torch.Tensor:
    """Return the Gaussian-blurred local background estimate of ``image``."""
    return gaussian_blur_2d(image, sigma)


def local_contrast(
    image: torch.Tensor,
    sigma: float,
    mask: torch.Tensor | None = None,
    eps: float = 1e-6,
) -> torch.Tensor:
    """Relative local contrast ``(I - bg) / (|bg| + eps)``.

    Args:
        image: ``(H, W)`` or ``(1, H, W)`` tensor.
        sigma: blur scale of the local background estimate.
        mask: optional binary mask.  When given, the function returns the
            mask-averaged scalar contrast (a 0-dim tensor); otherwise the full
            contrast map is returned with the same shape as ``image``.
        eps: denominator regulariser.

    Returns:
        Contrast map (same shape as ``image``) or a 0-dim scalar when ``mask``
        is provided.
    """
    background = local_background_estimate(image, sigma)
    contrast = (image - background) / (background.abs() + eps)
    if mask is None:
        return contrast
    weights = mask.to(contrast.dtype)
    denom = weights.sum().clamp_min(1.0)
    return (contrast * weights).sum() / denom


def local_contrast_at(
    image: torch.Tensor,
    center: tuple[int, int] | list[int],
    radius: float,
    sigma: float | None = None,
    eps: float = 1e-6,
) -> float:
    """Relative local contrast averaged over a disk of radius ``radius``.

    This is the quantity used to separate distractor types (b) and (c): see the
    module docstring of :mod:`pdo_lesion.data.synthetic`.
    """
    if sigma is None:
        sigma = default_background_sigma(radius)
    height, width = image.shape[-2], image.shape[-1]
    cy, cx = int(center[0]), int(center[1])
    yy, xx = torch.meshgrid(
        torch.arange(height), torch.arange(width), indexing="ij"
    )
    mask = ((yy - cy) ** 2 + (xx - cx) ** 2 <= float(radius) ** 2).to(image.dtype)
    return float(local_contrast(image, sigma, mask, eps=eps))
