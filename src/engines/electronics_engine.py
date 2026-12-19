"""Electronics engine with bounded circuit calculations; no preset circuits or lessons."""
from __future__ import annotations
import math
from src.engines.demand_driven_subject_engine import CapabilitySpec
from src.engines.source_grounded_subject_engine import SourceGroundedSubjectEngine

def _ohms_law(p):
    try:
        raw = {k: p.get(k) for k in ("voltage_v", "current_a", "resistance_ohm")}
        known = [k for k, v in raw.items() if v is not None]
        if len(known) != 2 or any(
            isinstance(v, bool) or not isinstance(v, (int, float))
            for v in raw.values() if v is not None
        ):
            raise ValueError
        values = {k: float(v) for k, v in raw.items() if v is not None}
        if any(not math.isfinite(v) for v in values.values()) or values.get("resistance_ohm", 1) <= 0:
            raise ValueError
        if "voltage_v" not in values:
            values["voltage_v"] = values["current_a"] * values["resistance_ohm"]
        elif "current_a" not in values:
            values["current_a"] = values["voltage_v"] / values["resistance_ohm"]
        else:
            if values["current_a"] == 0:
                raise ValueError
            values["resistance_ohm"] = values["voltage_v"] / values["current_a"]
            if values["resistance_ohm"] <= 0:
                raise ValueError("derived_resistance_must_be_positive")
        if not all(math.isfinite(v) for v in values.values()):
            raise ValueError
        return {"ok": True, **values, "equation": "V = I × R", "model": "ideal DC Ohm's law"}
    except (TypeError, ValueError, OverflowError, ZeroDivisionError):
        return {"ok": False, "error": "provide_exactly_two_finite_values_and_positive_resistance"}


def _rc_low_pass_response(payload):
    """Return the ideal unloaded first-order RC low-pass frequency response."""
    try:
        raw_r, raw_c = payload.get("resistance_ohm"), payload.get("capacitance_f")
        if any(isinstance(v, bool) or not isinstance(v, (int, float))
               or not math.isfinite(float(v)) or float(v) <= 0
               for v in (raw_r, raw_c)):
            raise ValueError("resistance_and_capacitance_must_be_positive_finite")
        resistance, capacitance = float(raw_r), float(raw_c)
        if resistance > 1e15 or capacitance > 1e3:
            raise ValueError("component_value_out_of_supported_range")
        raw_frequencies = payload.get("frequencies_hz")
        if not isinstance(raw_frequencies, list) or not 1 <= len(raw_frequencies) <= 500:
            raise ValueError("frequencies_hz_must_contain_1_to_500_values")
        frequencies = []
        for value in raw_frequencies:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError("frequencies_must_be_numeric")
            value = float(value)
            if not math.isfinite(value) or value <= 0 or value > 1e12:
                raise ValueError("frequencies_must_be_positive_and_at_most_1e12_hz")
            frequencies.append(value)
        try:
            import scipy
            from scipy.signal import bode, TransferFunction
        except ImportError:
            return {"ok": False, "error": "scipy_unavailable"}
        tau = resistance * capacitance
        if not math.isfinite(tau) or tau <= 0:
            raise ValueError("time_constant_out_of_range")
        cutoff = 1.0 / (2.0 * math.pi * tau)
        if not math.isfinite(cutoff) or cutoff <= 0:
            raise ValueError("cutoff_frequency_out_of_range")
        system = TransferFunction([1.0], [tau, 1.0])
        _, magnitude, phase = bode(system, w=[2.0 * math.pi * f for f in frequencies])
        response = []
        for frequency, gain, angle in zip(frequencies, magnitude, phase):
            gain, angle = float(gain), float(angle)
            if not math.isfinite(gain) or not math.isfinite(angle):
                raise ValueError("frequency_response_not_finite")
            response.append({"frequency_hz": frequency, "gain_db": gain, "phase_deg": angle})
        return {
            "ok": True, "time_constant_s": tau, "cutoff_frequency_hz": cutoff,
            "frequency_response": response, "model": "ideal first-order passive RC low-pass, unloaded output",
            "tool": "SciPy", "tool_version": scipy.__version__,
            "limitations": "Assumes ideal R and C, zero source impedance and no load, parasitics, tolerance or nonlinear effects. Small-signal frequency-domain model, not a SPICE or PCB verification."
        }
    except (TypeError, ValueError, OverflowError, ZeroDivisionError) as exc:
        return {"ok": False, "error": str(exc)[:160]}


class ElectronicsEngine(SourceGroundedSubjectEngine):
    def __init__(self):
        super().__init__("electronics", "Electronics", version="1.0.0")
        self.declare_capability(CapabilitySpec(
            "rc_low_pass_response", "Calculate ideal RC low-pass frequency response with SciPy",
            lambda: _rc_low_pass_response,
            ("resistance_ohm", "capacitance_f", "frequencies_hz"), version="1.0.0"))
        self.declare_capability(CapabilitySpec(
            "ohms_law", "Solve one missing voltage, current or resistance using Ohm's law",
            lambda: _ohms_law, ("voltage_v", "current_a", "resistance_ohm"), version="1.0.0"))

def create_engine():
    return ElectronicsEngine()
