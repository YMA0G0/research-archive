"""
model.py -- the standard 2D U-Net used throughout the pilot.

Deliberately *ordinary*: 4 downsampling levels, concat skips, no attention, no
fourier/wavelet block, no residual gating. The pilot is a diagnostic of that
model, so any architectural novelty here would confound the very comparison
being made.

Every tensor the Step-2 hook stage needs is exported through `forward` return
values under stable names, so no forward hooks have to guess at module
internals. `hook_unet` re-exposes the same names as real `register_forward_hook`
handles for code that prefers that idiom.

Level indexing is consistent everywhere: level `i` has feature stride
`2**i`, and `upconv[i]` / `fuse[i]` are the modules acting at level `i` on the
way up. Deriving all three lists from one rule keeps the channel arithmetic
unambiguous.
"""
from __future__ import annotations

from collections import OrderedDict

import torch
import torch.nn as nn


def _block(cin: int, cout: int) -> nn.Sequential:
    """Conv-BN-ReLU x2, the standard U-Net block."""
    return nn.Sequential(
        OrderedDict(
            [
                ("conv1", nn.Conv2d(cin, cout, 3, padding=1, bias=False)),
                ("bn1", nn.BatchNorm2d(cout)),
                # NOT inplace: a hook stores a reference to this block's
                # output, and the next block's in-place ReLU would overwrite
                # that same storage -- silently corrupting every captured
                # tap (and any skip substituted through the Step-4 path).
                ("relu1", nn.ReLU(inplace=False)),
                ("conv2", nn.Conv2d(cout, cout, 3, padding=1, bias=False)),
                ("bn2", nn.BatchNorm2d(cout)),
                ("relu2", nn.ReLU(inplace=False)),
            ]
        )
    )


class UNet2D(nn.Module):
    """4-level 2D U-Net.

    Levels are 0-indexed from the finest resolution:
      level 0: stride 1,  enc1
      level 1: stride 2,  enc2
      level 2: stride 4,  enc3
      level 3: stride 8,  enc4
      bottleneck: stride 16

    Naming: `E_i` is the encoder output, `S_i` the skip tensor fed to fusion
    (identical to `E_i` in the standard model), `U_i` the upsampled decoder
    feature entering level i, `F_i` their concatenation, `C_i` the fused conv
    block output, `D_i` the same tensor after the level's output conv.
    """

    STRIDES = (1, 2, 4, 8)

    def __init__(self, in_channels: int = 1, out_channels: int = 1, features: int = 32):
        super().__init__()
        f = features
        self.levels = 4
        self.features = f
        self.encoder = nn.ModuleList(
            [
                _block(in_channels if i == 0 else f * (2 ** (i - 1)), f * (2 ** i))
                for i in range(self.levels)
            ]
        )
        self.pool = nn.ModuleList([nn.MaxPool2d(2) for _ in range(self.levels)])

        # Decoder lists are indexed BY LEVEL: index i maps
        # features*2^(i+1) -> features*2^i, and the fusion block at level i
        # consumes 2 * features*2^i channels. One rule for all three lists
        # keeps the channel arithmetic unambiguous.
        # The encoder pools after every level, so the bottleneck sees
        # f*2^(levels-1) channels (the 4th pool takes stride 8 -> 16).
        self.bottleneck = _block(f * (2 ** (self.levels - 1)), f * (2 ** self.levels))
        self.upconv = nn.ModuleList(
            [
                nn.ConvTranspose2d(f * (2 ** (i + 1)), f * (2 ** i), 2, stride=2)
                for i in range(self.levels)
            ]
        )
        self.fuse = nn.ModuleList(
            [_block(f * 2 * (2 ** i), f * (2 ** i)) for i in range(self.levels)]
        )
        self.head = nn.Conv2d(f, out_channels, 1)

    # -- geometry -----------------------------------------------------
    def channels(self, level: int) -> int:
        return self.features * (2 ** level)

    def stride(self, level: int) -> int:
        return self.STRIDES[level]

    def forward(self, x: torch.Tensor, return_taps: bool = False):
        skips: list[torch.Tensor] = []
        h = x
        for enc, pool in zip(self.encoder, self.pool):
            h = enc(h)
            skips.append(h)
            h = pool(h)
        h = self.bottleneck(h)

        # walking back up: us[i] is the upsampled decoder feature entering
        # level i, cs[i] the output of level i's fusion block
        us: list[torch.Tensor] = [None] * self.levels      # type: ignore[list-item]
        cs: list[torch.Tensor] = [None] * self.levels      # type: ignore[list-item]
        for i in range(self.levels - 1, -1, -1):
            u = self.upconv[i](h)
            us[i] = u
            c = self.fuse[i](torch.cat((u, skips[i]), dim=1))
            cs[i] = c
            h = c
        out = self.head(h)
        if not return_taps:
            return out

        return out, {
            # E_i == S_i for the standard model (asserted by the hook stage)
            "E": [skips[i] for i in range(self.levels)],
            "S": [skips[i] for i in range(self.levels)],
            "U": [us[i] for i in range(self.levels)],
            "F": [torch.cat((us[i], skips[i]), 1) for i in range(self.levels)],
            "C": [cs[i] for i in range(self.levels)],
            "D": [cs[i] for i in range(self.levels)],
        }

    def forward_taps(self, x: torch.Tensor) -> dict:
        """Return only the tap dict (keeps the fast path exercised)."""
        _, taps = self.forward(x, return_taps=True)
        return taps

    def forward_with_skip_override(
        self, x: torch.Tensor, level: int, skip: torch.Tensor
    ) -> torch.Tensor:
        """Decoder pass in which S_level is replaced by `skip` (Step 4).

        Everything upstream of `level` is recomputed from `x`; only the skip
        entering level `level` is substituted, so the intervention is exactly
        "replace S_i and re-run the decoder" and nothing else changes.
        """
        skips: list[torch.Tensor] = []
        h = x
        for enc, pool in zip(self.encoder, self.pool):
            h = enc(h)
            skips.append(h)
            h = pool(h)
        h = self.bottleneck(h)
        # the walk continues past `level` down to 0: the head always consumes
        # `features` channels, so every level must be visited. Only level
        # `level` uses the substituted skip.
        for i in range(self.levels - 1, -1, -1):
            h = self.upconv[i](h)
            s = skip if i == level else skips[i]
            h = self.fuse[i](torch.cat((h, s), dim=1))
        return self.head(h)

class LinearProbe(nn.Module):
    """Single 1x1 conv + sigmoid -- the Step-3 preservation probe.

    One capacity, one parameter count per input channel, independent of how
    much *spatial* context the input carries, so AP differences across
    conditions are attributable to the features rather than to probe size.
    """

    def __init__(self, in_channels: int):
        super().__init__()
        self.conv = nn.Conv2d(in_channels, 1, kernel_size=1)
        nn.init.zeros_(self.conv.bias)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return torch.sigmoid(self.conv(x))


# ------------------------------------------------------------------ hooks
def hook_unet(model: UNet2D) -> dict:
    """Register forward hooks capturing the encoder, fusion and upsample taps.

    Returns {"store": {...}, "handles": [...]}. Call `remove_hooks` when done.

    `S` and `E` are aliased to the same dict, as are `D` and `C`: in a concat
    U-Net the skip *is* the encoder output, and the fusion block *is* the
    decoder block at that level. Registering a second hook on one module would
    only have the second overwrite the first, so the aliases are explicit.
    """
    store: dict = {}
    handles: list = []

    def mk(tag: str, idx: int):
        # S_i is E_i and D_i is C_i in this architecture, so record all the
        # names at capture time: the store dicts do not exist until the first
        # forward pass and cannot be aliased afterwards.
        names = {"E": ("E", "S"), "C": ("C", "D")}.get(tag, (tag,))

        def fn(_m, _inp, out):
            # clone, not detach: detach() shares storage with the live tensor
            # and the blocks overwrite that memory as the pass continues, so a
            # detached alias is garbage by the time the probe or intervention
            # reads it. Every tap is consumed after the forward pass, so the
            # copy is the correct trade.
            t = out.detach().clone()
            for name in names:
                store.setdefault(name, {})[idx] = t

        return fn


    for i in range(model.levels):
        handles.append(model.encoder[i].register_forward_hook(mk("E", i)))
        handles.append(model.fuse[i].register_forward_hook(mk("C", i)))
        handles.append(model.upconv[i].register_forward_hook(mk("U", i)))
    return {"store": store, "handles": handles}


def remove_hooks(h: dict) -> None:
    for handle in h.get("handles", []):
        handle.remove()
    h["handles"].clear()
