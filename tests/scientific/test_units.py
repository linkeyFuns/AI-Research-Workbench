"""Unit conversions checked against exact SI constants and known values."""

from __future__ import annotations

import math

import pytest

from research_workbench.science import units


def test_hc_is_derived_from_the_exact_si_constants():
    """h, c and e are SI 2019 defining values, so hc in eV·nm is exact."""
    assert units.PLANCK_J_S == 6.62607015e-34
    assert units.LIGHT_M_S == 299_792_458.0
    assert units.ELEMENTARY_CHARGE_C == 1.602176634e-19
    assert units.HC_EV_NM == pytest.approx(1239.8419843320028, rel=1e-15)


def test_photon_energy_matches_the_published_value():
    """1 eV corresponds to 1239.841984 nm."""
    assert units.wavelength_nm_from_energy_ev(1.0) == pytest.approx(1239.841984, rel=1e-9)
    assert units.photon_energy_ev(1239.841984) == pytest.approx(1.0, rel=1e-9)


def test_energy_and_wavelength_round_trip():
    for wavelength in (200.0, 500.0, 777.194, 1500.0):
        energy = units.photon_energy_ev(wavelength)
        assert units.wavelength_nm_from_energy_ev(energy) == pytest.approx(wavelength, rel=1e-12)


def test_wavenumber_matches_the_definition():
    """Wavenumber in cm^-1 is 1e7 divided by the wavelength in nm."""
    assert units.wavenumber_cm1(500.0) == pytest.approx(20000.0, rel=1e-12)
    assert units.wavelength_nm_from_wavenumber_cm1(20000.0) == pytest.approx(500.0, rel=1e-12)


def test_wavelength_unit_conversions():
    assert units.wavelength_to_nm(1.0, "um") == pytest.approx(1000.0)
    assert units.wavelength_to_nm(5000.0, "angstrom") == pytest.approx(500.0)
    assert units.nm_to_wavelength(500.0, "angstrom") == pytest.approx(5000.0)
    assert units.nm_to_wavelength(500.0, "cm") == pytest.approx(5e-5)


def test_unknown_unit_is_rejected():
    with pytest.raises(ValueError):
        units.wavelength_to_nm(1.0, "furlong")


def test_edlen_index_of_standard_air_at_the_sodium_d_line():
    """The refractive index of standard air at 589.3 nm is about 1.000277."""
    n = units.edlen_refractive_index(589.3)
    assert n == pytest.approx(1.000277, abs=1e-6)


def test_edlen_index_at_500_nm():
    """At 500 nm the formula gives about 1.000279."""
    n = units.edlen_refractive_index(500.0)
    assert n == pytest.approx(1.000279, abs=1e-6)


def test_edlen_index_decreases_with_wavelength():
    values = [units.edlen_refractive_index(w) for w in (400.0, 500.0, 700.0, 1000.0)]
    assert values == sorted(values, reverse=True)


def test_air_and_vacuum_wavelengths_round_trip():
    for vacuum in (400.0, 500.0, 777.194):
        air = units.vacuum_to_air_nm(vacuum)
        assert air < vacuum
        assert units.air_to_vacuum_nm(air) == pytest.approx(vacuum, rel=1e-12)


def test_air_shift_is_about_the_expected_size_at_777_nm():
    """At 777 nm the air wavelength sits about 0.2 nm below the vacuum value."""
    shift = 777.194 - units.vacuum_to_air_nm(777.194)
    assert 0.15 < shift < 0.25


def test_edlen_rejects_wavelengths_outside_its_range():
    with pytest.raises(ValueError):
        units.edlen_refractive_index(100.0)


def test_non_positive_wavelength_is_rejected():
    for call in (units.photon_energy_ev, units.wavenumber_cm1, units.edlen_refractive_index):
        with pytest.raises(ValueError):
            call(0.0)


def test_doppler_shift_follows_the_non_relativistic_formula():
    shifted = units.doppler_shift_nm(500.0, 1.0e5)
    assert shifted == pytest.approx(500.0 * (1 + 1.0e5 / units.LIGHT_M_S), rel=1e-15)
    assert shifted > 500.0


def test_doppler_shift_is_zero_at_rest():
    assert units.doppler_shift_nm(500.0, 0.0) == 500.0
