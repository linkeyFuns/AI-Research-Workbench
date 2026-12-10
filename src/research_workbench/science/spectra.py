"""Wavelength calibration and intensity processing.

Nothing here changes the data it is given: every function returns a new value
or sequence, and a residual is reported rather than silently corrected.
"""

from __future__ import annotations

import math
from typing import Sequence


def linear_calibration(reference_nm: Sequence[float], measured_nm: Sequence[float]) -> tuple[float, float]:
    """Least-squares fit ``true = intercept + slope * measured``.

    Returns ``(intercept, slope)``. At least two points are required, and the
    measured values must not all be equal.
    """
    if len(reference_nm) != len(measured_nm):
        raise ValueError("Reference and measured series must have the same length")
    if len(reference_nm) < 2:
        raise ValueError("At least two calibration points are required")
    n = len(reference_nm)
    mean_x = sum(measured_nm) / n
    mean_y = sum(reference_nm) / n
    sxx = sum((x - mean_x) ** 2 for x in measured_nm)
    if sxx == 0:
        raise ValueError("The measured wavelengths are all identical")
    sxy = sum((x - mean_x) * (y - mean_y) for x, y in zip(measured_nm, reference_nm))
    slope = sxy / sxx
    return mean_y - slope * mean_x, slope


def calibration_residuals(reference_nm: Sequence[float], measured_nm: Sequence[float],
                          intercept: float, slope: float) -> list[float]:
    """Residual of each calibration point after applying the fit."""
    if len(reference_nm) != len(measured_nm):
        raise ValueError("Reference and measured series must have the same length")
    return [y - (intercept + slope * x) for x, y in zip(measured_nm, reference_nm)]


def apply_calibration(measured_nm: Sequence[float], intercept: float, slope: float) -> list[float]:
    return [intercept + slope * x for x in measured_nm]


def subtract_linear_background(wavelength_nm: Sequence[float], intensity: Sequence[float],
                               left_nm: float, right_nm: float) -> list[float]:
    """Subtract the straight line through the two end points of a window.

    The background is fitted to the points inside ``[left_nm, right_nm]`` and
    extrapolated across the whole series, so the caller must state which
    region is background.
    """
    if len(wavelength_nm) != len(intensity):
        raise ValueError("Wavelength and intensity series must have the same length")
    if left_nm >= right_nm:
        raise ValueError("The background window must have a positive width")
    inside = [(w, i) for w, i in zip(wavelength_nm, intensity) if left_nm <= w <= right_nm]
    if len(inside) < 2:
        raise ValueError("The background window needs at least two points")
    intercept, slope = linear_calibration([i for _, i in inside], [w for w, _ in inside])
    return [value - (intercept + slope * w) for w, value in zip(wavelength_nm, intensity)]


def normalize_by_peak(intensity: Sequence[float]) -> list[float]:
    """Divide by the largest value so the peak becomes one."""
    if not intensity:
        raise ValueError("The series is empty")
    peak = max(intensity)
    if peak == 0:
        raise ValueError("Cannot normalise a series whose peak is zero")
    return [value / peak for value in intensity]


def integrate_trapezoid(x: Sequence[float], y: Sequence[float]) -> float:
    """Trapezoidal integral; x must be strictly increasing."""
    if len(x) != len(y):
        raise ValueError("x and y must have the same length")
    if len(x) < 2:
        raise ValueError("At least two points are required")
    total = 0.0
    for index in range(1, len(x)):
        width = x[index] - x[index - 1]
        if width <= 0:
            raise ValueError("x must be strictly increasing")
        total += 0.5 * (y[index] + y[index - 1]) * width
    return total


def linear_interpolate(x: Sequence[float], y: Sequence[float], target: float) -> float:
    """Interpolate ``y`` at ``target``; raises when the target is outside the range."""
    if len(x) != len(y):
        raise ValueError("x and y must have the same length")
    if target < x[0] or target > x[-1]:
        raise ValueError("The target lies outside the sampled range")
    for index in range(1, len(x)):
        if x[index - 1] <= target <= x[index]:
            width = x[index] - x[index - 1]
            if width == 0:
                raise ValueError("x must be strictly increasing")
            weight = (target - x[index - 1]) / width
            return y[index - 1] + weight * (y[index] - y[index - 1])
    raise ValueError("The target could not be located")


def half_maximum_width(x: Sequence[float], y: Sequence[float]) -> float:
    """Width between the two half-maximum crossings of a single-peaked series.

    The crossings are found by linear interpolation between samples, so the
    result is a sampling-resolution estimate and not a fitted line width.
    """
    if len(x) != len(y) or len(x) < 3:
        raise ValueError("At least three paired points are required")
    peak_index = max(range(len(y)), key=lambda index: y[index])
    peak = y[peak_index]
    if peak <= 0:
        raise ValueError("The series must have a positive peak")
    half = peak / 2.0
    left = None
    for index in range(peak_index, 0, -1):
        if y[index - 1] <= half <= y[index]:
            width = x[index] - x[index - 1]
            left = x[index - 1] + (half - y[index - 1]) / (y[index] - y[index - 1]) * width
            break
    right = None
    for index in range(peak_index, len(y) - 1):
        if y[index + 1] <= half <= y[index]:
            width = x[index + 1] - x[index]
            right = x[index] + (y[index] - half) / (y[index] - y[index + 1]) * width
            break
    if left is None or right is None:
        raise ValueError("The series does not fall to half its peak on both sides")
    return right - left


__all__ = [
    "linear_calibration", "calibration_residuals", "apply_calibration",
    "subtract_linear_background", "normalize_by_peak", "integrate_trapezoid",
    "linear_interpolate", "half_maximum_width",
]
