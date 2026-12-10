"""GUM first-order propagation checked against analytic cases."""

from __future__ import annotations

import math

import pytest

from research_workbench.science.uncertainty import (combined_uncertainty, expanded_uncertainty,
                                                    partial_derivative, relative_uncertainty)


def test_partial_derivative_of_a_linear_function_is_the_coefficient():
    func = lambda values: 3.0 * values[0] + 2.0 * values[1]  # noqa: E731
    assert partial_derivative(func, [1.0, 1.0], 0) == pytest.approx(3.0, rel=1e-9)
    assert partial_derivative(func, [1.0, 1.0], 1) == pytest.approx(2.0, rel=1e-9)


def test_partial_derivative_of_a_product():
    func = lambda values: values[0] * values[1]  # noqa: E731
    assert partial_derivative(func, [2.0, 5.0], 0) == pytest.approx(5.0, rel=1e-8)
    assert partial_derivative(func, [2.0, 5.0], 1) == pytest.approx(2.0, rel=1e-8)


def test_uncertainties_of_a_sum_add_in_quadrature():
    func = lambda values: values[0] + values[1]  # noqa: E731
    result = combined_uncertainty(func, [10.0, 20.0], [3.0, 4.0])
    assert result == pytest.approx(5.0, rel=1e-9)


def test_uncertainties_of_a_difference_add_in_quadrature():
    func = lambda values: values[0] - values[1]  # noqa: E731
    result = combined_uncertainty(func, [10.0, 20.0], [3.0, 4.0])
    assert result == pytest.approx(5.0, rel=1e-9)


def test_relative_uncertainties_of_a_product_add_in_quadrature():
    func = lambda values: values[0] * values[1]  # noqa: E731
    value = 2.0 * 5.0
    result = combined_uncertainty(func, [2.0, 5.0], [0.02, 0.05])
    expected = abs(value) * math.sqrt((0.02 / 2.0) ** 2 + (0.05 / 5.0) ** 2)
    assert result == pytest.approx(expected, rel=1e-8)


def test_scaling_multiplies_the_uncertainty():
    func = lambda values: 7.5 * values[0]  # noqa: E731
    assert combined_uncertainty(func, [1.0], [0.4]) == pytest.approx(3.0, rel=1e-9)


def test_fully_correlated_sum_adds_linearly():
    func = lambda values: values[0] + values[1]  # noqa: E731
    result = combined_uncertainty(func, [1.0, 1.0], [3.0, 4.0],
                                  correlation=[[1.0, 1.0], [1.0, 1.0]])
    assert result == pytest.approx(7.0, rel=1e-9)


def test_fully_anticorrelated_sum_subtracts():
    func = lambda values: values[0] + values[1]  # noqa: E731
    result = combined_uncertainty(func, [1.0, 1.0], [3.0, 4.0],
                                  correlation=[[1.0, -1.0], [-1.0, 1.0]])
    assert result == pytest.approx(1.0, rel=1e-9)


def test_partial_correlation_lies_between_the_two_limits():
    func = lambda values: values[0] + values[1]  # noqa: E731
    uncorrelated = combined_uncertainty(func, [1.0, 1.0], [3.0, 4.0])
    correlated = combined_uncertainty(func, [1.0, 1.0], [3.0, 4.0],
                                      correlation=[[1.0, 0.5], [0.5, 1.0]])
    assert uncorrelated < correlated < 7.0


def test_propagation_of_a_nonlinear_function_matches_the_analytic_result():
    """y = x^2 gives u = 2x * u(x)."""
    func = lambda values: values[0] ** 2  # noqa: E731
    result = combined_uncertainty(func, [3.0], [0.1])
    assert result == pytest.approx(2 * 3.0 * 0.1, rel=1e-7)


def test_expanded_uncertainty_uses_the_coverage_factor():
    assert expanded_uncertainty(0.5) == pytest.approx(1.0)
    assert expanded_uncertainty(0.5, 3.0) == pytest.approx(1.5)


def test_relative_uncertainty_is_the_ratio():
    assert relative_uncertainty(10.0, 0.5) == pytest.approx(0.05)


def test_invalid_inputs_are_rejected():
    func = lambda values: values[0]  # noqa: E731
    with pytest.raises(ValueError):
        combined_uncertainty(func, [1.0, 2.0], [0.1])
    with pytest.raises(ValueError):
        combined_uncertainty(func, [1.0], [-0.1])
    with pytest.raises(ValueError):
        combined_uncertainty(func, [1.0], [0.1], correlation=[[1.0, 2.0], [2.0, 1.0]])
    with pytest.raises(ValueError):
        expanded_uncertainty(0.5, 0.0)
    with pytest.raises(ValueError):
        relative_uncertainty(0.0, 0.1)
