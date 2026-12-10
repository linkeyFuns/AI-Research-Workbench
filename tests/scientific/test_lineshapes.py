"""Line-shape relations checked against analytic values and direct convolution."""

from __future__ import annotations

import math

import pytest

from research_workbench.science import lineshapes as ls


def test_gaussian_fwhm_factor_is_two_root_two_ln_two():
    assert ls.GAUSSIAN_FWHM_FACTOR == pytest.approx(2.3548200450309493, rel=1e-15)


def test_gaussian_fwhm_round_trips_through_sigma():
    sigma = 0.42
    assert ls.sigma_from_fwhm(ls.gaussian_fwhm(sigma)) == pytest.approx(sigma, rel=1e-12)


def test_gaussian_peak_matches_the_normalisation():
    sigma = 0.5
    assert ls.gaussian(0.0, sigma) == pytest.approx(1.0 / (sigma * math.sqrt(2 * math.pi)), rel=1e-12)


def test_gaussian_has_unit_area():
    area = ls.area_numerical(lambda x: ls.gaussian(x, 0.5), half_width=6.0)
    assert area == pytest.approx(1.0, abs=1e-6)


def test_gaussian_fwhm_measured_numerically_matches_the_formula():
    sigma = 0.5
    measured = ls.fwhm_numerical(lambda x: ls.gaussian(x, sigma))
    assert measured == pytest.approx(ls.gaussian_fwhm(sigma), rel=1e-6)


def test_lorentzian_has_unit_area_over_a_wide_window():
    """A Lorentzian has heavy tails, so the window must be very wide."""
    area = ls.area_numerical(lambda x: ls.lorentzian(x, 0.5), half_width=20000.0, steps=400000)
    assert area == pytest.approx(1.0, abs=1e-3)


def test_lorentzian_peak_matches_the_normalisation():
    gamma = 0.3
    assert ls.lorentzian(0.0, gamma) == pytest.approx(1.0 / (math.pi * gamma), rel=1e-12)


def test_lorentzian_fwhm_measured_numerically_matches_two_gamma():
    gamma = 0.5
    measured = ls.fwhm_numerical(lambda x: ls.lorentzian(x, gamma), upper=50.0)
    assert measured == pytest.approx(ls.lorentzian_fwhm(gamma), rel=1e-5)


def test_voigt_width_approximation_is_within_its_stated_accuracy():
    """Olivero & Longbothum claim about 0.02 percent against exact Voigt widths."""
    fwhm_g = ls.gaussian_fwhm(0.5)
    fwhm_l = ls.lorentzian_fwhm(0.3)
    approximate = ls.voigt_fwhm(fwhm_g, fwhm_l)
    reference = ls.fwhm_numerical(
        lambda x: ls.voigt_profile_numerical(x, 0.5, 0.3, steps=3000), upper=20.0)
    assert approximate == pytest.approx(reference, rel=2e-4)


def test_voigt_width_approximation_holds_across_the_mixing_range():
    for sigma, gamma in ((0.2, 0.2), (0.6, 0.1), (0.1, 0.6)):
        approximate = ls.voigt_fwhm(ls.gaussian_fwhm(sigma), ls.lorentzian_fwhm(gamma))
        reference = ls.fwhm_numerical(
            lambda x, s=sigma, g=gamma: ls.voigt_profile_numerical(x, s, g, steps=3000),
            upper=20.0)
        assert approximate == pytest.approx(reference, rel=2e-4)


def test_voigt_reduces_to_a_gaussian_when_the_lorentzian_width_vanishes():
    fwhm_g = ls.gaussian_fwhm(0.5)
    assert ls.voigt_fwhm(fwhm_g, 0.0) == pytest.approx(fwhm_g, rel=1e-12)


def test_voigt_reduces_to_a_lorentzian_when_the_gaussian_width_vanishes():
    fwhm_l = ls.lorentzian_fwhm(0.3)
    assert ls.voigt_fwhm(0.0, fwhm_l) == pytest.approx(fwhm_l, rel=1e-4)


def test_voigt_width_is_at_least_the_larger_component():
    assert ls.voigt_fwhm(1.0, 1.0) > 1.0
    assert ls.voigt_fwhm(2.0, 0.1) > 2.0


def test_non_positive_widths_are_rejected():
    for call in (ls.gaussian, ls.lorentzian):
        with pytest.raises(ValueError):
            call(0.0, 0.0)
    with pytest.raises(ValueError):
        ls.sigma_from_fwhm(0.0)
    with pytest.raises(ValueError):
        ls.voigt_fwhm(-1.0, 1.0)


def test_numerical_convolution_needs_enough_steps():
    with pytest.raises(ValueError):
        ls.voigt_profile_numerical(0.0, 0.5, 0.5, steps=10)
