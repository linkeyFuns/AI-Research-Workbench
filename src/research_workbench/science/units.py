"""Unit conversions used across spectroscopy, with exact SI constants.

The constants are the SI 2019 defining values, so conversions that depend only
on them carry no experimental uncertainty of their own.
"""

from __future__ import annotations

import math

# SI 2019 defining constants; all exact.
PLANCK_J_S = 6.62607015e-34
LIGHT_M_S = 299_792_458.0
ELEMENTARY_CHARGE_C = 1.602176634e-19

# hc expressed in eV·nm, derived from the exact constants above.
HC_EV_NM = PLANCK_J_S * LIGHT_M_S / ELEMENTARY_CHARGE_C * 1e9

WAVELENGTH_TO_METRE = {"m": 1.0, "cm": 1e-2, "mm": 1e-3, "um": 1e-6, "nm": 1e-9,
                       "angstrom": 1e-10, "pm": 1e-12}


def wavelength_to_nm(value: float, unit: str) -> float:
    """Convert a wavelength to nanometres."""
    try:
        factor = WAVELENGTH_TO_METRE[unit]
    except KeyError:
        raise ValueError(f"Unknown wavelength unit: {unit!r}") from None
    return value * factor * 1e9


def nm_to_wavelength(value_nm: float, unit: str) -> float:
    try:
        factor = WAVELENGTH_TO_METRE[unit]
    except KeyError:
        raise ValueError(f"Unknown wavelength unit: {unit!r}") from None
    return value_nm * 1e-9 / factor


def photon_energy_ev(wavelength_nm: float) -> float:
    """Photon energy in electron volts for a vacuum wavelength in nanometres."""
    if wavelength_nm <= 0:
        raise ValueError("Wavelength must be positive")
    return HC_EV_NM / wavelength_nm


def wavelength_nm_from_energy_ev(energy_ev: float) -> float:
    if energy_ev <= 0:
        raise ValueError("Energy must be positive")
    return HC_EV_NM / energy_ev


def wavenumber_cm1(wavelength_nm: float) -> float:
    """Wavenumber in cm^-1 for a vacuum wavelength in nanometres."""
    if wavelength_nm <= 0:
        raise ValueError("Wavelength must be positive")
    return 1e7 / wavelength_nm


def wavelength_nm_from_wavenumber_cm1(wavenumber: float) -> float:
    if wavenumber <= 0:
        raise ValueError("Wavenumber must be positive")
    return 1e7 / wavenumber


def edlen_refractive_index(wavelength_vacuum_nm: float) -> float:
    """Refractive index of standard air (Edlen 1966).

    Standard air is 15 degrees Celsius, 101.325 kPa and 450 ppm CO2. The
    formula takes a vacuum wavelength and returns n, so a vacuum wavelength
    divided by n is the wavelength observed in air.
    """
    if wavelength_vacuum_nm <= 0:
        raise ValueError("Wavelength must be positive")
    sigma_squared = (1e3 / wavelength_vacuum_nm) ** 2  # (1/um)^2
    if sigma_squared >= 130 or sigma_squared >= 38.9:
        raise ValueError("Wavelength is outside the range of the Edlen formula")
    return 1 + 1e-8 * (8342.54
                       + 2406147.0 / (130.0 - sigma_squared)
                       + 15998.0 / (38.9 - sigma_squared))


def vacuum_to_air_nm(wavelength_vacuum_nm: float) -> float:
    return wavelength_vacuum_nm / edlen_refractive_index(wavelength_vacuum_nm)


def air_to_vacuum_nm(wavelength_air_nm: float) -> float:
    """Invert the air relation by fixed-point iteration."""
    guess = wavelength_air_nm
    for _ in range(50):
        corrected = wavelength_air_nm * edlen_refractive_index(guess)
        if math.isclose(corrected, guess, rel_tol=1e-15, abs_tol=0.0):
            return corrected
        guess = corrected
    raise ValueError("The air-to-vacuum conversion did not converge")


def doppler_shift_nm(rest_wavelength_nm: float, radial_velocity_m_s: float) -> float:
    """Non-relativistic Doppler shift of a rest wavelength."""
    if rest_wavelength_nm <= 0:
        raise ValueError("Wavelength must be positive")
    return rest_wavelength_nm * (1.0 + radial_velocity_m_s / LIGHT_M_S)


__all__ = [
    "PLANCK_J_S", "LIGHT_M_S", "ELEMENTARY_CHARGE_C", "HC_EV_NM",
    "wavelength_to_nm", "nm_to_wavelength", "photon_energy_ev",
    "wavelength_nm_from_energy_ev", "wavenumber_cm1", "wavelength_nm_from_wavenumber_cm1",
    "edlen_refractive_index", "vacuum_to_air_nm", "air_to_vacuum_nm",
    "doppler_shift_nm",
]
