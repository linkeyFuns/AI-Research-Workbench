"""Line-shape profiles with their analytic width relations.

The Voigt width uses the Olivero & Longbothum (1977) approximation, which is
accurate to about 0.02 percent; ``voigt_fwhm_numerical`` gives a reference
value by direct convolution so the approximation can be checked.
"""

from __future__ import annotations

import math

GAUSSIAN_FWHM_FACTOR = 2.0 * math.sqrt(2.0 * math.log(2.0))


def gaussian(x: float, sigma: float) -> float:
    """Unit-area Gaussian with standard deviation ``sigma``."""
    if sigma <= 0:
        raise ValueError("sigma must be positive")
    return math.exp(-0.5 * (x / sigma) ** 2) / (sigma * math.sqrt(2.0 * math.pi))


def lorentzian(x: float, gamma: float) -> float:
    """Unit-area Lorentzian with half width at half maximum ``gamma``."""
    if gamma <= 0:
        raise ValueError("gamma must be positive")
    return (gamma / math.pi) / (x * x + gamma * gamma)


def gaussian_fwhm(sigma: float) -> float:
    return GAUSSIAN_FWHM_FACTOR * sigma


def sigma_from_fwhm(fwhm: float) -> float:
    if fwhm <= 0:
        raise ValueError("FWHM must be positive")
    return fwhm / GAUSSIAN_FWHM_FACTOR


def lorentzian_fwhm(gamma: float) -> float:
    return 2.0 * gamma


def gamma_from_fwhm(fwhm: float) -> float:
    if fwhm <= 0:
        raise ValueError("FWHM must be positive")
    return 0.5 * fwhm


def voigt_fwhm(fwhm_gaussian: float, fwhm_lorentzian: float) -> float:
    """Olivero & Longbothum approximation to the Voigt full width."""
    if fwhm_gaussian < 0 or fwhm_lorentzian < 0:
        raise ValueError("Widths must not be negative")
    return (0.5346 * fwhm_lorentzian
            + math.sqrt(0.2166 * fwhm_lorentzian ** 2 + fwhm_gaussian ** 2))


def voigt_profile_numerical(x: float, sigma: float, gamma: float,
                            span: float | None = None, steps: int = 4000) -> float:
    """Voigt profile by direct convolution of a Gaussian with a Lorentzian.

    This is the reference the approximation is checked against, so it trades
    speed for a value that follows from the definition.
    """
    if sigma <= 0 or gamma <= 0:
        raise ValueError("sigma and gamma must be positive")
    if steps < 100:
        raise ValueError("steps must be at least 100")
    half = span if span is not None else max(40.0 * sigma, 200.0 * gamma)
    step = 2.0 * half / steps
    total = 0.0
    for index in range(steps + 1):
        offset = -half + index * step
        weight = 1.0 if index in (0, steps) else 2.0
        total += weight * gaussian(offset, sigma) * lorentzian(x - offset, gamma)
    return total * step / 2.0


def fwhm_numerical(profile, lower: float = 0.0, upper: float = 100.0,
                   tolerance: float = 1e-9) -> float:
    """Full width at half maximum of a symmetric, peaked profile.

    The profile is assumed to be symmetric about zero and to fall to half its
    peak at a positive offset; the half width is found by bisection.
    """
    peak = profile(0.0)
    if peak <= 0:
        raise ValueError("The profile must have a positive peak at zero")
    target = peak / 2.0

    def above(offset: float) -> bool:
        return profile(offset) > target

    if above(upper):
        raise ValueError("The profile does not fall to half its peak within the range")
    if not above(lower):
        raise ValueError("The profile is already below half its peak at the lower bound")
    low, high = lower, upper
    while high - low > tolerance:
        middle = 0.5 * (low + high)
        if above(middle):
            low = middle
        else:
            high = middle
    return 2.0 * 0.5 * (low + high)


def area_numerical(profile, half_width: float, steps: int = 20000) -> float:
    """Trapezoidal area of a symmetric profile over ``[-half_width, half_width]``."""
    if steps < 100:
        raise ValueError("steps must be at least 100")
    step = 2.0 * half_width / steps
    total = 0.0
    for index in range(steps + 1):
        x = -half_width + index * step
        weight = 1.0 if index in (0, steps) else 2.0
        total += weight * profile(x)
    return total * step / 2.0


__all__ = [
    "GAUSSIAN_FWHM_FACTOR", "gaussian", "lorentzian", "gaussian_fwhm", "sigma_from_fwhm",
    "lorentzian_fwhm", "gamma_from_fwhm", "voigt_fwhm", "voigt_profile_numerical",
    "fwhm_numerical", "area_numerical",
]
