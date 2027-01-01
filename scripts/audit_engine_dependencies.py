"""Audit subject capability declarations, adapters, package and execution-test bindings.

Package mappings are explicit reviewed adapter contracts. Test execution bindings
are extracted from literal calls and data-driven test cases; CI pass status is
reported separately from static source references.
"""
from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.engines.capability_catalog import capability_catalog
from src.engines.global_core import GlobalCore
from src.engines.library_readiness import _LIBRARY_GROUPS


def _test_binding_index() -> dict[str, list[str]]:
    """Index test modules once by exact capability-ID string constants."""
    index: dict[str, list[str]] = {}
    for path in sorted((ROOT / "tests").glob("test_*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except (OSError, SyntaxError, UnicodeError):
            continue
        literals = {
            node.value for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str)
        }
        relative = path.relative_to(ROOT).as_posix()
        for capability_id in literals:
            index.setdefault(capability_id, []).append(relative)
    return index


def _execution_test_binding_index() -> dict[tuple[str, str], list[str]]:
    """Index tests that actually invoke execute/route, including data-driven matrices."""
    index: dict[tuple[str, str], list[str]] = {}

    def add(subject: str, capability: str, relative: str) -> None:
        key = (subject.strip().lower(), capability.strip().lower())
        if all(key):
            index.setdefault(key, [])
            if relative not in index[key]:
                index[key].append(relative)

    for path in sorted((ROOT / "tests").glob("test_*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except (OSError, SyntaxError, UnicodeError):
            continue
        relative = path.relative_to(ROOT).as_posix()
        class_subjects: dict[str, str] = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                module_name = node.module.rsplit(".", 1)[-1]
                if module_name.endswith("_engine"):
                    subject_name = module_name[:-7]
                    for alias in node.names:
                        class_subjects[alias.asname or alias.name] = subject_name
        def assignments_for(scope, seed=None):
            variables = dict(seed or {})
            for child in ast.walk(scope):
                if not isinstance(child, ast.Assign) or not isinstance(child.value, ast.Call):
                    continue
                class_expr = child.value.func
                if not isinstance(class_expr, ast.Name):
                    continue
                subject_name = class_subjects.get(class_expr.id)
                if not subject_name:
                    continue
                for target in child.targets:
                    if isinstance(target, ast.Name):
                        variables[target.id] = subject_name
                    elif isinstance(target, ast.Attribute):
                        variables[ast.unparse(target)] = subject_name
            return variables

        def record_execute_calls(scope, variables):
            for child in ast.walk(scope):
                if not isinstance(child, ast.Call):
                    continue
                func = child.func
                if not (isinstance(func, ast.Attribute) and func.attr == "execute" and child.args):
                    continue
                capability = child.args[0]
                if not (isinstance(capability, ast.Constant) and isinstance(capability.value, str)):
                    continue
                receiver = func.value
                subject = None
                if isinstance(receiver, ast.Name):
                    subject = variables.get(receiver.id)
                elif isinstance(receiver, ast.Attribute):
                    subject = variables.get(ast.unparse(receiver))
                elif isinstance(receiver, ast.Call) and isinstance(receiver.func, ast.Name):
                    subject = class_subjects.get(receiver.func.id)
                if subject:
                    add(subject, capability.value, relative)

        # Include class setUp fixtures, then resolve each test method in its own scope.
        class_methods = set()
        for class_node in (node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)):
            fixture_variables = {}
            for member in class_node.body:
                if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)) and member.name in {"setUp", "asyncSetUp"}:
                    fixture_variables.update(assignments_for(member))
            for member in class_node.body:
                if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    class_methods.add(id(member))
                    record_execute_calls(member, assignments_for(member, fixture_variables))

        # Also support module-level test functions.
        for scope in ast.walk(tree):
            if isinstance(scope, (ast.FunctionDef, ast.AsyncFunctionDef)) and id(scope) not in class_methods:
                record_execute_calls(scope, assignments_for(scope))

        # Literal route calls and generated regression cases.
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            if (isinstance(func, ast.Attribute) and func.attr == "route"
                and len(node.args) >= 2
                and all(isinstance(arg, ast.Constant) and isinstance(arg.value, str)
                        for arg in node.args[:2])):
                add(node.args[0].value, node.args[1].value, relative)

            # Regression helper creates one independently executed unittest per registration.
            if isinstance(func, ast.Name) and func.id == "_register" and len(node.args) >= 3:
                subject, capability = node.args[1:3]
                if all(isinstance(arg, ast.Constant) and isinstance(arg.value, str)
                       for arg in (subject, capability)):
                    add(subject.value, capability.value, relative)

        # A source-grounded contract test may iterate the canonical GlobalCore
        # subject registry and call a shared capability with a literal capability ID.
        for loop in ast.walk(tree):
            if not isinstance(loop, ast.For) or not isinstance(loop.target, ast.Name):
                continue
            if not (isinstance(loop.iter, ast.Attribute) and loop.iter.attr == "subjects"):
                continue
            subject_variable = loop.target.id
            for child in ast.walk(loop):
                if not isinstance(child, ast.Call):
                    continue
                func = child.func
                if (isinstance(func, ast.Attribute) and func.attr == "route"
                    and len(child.args) >= 2
                    and isinstance(child.args[0], ast.Name)
                    and child.args[0].id == subject_variable
                    and isinstance(child.args[1], ast.Constant)
                    and isinstance(child.args[1].value, str)):
                    for subject_name in GlobalCore().subjects:
                        add(subject_name, child.args[1].value, relative)

        # The shared subject matrix passes literal (subject, capability, payload) rows
        # through a helper whose implementation calls GlobalCore.route.
        for node in ast.walk(tree):
            if not isinstance(node, ast.Assign):
                continue
            if not any(isinstance(target, ast.Name) and target.id == "cases"
                       for target in node.targets):
                continue
            if not isinstance(node.value, (ast.List, ast.Tuple)):
                continue
            for row in node.value.elts:
                if (isinstance(row, (ast.Tuple, ast.List)) and len(row.elts) >= 2
                    and all(isinstance(item, ast.Constant) and isinstance(item.value, str)
                            for item in row.elts[:2])):
                    add(row.elts[0].value, row.elts[1].value, relative)

    return index


_ADAPTER_PACKAGE_BINDINGS = {
    "src.engines.english_engine._text_profile": [
        {"distribution": "spacy", "import_module": "spacy",
         "activation": "optional_enrichment", "fallback": "standard_library_lexical_profile"},
    ],
    "src.engines.mathematics_engine._solve": [
        {"distribution": "sympy", "import_module": "sympy",
         "activation": "required_on_solver_execution", "fallback": None,
         "dependency_path": "transitive_via_symbolic_math_executor"},
    ],
    "src.engines.chemistry_engine._rdkit": [
        {"distribution": "rdkit", "import_module": "rdkit",
         "activation": "required_on_molecule_analysis", "fallback": "explicit_unavailable_result"},
    ],
    "src.engines.chemistry_engine._chempy": [
        {"distribution": "chempy", "import_module": "chempy",
         "activation": "optional_primary", "fallback": "sympy_stoichiometric_solver"},
        {"distribution": "sympy", "import_module": "sympy",
         "activation": "fallback_required", "fallback": None},
    ],
    "src.engines.chemistry_engine._cantera": [
        {"distribution": "cantera", "import_module": "cantera",
         "activation": "required_on_equilibrium_execution", "fallback": "explicit_unavailable_result"},
    ],
    "src.engines.statistics_engine._probability_distribution": [
        {"distribution": "scipy", "import_module": "scipy",
         "activation": "required_on_capability_execution", "fallback": "explicit_unavailable_result"},
    ],
    "src.engines.statistics_engine._hypothesis_test": [
        {"distribution": "scipy", "import_module": "scipy",
         "activation": "required_on_capability_execution", "fallback": "explicit_unavailable_result"},
    ],
    "src.engines.statistics_engine._one_sample_t_test": [
        {"distribution": "scipy", "import_module": "scipy",
         "activation": "required_on_capability_execution", "fallback": "explicit_unavailable_result"},
    ],
}


def _requirement_contract(distribution: str, group_id: str | None) -> dict[str, str]:
    normalize = lambda value: re.sub(r"[-_.]+", "-", value).lower()
    candidates = [("requirements.txt", "declared_base_runtime")]
    if group_id:
        candidates.append((f"requirements-optional/{group_id}.txt", "declared_optional"))
    for relative, status in candidates:
        path = ROOT / relative
        if not path.is_file():
            continue
        for raw_line in path.read_text(encoding="utf-8").splitlines():
            line = raw_line.split("#", 1)[0].strip()
            if not line or line.startswith(("-", "--")):
                continue
            match = re.match(r"^([A-Za-z0-9][A-Za-z0-9._-]*)(.*)$", line)
            if not match or normalize(match.group(1)) != normalize(distribution):
                continue
            specifier = match.group(2).split(";", 1)[0].strip()
            has_lower = bool(re.search(r"(>=|>|==|~=)", specifier))
            has_upper = bool(re.search(r"(<=|<|==)", specifier))
            constraint_status = (
                "bounded_range" if has_lower and has_upper else
                "lower_bound_only" if has_lower else
                "unbounded"
            )
            return {
                "requirement_file": relative,
                "requirement_specifier": specifier or "none",
                "constraint_status": constraint_status,
                "requirement_status": status,
            }
    if group_id:
        return {"requirement_file": f"requirements-optional/{group_id}.txt",
                "requirement_status": "distribution_not_declared"}
    return {"requirement_status": "optional_group_unresolved"}


def _package_bindings(adapter_binding: str) -> list[dict[str, str | None]]:
    bindings = []
    for item in _ADAPTER_PACKAGE_BINDINGS.get(adapter_binding, []):
        group_id = next(
            (group for group, spec in _LIBRARY_GROUPS.items()
             if item["distribution"] in spec["packages"]),
            None,
        )
        contract = _requirement_contract(item["distribution"], group_id)
        bindings.append({
            **item,
            "optional_group": group_id,
            **contract,
            "runtime_validation": "not_imported_in_base_ci",
            "platform_wheel_validation": "not_run",
        })
    return bindings


def build_inventory() -> dict:
    core = GlobalCore()
    test_index = _test_binding_index()
    execution_test_index = _execution_test_binding_index()
    subjects = []
    errors = []
    for subject in core.subjects:
        result = capability_catalog(subject, include_shared=False)
        if not result.get("ok"):
            errors.append({"subject": subject, "error": result.get("status")})
            continue
        groups = [
            {
                "group_id": group_id,
                "packages": [
                    {"distribution": distribution, "import_module": module}
                    for distribution, module in sorted(spec["packages"].items())
                ],
                "declared_execution_location": spec["location"],
                "execution_location_status": "declared_only_unverified",
            }
            for group_id, spec in sorted(_LIBRARY_GROUPS.items())
            if "all" in spec["subjects"] or subject in spec["subjects"]
        ]
        subjects.append({
            "subject_id": subject,
            "engine_version": result["subject_engine_version"],
            "capability_count": result["capability_count"],
            "capabilities": [
                {
                    "capability_id": row["name"],
                    "version": row["version"],
                    "required_fields": row["input_schema"]["required"],
                    "input_types": "not_declared",
                    "output_schema": "not_declared",
                    "adapter_binding": row.get("adapter_binding", "unresolved"),
                    "test_bindings": test_index.get(row["name"], []),
                    "test_binding_status": (
                        "test_source_reference_found" if test_index.get(row["name"])
                        else "no_test_source_reference"
                    ),
                    "execution_test_bindings": execution_test_index.get(
                        (subject, row["name"]), []
                    ),
                    "execution_test_status": (
                        "execution_test_source_found"
                        if execution_test_index.get((subject, row["name"]))
                        else "no_execution_test_source"
                    ),
                    "package_bindings": _package_bindings(
                        row.get("adapter_binding", "unresolved")
                    ),
                    "package_binding_status": (
                        "mapped_adapter_dependencies"
                        if _package_bindings(row.get("adapter_binding", "unresolved"))
                        else "no_optional_external_package_binding"
                    ),
                    "verification": "declaration_only",
                }
                for row in result["capabilities"]
            ],
            "optional_package_groups": groups,
        })
    return {
        "schema_version": "1.0",
        "status": "declarations_and_candidates_only",
        "runtime_topology": "single_api_process_no_verified_background_workers",
        "subject_engine_count": len(subjects),
        "total_capability_declarations": sum(x["capability_count"] for x in subjects),
        "execution_test_coverage": {
            "capabilities_with_execution_test_source": sum(
                1 for subject in subjects for capability in subject["capabilities"]
                if capability["execution_test_status"] == "execution_test_source_found"
            ),
            "capabilities_without_execution_test_source": sum(
                1 for subject in subjects for capability in subject["capabilities"]
                if capability["execution_test_status"] == "no_execution_test_source"
            ),
            "evidence_type": "static_test_call_and_data_driven_case_analysis",
            "runtime_test_pass_status": "reported_separately_by_ci",
        },
        "subjects": subjects,
        "errors": errors,
        "limitations": [
            "Subject-to-package groups are candidate associations, not proof that every capability imports or requires every listed package.",
            "Adapter bindings are resolved from capability loader callables; optional distribution mappings are explicit audited adapter contracts.",
            "Execution test bindings are statically extracted from literal execute/route calls and declared data-driven test cases; passing CI is separate evidence.",
            "Typed input/output field schemas are not yet declared.",
            "Execution locations are inventory labels only; worker deployment is not verified.",
            "No package is imported or installed by this audit.",
        ],
    }


def validate_inventory(report: dict) -> list[str]:
    failures = []
    expected = set(GlobalCore().subjects)
    actual = [item["subject_id"] for item in report["subjects"]]
    if set(actual) != expected or len(actual) != len(expected):
        failures.append("subject_engine_registry_mismatch")
    if report["errors"]:
        failures.append("capability_manifest_errors")
    if any(item["capability_count"] < 1 for item in report["subjects"]):
        failures.append("subject_without_declared_capabilities")
    ids = [
        (subject["subject_id"], capability["capability_id"])
        for subject in report["subjects"]
        for capability in subject["capabilities"]
    ]
    if len(ids) != len(set(ids)):
        failures.append("duplicate_subject_capability_ids")
    if any(
        capability["adapter_binding"] == "unresolved"
        for subject in report["subjects"] for capability in subject["capabilities"]
    ):
        failures.append("unresolved_capability_adapter_binding")
    valid_groups = set(_LIBRARY_GROUPS)
    if any(
        group["group_id"] not in valid_groups
        for subject in report["subjects"]
        for group in subject["optional_package_groups"]
    ):
        failures.append("unknown_optional_package_group")
    if any(
        binding.get("optional_group") not in valid_groups
        for subject in report["subjects"] for capability in subject["capabilities"]
        for binding in capability["package_bindings"]
    ):
        failures.append("unmapped_capability_package_group")
    if any(
        binding.get("requirement_status") not in {
            "declared_base_runtime", "declared_optional",
        }
        for subject in report["subjects"] for capability in subject["capabilities"]
        for binding in capability["package_bindings"]
    ):
        failures.append("capability_dependency_requirement_missing")
    return failures


if __name__ == "__main__":
    inventory = build_inventory()
    failures = validate_inventory(inventory)
    inventory["validation"] = {"ok": not failures, "failures": failures}
    print(json.dumps(inventory, ensure_ascii=False, indent=2, sort_keys=True))
    if failures:
        print("ENGINE_DEPENDENCY_AUDIT_FAILURES=" + ",".join(failures), file=sys.stderr)
        print("ENGINE_DEPENDENCY_AUDIT_SUBJECT_ERRORS=" + json.dumps(inventory["errors"], sort_keys=True), file=sys.stderr)
        unbound_tests = [
            {"subject": subject["subject_id"], "capability": capability["capability_id"]}
            for subject in inventory["subjects"] for capability in subject["capabilities"]
            if capability["test_binding_status"] == "no_test_source_reference"
        ]
        print("ENGINE_DEPENDENCY_AUDIT_UNBOUND_TESTS=" + json.dumps(unbound_tests, sort_keys=True), file=sys.stderr)
    raise SystemExit(1 if failures else 0)
