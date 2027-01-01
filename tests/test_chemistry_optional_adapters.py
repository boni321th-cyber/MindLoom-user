"""Optional Chemistry adapter contracts, including explicit missing-package behavior."""
import importlib.util
import unittest

from src.engines.chemistry_engine import ChemistryEngine


class ChemistryOptionalAdapterTests(unittest.TestCase):
    def setUp(self):
        self.engine = ChemistryEngine()

    def test_reaction_balance_uses_installed_chempy_adapter(self):
        response = self.engine.execute("reaction_balance", {
            "reactants": ["H2", "O2"],
            "products": ["H2O"],
        })
        result = response["result"]
        if importlib.util.find_spec("chempy") is None:
            if importlib.util.find_spec("sympy") is None:
                self.assertFalse(response["ok"])
                self.assertEqual(result["error"], "reaction_balance_failed")
            else:
                self.assertTrue(response["ok"], response)
                self.assertIn("SymPy", result["tool"])
            return
        self.assertTrue(response["ok"], response)
        self.assertEqual(result["tool"], "ChemPy")
        self.assertEqual(result["reactants"], {"H2": 2, "O2": 1})
        self.assertEqual(result["products"], {"H2O": 2})

    def test_sympy_internal_fallback_balances_reaction_without_chempy(self):
        from src.engines.chemistry_engine import _balance_internal

        result = _balance_internal(["H2", "O2"], ["H2O"])
        self.assertTrue(result["ok"])
        self.assertEqual(result["coefficients"], [2, 1, 2])
        self.assertEqual(result["reactants"], {"H2": 2, "O2": 1})
        self.assertEqual(result["products"], {"H2O": 2})

    def test_molecule_analysis_runs_rdkit_or_reports_unavailable(self):
        response = self.engine.execute("molecule_analysis", {"smiles": "CCO"})
        result = response["result"]
        if importlib.util.find_spec("rdkit") is None:
            self.assertFalse(response["ok"])
            self.assertEqual(result["error"], "rdkit_unavailable")
            return
        self.assertTrue(response["ok"], response)
        self.assertEqual(result["formula"], "C2H6O")
        self.assertEqual(result["atom_count"], 3)
        self.assertEqual(result["tool"], "RDKit")

    def test_chemical_equilibrium_runs_cantera_or_reports_unavailable(self):
        response = self.engine.execute("chemical_equilibrium", {
            "mechanism": "h2o2.yaml",
            "temperature_k": 1000,
            "pressure_atm": 1,
            "composition": "H2:2, O2:1",
        })
        result = response["result"]
        if importlib.util.find_spec("cantera") is None:
            self.assertFalse(response["ok"])
            self.assertEqual(result["error"], "cantera_unavailable")
            return
        self.assertTrue(response["ok"], response)
        self.assertGreater(result["temperature_k"], 0)
        self.assertAlmostEqual(sum(result["mole_fractions"].values()), 1.0, places=6)
        self.assertEqual(result["tool"], "Cantera")


if __name__ == "__main__":
    unittest.main()
