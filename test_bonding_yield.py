import numpy as np
import bonding_yield as b


def test_overlap_limits():
    assert np.isclose(b.overlap_fraction(0, 100), 1)
    assert np.isclose(b.overlap_fraction(100, 100), 0)


def test_allowed_shift_gives_minimum_overlap():
    s = b.allowed_shift(400)
    assert np.isclose(b.overlap_fraction(s, 200), b.MIN_OVERLAP)


def test_shift_only_matches_exact_formula():
    """With shift only, yield must equal 1 - exp(-s^2 / (2 sigma^2))."""
    sigma, s = 40.0, 60.0
    worst = b.worst_misalignment(20_000, seed=1, sigma_shift=sigma,
                                 sigma_rotation=0, sigma_expansion=0)
    exact = 1 - np.exp(-s**2 / (2 * sigma**2))
    assert abs(np.mean(worst <= s) - exact) < 0.015


def test_edge_chips_are_worse_than_center():
    worst = b.worst_misalignment(2000)
    r = np.hypot(*b.chip_centers())
    assert worst[:, r.argmax()].mean() > worst[:, r.argmin()].mean()
