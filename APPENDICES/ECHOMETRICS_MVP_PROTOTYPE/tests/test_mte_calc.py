import math
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mte_calc import (
    compute_tau_e, compute_entropy_bits, rework_share,
    parse_optional_float, fmt, EMPTY,
)


def test_pilot_values():
    r = compute_tau_e(30.8, 1, 0)
    assert abs(r["tau_e_s"] - 30.8) < 1e-9 and r["partial"] is False

    r = compute_tau_e(220.6, 2, 0)
    assert abs(r["tau_e_s"] - 110.3) < 1e-9

    r = compute_tau_e(905.0, 5, 0)
    assert abs(r["tau_e_s"] - 181.0) < 1e-9

    r = compute_tau_e(55.2, 3, 1)
    assert abs(r["tau_e_s"] - 13.8) < 1e-9
    assert r["partial"] is True and abs(r["coverage"] - 0.75) < 1e-9


def test_empty_never_zero():
    assert compute_tau_e(None, 2, 0)["tau_e_s"] is None
    assert parse_optional_float("") is None
    assert parse_optional_float("∅") is None
    assert fmt(None) == EMPTY


def test_entropy():
    h = compute_entropy_bits({"compose_s": 1, "wait_s": 1, "review_s": 1, "rework_s": 0})
    assert abs(h - math.log2(3)) < 1e-9
    assert compute_entropy_bits({}) is None
    assert rework_share(0, 100) == 0.0
    assert rework_share(None, 100) is None