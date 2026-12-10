"""Wavelength calibration and intensity processing against known signals."""

from __future__ import annotations

import math

import pytest

from research_workbench.science import lineshapes as ls
from research_workbench.science import spectra


def test_two_point_calibration_recovers_the_line_exactly():
    measured = [100.0, 200.0]
    reference = [100.5, 200.5]
    intercept, slope = spectra.linear_calibration(reference, measured)
    assert slope == pytest.approx(1.0, rel=1e-12)
    assert intercept == pytest.approx(0.5, rel=1e-12)


def test_calibration_recovers_a_known_scale_and_offset():
    measured = [0.0, 10.0, 20.0, 30.0]
    reference = [2.0 + 1.5 * value for value in measured]
    intercept, slope = spectra.linear_calibration(reference, measured)
    assert slope == pytest.approx(1.5, rel=1e-10)
    assert intercept == pytest.approx(2.0, rel=1e-10)


def test_calibration_residuals_are_zero_for_a_perfect_fit():
    measured = [0.0, 10.0, 20.0]
    reference = [2.0 + 1.5 * value for value in measured]
    intercept, slope = spectra.linear_calibration(reference, measured)
    residuals = spectra.calibration_residuals(reference, measured, intercept, slope)
    assert all(abs(value) < 1e-9 for value in residuals)


def test_calibration_residuals_report_the_scatter():
    # The middle point sits off the line through the outer two.
    measured = [0.0, 10.0, 20.0]
    reference = [2.0, 18.0, 32.0]
    intercept, slope = spectra.linear_calibration(reference, measured)
    residuals = spectra.calibration_residuals(reference, measured, intercept, slope)
    assert any(abs(value) > 1e-6 for value in residuals)
    assert sum(residuals) == pytest.approx(0.0, abs=1e-9)


def test_apply_calibration_inverts_the_fit():
    measured = [0.0, 10.0, 20.0]
    reference = [2.0 + 1.5 * value for value in measured]
    intercept, slope = spectra.linear_calibration(reference, measured)
    assert spectra.apply_calibration(measured, intercept, slope) == pytest.approx(reference)


def test_calibration_rejects_degenerate_input():
    with pytest.raises(ValueError):
        spectra.linear_calibration([1.0], [1.0])
    with pytest.raises(ValueError):
        spectra.linear_calibration([1.0, 2.0], [1.0, 2.0, 3.0])
    with pytest.raises(ValueError):
        spectra.linear_calibration([1.0, 2.0], [5.0, 5.0])


def test_linear_background_is_removed_exactly():
    wavelength = [float(value) for value in range(0, 101, 10)]
    background = [2.0 + 0.05 * w for w in wavelength]
    signal = [10.0 * math.exp(-((w - 50.0) / 8.0) ** 2) for w in wavelength]
    measured = [b + s for b, s in zip(background, signal)]
    corrected = spectra.subtract_linear_background(wavelength, measured, 0.0, 10.0)
    # The fit itself carries rounding from the least-squares solve, so the
    # tolerance is far below any physically meaningful level but not exact.
    assert corrected[0] == pytest.approx(signal[0], abs=1e-8)
    assert corrected[-1] == pytest.approx(signal[-1], abs=1e-8)


def test_background_subtraction_needs_two_points_in_the_window():
    wavelength = [0.0, 10.0, 20.0]
    intensity = [1.0, 2.0, 3.0]
    with pytest.raises(ValueError):
        spectra.subtract_linear_background(wavelength, intensity, 15.0, 20.0)


def test_normalisation_puts_the_peak_at_one():
    assert spectra.normalize_by_peak([2.0, 4.0, 1.0]) == pytest.approx([0.5, 1.0, 0.25])
    with pytest.raises(ValueError):
        spectra.normalize_by_peak([0.0, 0.0])


def test_trapezoid_integration_of_a_linear_function_is_exact():
    x = [0.0, 1.0, 2.0, 3.0]
    y = [2.0 * value for value in x]
    assert spectra.integrate_trapezoid(x, y) == pytest.approx(9.0, rel=1e-12)


def test_trapezoid_integration_approaches_the_analytic_area():
    x = [value * 0.01 for value in range(-500, 501)]
    y = [ls.gaussian(value, 0.5) for value in x]
    assert spectra.integrate_trapezoid(x, y) == pytest.approx(1.0, abs=1e-6)


def test_integration_requires_increasing_x():
    with pytest.raises(ValueError):
        spectra.integrate_trapezoid([0.0, 0.0, 1.0], [1.0, 2.0, 3.0])


def test_interpolation_matches_a_linear_series():
    x = [0.0, 1.0, 2.0]
    y = [0.0, 10.0, 20.0]
    assert spectra.linear_interpolate(x, y, 0.5) == pytest.approx(5.0)
    assert spectra.linear_interpolate(x, y, 1.5) == pytest.approx(15.0)


def test_interpolation_rejects_a_target_outside_the_range():
    with pytest.raises(ValueError):
        spectra.linear_interpolate([0.0, 1.0], [0.0, 1.0], 2.0)


def test_half_maximum_width_matches_the_analytic_gaussian_width():
    """With dense sampling the measured width approaches the analytic one."""
    sigma = 0.5
    x = [value * 0.001 for value in range(-3000, 3001)]
    y = [ls.gaussian(value, sigma) for value in x]
    measured = spectra.half_maximum_width(x, y)
    assert measured == pytest.approx(ls.gaussian_fwhm(sigma), rel=1e-3)


def test_half_maximum_width_needs_both_sides():
    x = [0.0, 1.0, 2.0]
    y = [1.0, 2.0, 3.0]
    with pytest.raises(ValueError):
        spectra.half_maximum_width(x, y)
