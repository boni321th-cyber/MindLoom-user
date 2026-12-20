"""Optional scientific-library adapters checked against independent references.

These tests intentionally skip when the corresponding optional dependency is absent.
CI's scientific-reference job installs the real libraries so the references are exercised,
not mocked. Network access and live external services are never needed by these tests.
"""
import math
import unittest
from importlib.util import find_spec

from src.engines.astronomy_engine import AstronomyEngine
from src.engines.biology_engine import BiologyEngine
from src.engines.chemistry_engine import ChemistryEngine
from src.engines.physics_engine import PhysicsEngine


class ScientificReferenceOracleTests(unittest.TestCase):
    def execute(self, engine, capability, payload):
        response = engine.execute(capability, payload)
        self.assertTrue(response.get("ok"), response)
        result = response.get("result")
        self.assertIsInstance(result, dict)
        self.assertTrue(result.get("ok"), result)
        return result

    @unittest.skipUnless(find_spec("Bio") is not None, "Biopython optional dependency not installed")
    def test_biology_translation_matches_ncbi_standard_and_vertebrate_mitochondrial_codes(self):
        engine = BiologyEngine()
        # NCBI transl_table=1: TGA is a stop codon; transl_table=2: TGA is Trp.
        standard = self.execute(engine, "dna_translation", {
            "sequence": "ATGTGATGGAGAAGG", "table_id": 1,
        })
        vertebrate_mitochondrial = self.execute(engine, "dna_translation", {
            "sequence": "ATGTGATGGAGAAGG", "table_id": 2,
        })
        self.assertEqual(standard["protein_sequence"], "M*W**")
        self.assertEqual(vertebrate_mitochondrial["protein_sequence"], "MWW**")
        self.assertEqual(standard["genetic_code_table_id"], 1)
        self.assertEqual(vertebrate_mitochondrial["genetic_code_table_id"], 2)

    @unittest.skipUnless(find_spec("rdkit") is not None, "RDKit optional dependency not installed")
    def test_rdkit_molecule_analysis_matches_ethanol_reference_and_canonicalizes_equivalent_smiles(self):
        engine = ChemistryEngine()
        ethanol = self.execute(engine, "molecule_analysis", {"smiles": "CCO"})
        alternate = self.execute(engine, "molecule_analysis", {"smiles": "OCC"})
        self.assertEqual(ethanol["formula"], "C2H6O")
        self.assertAlmostEqual(ethanol["molar_mass_g_mol"], 46.069, delta=0.002)
        self.assertEqual(ethanol["atom_count"], 3)
        self.assertEqual(ethanol["bond_count"], 2)
        self.assertEqual(ethanol["canonical_smiles"], alternate["canonical_smiles"])
        self.assertEqual(alternate["formula"], "C2H6O")

    @unittest.skipUnless(find_spec("cantera") is not None, "Cantera optional dependency not installed")
    def test_cantera_equilibrium_conserves_elements_and_satisfies_reversible_reaction_balance(self):
        import cantera as ct

        engine = ChemistryEngine()
        temperature, pressure_atm = 900.0, 2.0
        result = self.execute(engine, "chemical_equilibrium", {
            "temperature_k": temperature,
            "pressure_atm": pressure_atm,
            "composition": "H2:2,O2:1",
            "mechanism": "h2o2.yaml",
        })
        self.assertAlmostEqual(result["temperature_k"], temperature, places=7)
        self.assertAlmostEqual(result["pressure_pa"], pressure_atm * ct.one_atm, places=5)
        self.assertAlmostEqual(math.fsum(result["mole_fractions"].values()), 1.0, delta=1e-6)

        # Independently reconstruct atom inventories from species elemental composition.
        gas = ct.Solution("h2o2.yaml")
        initial = {"H2": 2.0, "O2": 1.0}
        initial_total = math.fsum(initial.values())
        for element in ("H", "O"):
            before = math.fsum(
                (amount / initial_total) * gas.n_atoms(gas.species_index(species), gas.element_index(element))
                for species, amount in initial.items()
            )
            after = math.fsum(
                fraction * gas.n_atoms(gas.species_index(species), gas.element_index(element))
                for species, fraction in result["mole_fractions"].items()
            )
            self.assertAlmostEqual(after, before, delta=2e-7, msg=f"element conservation failed: {element}")

        # Cantera's documented equilibrium criterion: net progress rates of reversible reactions approach zero.
        gas.TPX = temperature, pressure_atm * ct.one_atm, "H2:2,O2:1"
        gas.equilibrate("TP")
        reversible = [i for i in range(gas.n_reactions) if gas.reaction(i).reversible]
        residuals = [
            abs(gas.net_rates_of_progress[i]) /
            max(abs(gas.forward_rates_of_progress[i]), abs(gas.reverse_rates_of_progress[i]), 1e-300)
            for i in reversible
        ]
        self.assertTrue(residuals)
        self.assertLess(max(residuals), 1e-8)

    @unittest.skipUnless(find_spec("astropy") is not None, "Astropy optional dependency not installed")
    def test_astropy_icrs_to_galactic_matches_published_documentation_reference_and_round_trips(self):
        engine = AstronomyEngine()
        result = self.execute(engine, "celestial_coordinate_transform", {
            "source_frame": "icrs", "target_frame": "galactic",
            "longitude_deg": 10.68458, "latitude_deg": 41.26917,
        })
        self.assertAlmostEqual(result["longitude_deg"], 121.17424181, delta=2e-7)
        self.assertAlmostEqual(result["latitude_deg"], -21.57288557, delta=2e-7)
        reverse = self.execute(engine, "celestial_coordinate_transform", {
            "source_frame": "galactic", "target_frame": "icrs",
            "longitude_deg": result["longitude_deg"], "latitude_deg": result["latitude_deg"],
        })
        self.assertAlmostEqual(reverse["longitude_deg"], 10.68458, delta=2e-7)
        self.assertAlmostEqual(reverse["latitude_deg"], 41.26917, delta=2e-7)

    @unittest.skipUnless(find_spec("skyfield") is not None, "Skyfield optional dependency not installed")
    def test_skyfield_tle_observation_matches_published_iss_example(self):
        engine = AstronomyEngine()
        # Frozen historical ISS TLE and observer/time from Skyfield's documented example.
        result = self.execute(engine, "tle_satellite_observation", {
            "tle_line1": "1 25544U 98067A   14020.93268519  .00009878  00000-0  18200-3 0  5082",
            "tle_line2": "2 25544  51.6498 109.4756 0003572  55.9686 274.8005 15.49815350868473",
            "observed_at": "2014-01-23T11:18:07+00:00",
            "observer_latitude_deg": 40.8939,
            "observer_longitude_deg": -83.8917,
            "observer_elevation_m": 0.0,
        })
        # Published Skyfield output: 16°16'32.6", 350°15'20.4", 1168.7 km.
        self.assertAlmostEqual(result["altitude_deg"], 16.2757222, delta=0.002)
        self.assertAlmostEqual(result["azimuth_deg"], 350.2556667, delta=0.002)
        self.assertAlmostEqual(result["range_km"], 1168.7, delta=0.15)

    @unittest.skipUnless(find_spec("pint") is not None, "Pint optional dependency not installed")
    def test_pint_unit_conversion_matches_independent_si_identity(self):
        engine = PhysicsEngine()
        result = self.execute(engine, "unit_conversion", {
            "value": 72.0, "source_unit": "kilometer/hour", "target_unit": "meter/second",
        })
        self.assertAlmostEqual(result["converted_value"], 20.0, places=12)
        self.assertIn("length", result["dimensionality"])
        self.assertIn("time", result["dimensionality"])

    def test_kepler_period_matches_solar_system_reference_and_cubic_scaling(self):
        engine = AstronomyEngine()
        earth = self.execute(engine, "kepler_orbital_period", {
            "semi_major_axis_au": 1.0, "central_mass_solar": 1.0,
        })
        # Independent SI Kepler calculation using the same declared physical constants.
        gravitational_constant = 6.67430e-11
        astronomical_unit_m = 149_597_870_700.0
        solar_mass_kg = 1.98847e30
        expected_seconds = 2.0 * math.pi * math.sqrt(
            astronomical_unit_m ** 3 / (gravitational_constant * solar_mass_kg)
        )
        self.assertAlmostEqual(earth["orbital_period_seconds"], expected_seconds, delta=1e-5)
        double_axis = self.execute(engine, "kepler_orbital_period", {
            "semi_major_axis_au": 2.0, "central_mass_solar": 1.0,
        })
        self.assertAlmostEqual(
            double_axis["orbital_period_seconds"] / earth["orbital_period_seconds"],
            2.0 ** 1.5, places=12,
        )


if __name__ == "__main__":
    unittest.main()
