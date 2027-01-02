"""Optional Chemistry adapter contracts, including explicit missing-package behavior."""
import importlib.util
import sys
import types
import unittest
from unittest.mock import patch

from src.engines.chemistry_engine import ChemistryEngine


class ChemistryOptionalAdapterTests(unittest.TestCase):
    def setUp(self):
        self.engine = ChemistryEngine()

    def test_reaction_balance_uses_installed_chempy_adapter(self):
        response = self.engine.execute("reaction_balance", {
            "reactants": ["H2", "O2"],
            "products": ["H2O"],
        })
        self.assertIn("result", response, f"Unexpected reaction-balance response: {response!r}")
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
        self.assertIn(result["tool"], {
            "ChemPy",
            "MindLoom stoichiometric matrix solver (SymPy fallback)",
        })
        self.assertEqual(result["reactants"], {"H2": 2, "O2": 1})
        self.assertEqual(result["products"], {"H2O": 2})
        if result["tool"].endswith("(SymPy fallback)"):
            self.assertEqual(result["adapter_fallback"], "chempy_runtime_error")
            self.assertTrue(result["adapter_error_type"])

    def test_chempy_import_failure_uses_explicit_sympy_fallback(self):
        from src.engines.chemistry_engine import _chempy

        broken_adapter = types.ModuleType("chempy")
        def fail_import(name):
            raise RuntimeError("simulated optional dependency import failure")
        broken_adapter.__getattr__ = fail_import
        with patch.dict(sys.modules, {"chempy": broken_adapter}):
            result = _chempy({"reactants": ["H2", "O2"], "products": ["H2O"]})

        self.assertTrue(result["ok"], result)
        self.assertEqual(result["reactants"], {"H2": 2, "O2": 1})
        self.assertEqual(result["products"], {"H2O": 2})
        self.assertEqual(result["tool"], "MindLoom stoichiometric matrix solver (SymPy fallback)")
        self.assertEqual(result["adapter_fallback"], "chempy_import_error")
        self.assertEqual(result["adapter_error_type"], "RuntimeError")

    def test_chempy_coefficients_are_normalized_to_json_safe_integers(self):
        from src.engines.chemistry_engine import _chempy
        import sympy

        fake_adapter = types.ModuleType("chempy")
        fake_adapter.balance_stoichiometry = lambda left, right: (
            {"H2": sympy.Integer(2), "O2": sympy.Integer(1)},
            {"H2O": sympy.Integer(2)},
        )
        with patch.dict(sys.modules, {"chempy": fake_adapter}):
            response = self.engine.execute("reaction_balance", {
                "reactants": ["H2", "O2"], "products": ["H2O"],
            })

        self.assertIn("result", response, response)
        self.assertTrue(response["ok"], response)
        self.assertEqual(response["result"]["tool"], "ChemPy")
        self.assertEqual(response["result"]["reactants"], {"H2": 2, "O2": 1})
        self.assertEqual(response["result"]["products"], {"H2O": 2})
        self.assertIs(type(response["result"]["reactants"]["H2"]), int)

    def test_chempy_runtime_failure_uses_explicit_sympy_fallback(self):
        from src.engines.chemistry_engine import _chempy

        broken_adapter = types.ModuleType("chempy")
        def fail_to_balance(*args, **kwargs):
            raise RuntimeError("simulated optional adapter failure")
        broken_adapter.balance_stoichiometry = fail_to_balance
        with patch.dict(sys.modules, {"chempy": broken_adapter}):
            result = _chempy({"reactants": ["H2", "O2"], "products": ["H2O"]})

        self.assertTrue(result["ok"], result)
        self.assertEqual(result["reactants"], {"H2": 2, "O2": 1})
        self.assertEqual(result["products"], {"H2O": 2})
        self.assertEqual(result["tool"], "MindLoom stoichiometric matrix solver (SymPy fallback)")
        self.assertEqual(result["adapter_fallback"], "chempy_runtime_error")
        self.assertEqual(result["adapter_error_type"], "RuntimeError")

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
