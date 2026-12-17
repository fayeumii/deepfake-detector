"""Preprocessing that mirrors the training pipeline described in the project report.

Spatial stream : BGR -> RGB, resize 224x224, scale to [0, 1], ImageNet mean/std.
Frequency stream: grayscale copy -> 2D DFT -> fftshift -> log power -> min-max to [0, 1].
The two are stacked into one 4 x 224 x 224 tensor (RGB + DFT).
"""
from __future__ import annotations

import cv2
import numpy as np

IMG_SIZE = 224
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


def dft_channel(gray01: np.ndarray, variant: str = "log1p_power") -> np.ndarray:
    """Return the DFT log-power map scaled to [0, 1] (shape HxW, float32)."""
    f = np.fft.fftshift(np.fft.fft2(gray01))
    if variant == "log1p_power":      # log(1 + |F|^2)
        spec = np.log1p(np.abs(f) ** 2)
    elif variant == "log1p_mag":      # log(1 + |F|)
        spec = np.log1p(np.abs(f))
    elif variant == "db_eps":         # 20 * log10(|F| + eps)
        spec = 20.0 * np.log10(np.abs(f) + 1e-8)
    else:
        raise ValueError(variant)
    lo, hi = float(spec.min()), float(spec.max())
    return ((spec - lo) / (hi - lo + 1e-12)).astype(np.float32)


def build_input(bgr: np.ndarray, variant: str = "log1p_power"):
    """bgr uint8 HxWx3 -> (tensor 1x4x224x224 float32, dft map 224x224 in [0,1])."""
    bgr = cv2.resize(bgr, (IMG_SIZE, IMG_SIZE), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    dft = dft_channel(gray, variant)
    rgb = (rgb - MEAN) / STD
    x = np.concatenate([rgb.transpose(2, 0, 1), dft[None]], axis=0)
    return x[None].astype(np.float32), dft
