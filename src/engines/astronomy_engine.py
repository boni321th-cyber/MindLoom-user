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


def _tle_observation(p):
    """Compute a TLE satellite's topocentric position with Skyfield; no network fetch."""
    from datetime import datetime
    try:
        line1, line2 = p.get("tle_line1"), p.get("tle_line2")
        if (not isinstance(line1, str) or not isinstance(line2, str)
                or len(line1) != 69 or len(line2) != 69
                or not line1.startswith("1 ") or not line2.startswith("2 ")
                or any(ord(char) < 32 or ord(char) > 126 for char in line1 + line2)):
            raise ValueError("tle_lines_must_be_valid_69_character_text")
        raw_time = p.get("observed_at")
        if not isinstance(raw_time, str) or len(raw_time) > 40:
            raise ValueError("observed_at_must_be_iso8601_text")
        observed_at = datetime.fromisoformat(raw_time.replace("Z", "+00:00"))
        if observed_at.tzinfo is None or observed_at.utcoffset() is None:
            raise ValueError("observed_at_must_include_timezone")
        def finite_number(name, minimum, maximum):
            value = p.get(name)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{name}_must_be_numeric")
            value = float(value)
            if not math.isfinite(value) or not minimum <= value <= maximum:
                raise ValueError(f"{name}_out_of_range")
            return value
        latitude = finite_number("observer_latitude_deg", -90.0, 90.0)
        longitude = finite_number("observer_longitude_deg", -180.0, 180.0)
        elevation = finite_number("observer_elevation_m", -500.0, 10000.0)
        try:
            from skyfield.api import EarthSatellite, load, wgs84
        except ImportError:
            return {"ok": False, "error": "skyfield_unavailable",
                    "dependency": "requirements-optional/astronomy.txt"}
        timescale = load.timescale(builtin=True)
        satellite = EarthSatellite(line1, line2, "user-supplied TLE", timescale)
        instant = timescale.from_datetime(observed_at)
        observer = wgs84.latlon(latitude, longitude, elevation_m=elevation)
        topocentric = (satellite - observer).at(instant)
        altitude, azimuth, distance = topocentric.altaz()
        result = {
            "altitude_deg": float(altitude.degrees),
            "azimuth_deg": float(azimuth.degrees) % 360.0,
            "range_km": float(distance.km),
        }
        if not all(math.isfinite(value) for value in result.values()) or result["range_km"] <= 0:
            raise ValueError("non_finite_satellite_observation")
        return {
            "ok": True, **result,
            "observed_at": observed_at.isoformat(),
            "observer": {"latitude_deg": latitude, "longitude_deg": longitude,
                         "elevation_m": elevation},
            "tool": "Skyfield",
            "model": "TLE-based SGP4 satellite propagation and WGS84 topocentric observation",
            "limitations": "Accuracy depends on the supplied TLE epoch and quality; stale or inaccurate TLEs degrade results. This computes one observation, not a pass prediction, collision assessment or operational tracking guarantee.",
        }
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        return {"ok": False, "error": str(exc)[:160]}
    except Exception as exc:
        return {"ok": False, "error": "tle_observation_failed",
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
        self.declare_capability(CapabilitySpec(
            "tle_satellite_observation",
            "Calculate a user-supplied TLE satellite's observed altitude, azimuth and range for a timezone-aware time and observer location using Skyfield",
            lambda: _tle_observation,
            ("tle_line1", "tle_line2", "observed_at", "observer_latitude_deg",
             "observer_longitude_deg", "observer_elevation_m"),
            version="1.0.0"))


def create_engine():
    return AstronomyEngine()
