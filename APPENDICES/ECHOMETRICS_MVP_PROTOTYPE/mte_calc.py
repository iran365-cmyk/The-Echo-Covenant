"""Pure MTE v3.0 computations. No I/O.

Rule: ∅ = unrecorded, NEVER 0.0.
tau_E = t_active / (T + T_unrecorded); coverage = T / (T + T_unrecorded)

∅ semantics:
- Any of t_active_s, turns_recorded, turns_unrecorded = None → ∅ result.
- turns_unrecorded must be explicit 0 for "no missed turns" (known zero).
- denom ≤ 0 (e.g., T=0 and T∅=0) → ∅ result.
- partial=True iff T_∅ > 0 (τ_E is then a lower bound).
"""
from __future__ import annotations
import math
from typing import Optional, Dict

EMPTY = "∅"
STATE_KEYS = ("compose_s", "wait_s", "review_s", "rework_s", "other_s", "pause_s")

# Persian/Arabic-Indic digits -> ASCII (mobile-friendly)
_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def parse_optional_float(text) -> Optional[float]:
    if text is None:
        return None
    s = str(text).strip().replace(",", "").translate(_DIGITS)
    if s == "" or s.lower() in {"∅", "none", "null", "na", "n/a"}:
        return None
    v = float(s)
    if v < 0 or math.isnan(v) or math.isinf(v):
        raise ValueError("value must be a finite non-negative number")
    return v


def parse_optional_int(text) -> Optional[int]:
    v = parse_optional_float(text)
    if v is None:
        return None
    if abs(v - round(v)) > 1e-9:
        raise ValueError("turn count must be an integer")
    return int(round(v))


def compute_tau_e(t_active_s: Optional[float],
                  turns_recorded: Optional[int],
                  turns_unrecorded: Optional[int] = None) -> Dict[str, Optional[float]]:
    """Compute τ_E, coverage, partial flag. None/unknown → ∅."""
    if t_active_s is None or turns_recorded is None or turns_unrecorded is None:
        return {"tau_e_s": None, "coverage": None, "partial": None, "valid": False}
    tu = int(turns_unrecorded)
    denom = int(turns_recorded) + tu
    if denom <= 0:
        return {"tau_e_s": None, "coverage": None,
                "partial": bool(tu > 0), "valid": False}
    return {
        "tau_e_s": t_active_s / denom,
        "coverage": int(turns_recorded) / denom,
        "partial": bool(tu > 0),
        "valid": True,
    }


def compute_entropy_bits(state_seconds: Dict[str, Optional[float]]) -> Optional[float]:
    vals = [float(v) for k in STATE_KEYS
            if (v := state_seconds.get(k)) is not None and v > 0]
    total = sum(vals)
    if total <= 0:
        return None
    return -sum((v / total) * math.log2(v / total) for v in vals)


def rework_share(rework_s: Optional[float], t_active_s: Optional[float]) -> Optional[float]:
    if rework_s is None or t_active_s is None or t_active_s <= 0:
        return None
    return rework_s / t_active_s


def state_sum(state_seconds: Dict[str, Optional[float]]) -> Optional[float]:
    """Sum of all states; ∅ if any state is missing (strict)."""
    if not state_seconds:
        return None
    if any(v is None for v in state_seconds.values()):
        return None
    return float(sum(state_seconds.values()))


def fmt(x, nd: int = 1) -> str:
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
        return EMPTY
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, int):
        return str(x)
    return f"{x:.{nd}f}"