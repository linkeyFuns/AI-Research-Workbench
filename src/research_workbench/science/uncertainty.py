"""Uncertainty propagation following JCGM GUM first-order propagation.

The combined standard uncertainty is

    u_c^2(y) = sum_i (df/dx_i)^2 u^2(x_i)
             + 2 sum_i sum_j<i (df/dx_i)(df/dx_j) u(x_i) u(x_j) r_ij

Partial derivatives are taken by central differences, so the result is a
first-order estimate and is only as good as the linearity of ``f`` over the
range of the inputs.
"""

from __future__ import annotations

import math
from typing import Callable, Sequence

DEFAULT_STEP = 1e-6


def partial_derivative(func: Callable[[Sequence[float]], float], values: Sequence[float],
                       index: int, step: float | None = None) -> float:
    """Central-difference partial derivative of ``func`` at ``values``."""
    value = values[index]
    delta = step if step is not None else max(abs(value) * DEFAULT_STEP, DEFAULT_STEP)
    upper = list(values)
    lower = list(values)
    upper[index] = value + delta
    lower[index] = value - delta
    return (func(upper) - func(lower)) / (2.0 * delta)


def combined_uncertainty(func: Callable[[Sequence[float]], float], values: Sequence[float],
                         uncertainties: Sequence[float],
                         correlation: Sequence[Sequence[float]] | None = None) -> float:
    """Combined standard uncertainty of ``func`` by first-order propagation."""
    if len(values) != len(uncertainties):
        raise ValueError("values and uncertainties must have the same length")
    if any(u < 0 for u in uncertainties):
        raise ValueError("Standard uncertainties must not be negative")
    partials = [partial_derivative(func, values, index) for index in range(len(values))]
    variance = sum((partials[i] * uncertainties[i]) ** 2 for i in range(len(values)))
    if correlation is not None:
        if len(correlation) != len(values):
            raise ValueError("The correlation matrix must match the number of inputs")
        for i in range(len(values)):
            for j in range(i):
                r = correlation[i][j]
                if not -1.0 <= r <= 1.0:
                    raise ValueError("A correlation coefficient must lie in [-1, 1]")
                variance += 2.0 * partials[i] * partials[j] * uncertainties[i] * uncertainties[j] * r
    if variance < 0:
        raise ValueError("The propagated variance is negative; check the correlation matrix")
    return math.sqrt(variance)


def expanded_uncertainty(standard_uncertainty: float, coverage_factor: float = 2.0) -> float:
    """Expanded uncertainty U = k * u_c."""
    if standard_uncertainty < 0:
        raise ValueError("Standard uncertainty must not be negative")
    if coverage_factor <= 0:
        raise ValueError("Coverage factor must be positive")
    return coverage_factor * standard_uncertainty


def relative_uncertainty(value: float, standard_uncertainty: float) -> float:
    if value == 0:
        raise ValueError("Relative uncertainty is undefined for a zero value")
    return abs(standard_uncertainty / value)


__all__ = ["partial_derivative", "combined_uncertainty", "expanded_uncertainty",
           "relative_uncertainty", "DEFAULT_STEP"]
