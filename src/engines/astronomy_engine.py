"""Astronomy engine with explicit two-body Kepler calculations."""
from __future__ import annotations
import math
from src.engines.demand_driven_subject_engine import CapabilitySpec
from src.engines.source_grounded_subject_engine import SourceGroundedSubjectEngine

_G = 6.67430e-11
_AU = 149_597_870_700.0
_SOLAR_MASS = 1.98847e30
_YEAR = 365.25 * 86400.0

def _kepler_period(p):
    try:
        a, mass = p["semi_major_axis_au"], p["central_mass_solar"]
        if (isinstance(a, bool) or not isinstance(a, (int, float))
                or isinstance(mass, bool) or not isinstance(mass, (int, float))):
            raise ValueError
        a, mass = float(a), float(mass)
        if not math.isfinite(a) or not math.isfinite(mass) or a <= 0 or mass <= 0:
            raise ValueError
        # Evaluate Kepler's third law in log space. The direct a**3 / M
        # expression can overflow in an intermediate even when the final
        # period is representable (for example a=1e100 AU, M=1 solar mass).
        log_period = (
            math.log(2 * math.pi)
            + 1.5 * (math.log(a) + math.log(_AU))
            - 0.5 * (math.log(_G) + math.log(mass) + math.log(_SOLAR_MASS))
        )
        period = math.exp(log_period)
        period_days = period / 86400.0
        period_years = period / _YEAR
        if not all(math.isfinite(value) and value > 0
                   for value in (period, period_days, period_years)):
            raise ValueError
        return {"ok": True, "orbital_period_seconds": period, "orbital_period_days": period_days,
                "orbital_period_years": period_years,
                "model": "Newtonian central-mass-dominant Kepler approximation; orbiting-body mass is assumed negligible and the supplied semi-major axis describes a bound orbit"}
    except (KeyError, TypeError, ValueError, OverflowError):
        return {"ok": False, "error": "invalid_semi_major_axis_or_central_mass"}


def _celestial_coordinate_transform(p):
    """Transform static angular coordinates between ICRS and Galactic frames."""
    source = p.get("source_frame")
    target = p.get("target_frame")
    longitude = p.get("longitude_deg")
    latitude = p.get("latitude_deg")
    if (not isinstance(source, str) or not isinstance(target, str)
            or source not in ("icrs", "galactic")
            or target not in ("icrs", "galactic")):
        return {"ok": False, "error": "unsupported_coordinate_frame"}
    if any(isinstance(value, bool) or not isinstance(value, (int, float))
           for value in (longitude, latitude)):
        return {"ok": False, "error": "coordinates_must_be_numeric"}
    longitude, latitude = float(longitude), float(latitude)
    if (not math.isfinite(longitude) or not math.isfinite(latitude)
            or not 0 <= longitude < 360 or not -90 <= latitude <= 90):
        return {"ok": False, "error": "coordinates_out_of_range"}
    try:
        from astropy.coordinates import Galactic, ICRS, SkyCoord
        import astropy.units as u
        if source == "icrs":
            coordinate = SkyCoord(ra=longitude * u.deg, dec=latitude * u.deg, frame="icrs")
        else:
            coordinate = SkyCoord(l=longitude * u.deg, b=latitude * u.deg, frame="galactic")
        target_frame = ICRS() if target == "icrs" else Galactic()
        transformed = coordinate.transform_to(target_frame)
        if target == "icrs":
            out_longitude = float(transformed.ra.deg) % 360.0
            out_latitude = float(transformed.dec.deg)
        else:
            out_longitude = float(transformed.l.deg) % 360.0
            out_latitude = float(transformed.b.deg)
        if not all(math.isfinite(value) for value in (out_longitude, out_latitude)):
            raise ValueError("non_finite_coordinate_result")
        return {
            "ok": True, "source_frame": source, "target_frame": target,
            "longitude_deg": out_longitude, "latitude_deg": out_latitude,
            "longitude_label": "right ascension (degrees)" if target == "icrs" else "Galactic longitude (degrees)",
            "latitude_label": "declination (degrees)" if target == "icrs" else "Galactic latitude (degrees)",
            "tool": "Astropy.coordinates",
            "model": "static ICRS/Galactic frame transformation",
            "limitations": "Angular frame conversion only; no observation epoch, proper motion, parallax, radial velocity, aberration or solar-system ephemeris.",
        }
    except ImportError:
        return {"ok": False, "error": "astropy_unavailable",
                "dependency": "requirements-optional/astronomy.txt"}
    except Exception as exc:
        return {"ok": False, "error": "coordinate_transform_failed",
                "detail": type(exc).__name__}


class AstronomyEngine(SourceGroundedSubjectEngine):
    def __init__(self):
        super().__init__("astronomy", "Astronomy", version="1.0.0")
        self.declare_capability(CapabilitySpec(
            "kepler_orbital_period", "Calculate orbital period from semi-major axis and central mass",
            lambda: _kepler_period, ("semi_major_axis_au", "central_mass_solar"), version="1.0.0"))
        self.declare_capability(CapabilitySpec(
            "celestial_coordinate_transform",
            "Transform static angular coordinates between ICRS equatorial and Galactic frames with Astropy",
            lambda: _celestial_coordinate_transform,
            ("source_frame", "target_frame", "longitude_deg", "latitude_deg"),
            version="1.0.0"))

def create_engine():
    return AstronomyEngine()
