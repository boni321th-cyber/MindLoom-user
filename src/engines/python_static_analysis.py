"""Bounded, non-executing Python source inspection for Computer Science learning.

This module parses source into an AST. It never imports or executes submitted code.
Its security indicators are review hints, not a proof that code is safe or unsafe.
"""
from __future__ import annotations

import ast
from typing import Any

MAX_SOURCE_CHARS = 100_000
MAX_AST_NODES = 20_000
MAX_REPORTED_FUNCTIONS = 200

_DANGEROUS_CALLS = {
    "eval": ("critical", "Dynamic expression evaluation can execute attacker-controlled input."),
    "exec": ("critical", "Dynamic statement execution can execute attacker-controlled input."),
    "compile": ("high", "Runtime compilation creates dynamically executable code."),
    "__import__": ("high", "Dynamic imports can bypass simple dependency review."),
    "builtins.eval": ("critical", "Dynamic expression evaluation can execute attacker-controlled input."),
    "builtins.exec": ("critical", "Dynamic statement execution can execute attacker-controlled input."),
    "builtins.compile": ("high", "Runtime compilation creates dynamically executable code."),
    "builtins.__import__": ("high", "Dynamic imports can bypass simple dependency review."),
    "os.remove": ("high", "Filesystem deletion is present; validate path ownership and scope."),
    "os.unlink": ("high", "Filesystem deletion is present; validate path ownership and scope."),
    "os.rmdir": ("high", "Directory removal is present; validate path ownership and scope."),
    "shutil.rmtree": ("high", "Recursive filesystem deletion is present; validate path ownership and scope."),
    "pathlib.Path.unlink": ("high", "Filesystem deletion is present; validate path ownership and scope."),
    "pathlib.Path.rmdir": ("high", "Directory removal is present; validate path ownership and scope."),
    "os.system": ("critical", "Shell command execution is present."),
    "os.popen": ("critical", "Shell command execution is present."),
    "os.execl": ("critical", "Direct process replacement or execution is present."),
    "os.execlp": ("critical", "Direct process replacement or execution is present."),
    "os.execle": ("critical", "Direct process replacement or execution is present."),
    "os.execv": ("critical", "Direct process replacement or execution is present."),
    "os.execvp": ("critical", "Direct process replacement or execution is present."),
    "os.execve": ("critical", "Direct process replacement or execution is present."),
    "os.execvpe": ("critical", "Direct process replacement or execution is present."),
    "os.spawnl": ("high", "Child process creation is present."),
    "os.spawnle": ("high", "Child process creation is present."),
    "os.spawnlp": ("high", "Child process creation is present."),
    "os.spawnlpe": ("high", "Child process creation is present."),
    "os.spawnv": ("high", "Child process creation is present."),
    "os.spawnve": ("high", "Child process creation is present."),
    "os.spawnvp": ("high", "Child process creation is present."),
    "os.spawnvpe": ("high", "Child process creation is present."),
    "subprocess.run": ("high", "External process execution is present."),
    "subprocess.Popen": ("high", "External process execution is present."),
    "subprocess.call": ("high", "External process execution is present."),
    "subprocess.check_output": ("high", "External process execution is present."),
    "subprocess.getoutput": ("high", "Shell command execution is present."),
    "subprocess.getstatusoutput": ("high", "Shell command execution is present."),
    "asyncio.create_subprocess_shell": ("critical", "Asynchronous shell command execution is present."),
    "asyncio.create_subprocess_exec": ("high", "Asynchronous external process execution is present."),
    "pty.spawn": ("high", "Pseudo-terminal process execution is present."),
    "pickle.load": ("critical", "Deserializing untrusted pickle data can execute code."),
    "pickle.loads": ("critical", "Deserializing untrusted pickle data can execute code."),
    "marshal.loads": ("high", "Deserializing marshal data from untrusted sources is unsafe."),
    "yaml.load": ("high", "yaml.load may construct arbitrary Python objects without a safe loader."),
    "ctypes.CDLL": ("high", "Loading native libraries crosses the Python memory-safety boundary."),
    "ctypes.WinDLL": ("high", "Loading native libraries crosses the Python memory-safety boundary."),
    "socket.create_connection": ("medium", "Outbound network connections are present."),
    "socket.socket": ("medium", "Raw socket access is present."),
}

_DECISION_NODES = (
    ast.If, ast.For, ast.AsyncFor, ast.While, ast.IfExp,
    ast.comprehension, ast.ExceptHandler,
)


def _dotted_name(node: ast.AST) -> str | None:
    parts: list[str] = []
    current = node
    while isinstance(current, ast.Attribute):
        parts.append(current.attr)
        current = current.value
    if isinstance(current, ast.Name):
        parts.append(current.id)
        return ".".join(reversed(parts))
    return None


def _walk_with_depth(root: ast.AST) -> tuple[list[tuple[ast.AST, int]], int]:
    rows: list[tuple[ast.AST, int]] = []
    stack = [(root, 1)]
    maximum_depth = 0
    while stack:
        node, depth = stack.pop()
        rows.append((node, depth))
        if len(rows) > MAX_AST_NODES:
            raise OverflowError("source_ast_too_large")
        maximum_depth = max(maximum_depth, depth)
        for child in ast.iter_child_nodes(node):
            stack.append((child, depth + 1))
    return rows, maximum_depth


def _function_complexity(function: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    complexity = 1
    stack = list(function.body)
    while stack:
        node = stack.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        if isinstance(node, _DECISION_NODES):
            complexity += 1
        elif isinstance(node, ast.BoolOp):
            complexity += max(0, len(node.values) - 1)
        stack.extend(ast.iter_child_nodes(node))
    return complexity


def _shadowed_import_names(tree: ast.AST, aliases: dict[str, str]) -> set[str]:
    """Conservatively find import names rebound anywhere in the submitted module.

    This intentionally prefers missed alias findings over falsely treating a
    local parameter/variable as the imported module or function.
    """
    bound: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            bound.add(node.id)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bound.add(node.name)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                args = node.args
                bound.update(arg.arg for arg in (
                    *args.posonlyargs, *args.args, *args.kwonlyargs
                ))
                if args.vararg:
                    bound.add(args.vararg.arg)
                if args.kwarg:
                    bound.add(args.kwarg.arg)
        elif isinstance(node, ast.Lambda):
            args = node.args
            bound.update(arg.arg for arg in (
                *args.posonlyargs, *args.args, *args.kwonlyargs
            ))
            if args.vararg:
                bound.add(args.vararg.arg)
            if args.kwarg:
                bound.add(args.kwarg.arg)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            bound.add(node.name)
    return set(aliases).intersection(bound)


def _canonical_call_name(node: ast.AST, aliases: dict[str, str]) -> str | None:
    """Resolve straightforward, non-shadowed import aliases."""
    name = _dotted_name(node)
    if not name:
        return None
    head, separator, tail = name.partition(".")
    canonical = aliases.get(head, head)
    return canonical + (separator + tail if separator else "")


def analyze_python_source(payload: dict[str, Any]) -> dict[str, Any]:
    """Return deterministic syntax, structure, complexity and risk indicators."""
    source = payload.get("code")
    if not isinstance(source, str) or not source.strip():
        return {"ok": False, "error": "code_must_be_non_empty_text"}
    if len(source) > MAX_SOURCE_CHARS:
        return {"ok": False, "error": "source_too_large", "max_characters": MAX_SOURCE_CHARS}

    try:
        tree = ast.parse(source, filename="<submitted-source>", mode="exec", type_comments=True)
    except SyntaxError as exc:
        return {
            "ok": True,
            "valid_syntax": False,
            "syntax_error": {
                "message": (exc.msg or "invalid syntax")[:240],
                "line": exc.lineno,
                "column": exc.offset,
            },
            "analysis_scope": "Static AST parsing only; source was not executed.",
        }
    except (ValueError, MemoryError, RecursionError):
        return {"ok": False, "error": "source_could_not_be_parsed"}

    try:
        rows, maximum_depth = _walk_with_depth(tree)
    except OverflowError:
        return {"ok": False, "error": "source_ast_too_large", "max_ast_nodes": MAX_AST_NODES}
    except RecursionError:
        return {"ok": False, "error": "source_structure_too_deep"}

    imports: set[str] = set()
    import_aliases: dict[str, str] = {}
    # Resolve imports before scanning calls so source order cannot hide aliases.
    for import_node in ast.walk(tree):
        if isinstance(import_node, ast.Import):
            for imported in import_node.names:
                local_name = imported.asname or imported.name.split(".")[0]
                import_aliases[local_name] = (
                    imported.name if imported.asname else imported.name.split(".")[0]
                )
        elif isinstance(import_node, ast.ImportFrom) and import_node.module:
            for imported in import_node.names:
                if imported.name != "*":
                    import_aliases[imported.asname or imported.name] = (
                        f"{import_node.module}.{imported.name}"
                    )
    shadowed_aliases = _shadowed_import_names(tree, import_aliases)
    safe_import_aliases = {
        name: target for name, target in import_aliases.items()
        if name not in shadowed_aliases
    }
    functions: list[dict[str, Any]] = []
    classes: list[dict[str, Any]] = []
    findings: list[dict[str, Any]] = []
    decision_points = 0
    for node, _depth in rows:
        if isinstance(node, ast.Import):
            imports.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if len(functions) < MAX_REPORTED_FUNCTIONS:
                args = node.args
                argument_count = (
                    len(args.posonlyargs) + len(args.args) + len(args.kwonlyargs)
                    + int(args.vararg is not None) + int(args.kwarg is not None)
                )
                functions.append({
                    "name": node.name,
                    "line": node.lineno,
                    "cyclomatic_complexity": _function_complexity(node),
                    "argument_count": argument_count,
                    "async": isinstance(node, ast.AsyncFunctionDef),
                })
        elif isinstance(node, ast.ClassDef):
            if len(classes) < MAX_REPORTED_FUNCTIONS:
                classes.append({"name": node.name, "line": node.lineno})
        if isinstance(node, _DECISION_NODES):
            decision_points += 1
        if isinstance(node, ast.Call):
            name = _canonical_call_name(node.func, safe_import_aliases)
            if name in _DANGEROUS_CALLS:
                severity, message = _DANGEROUS_CALLS[name]
                findings.append({
                    "rule": "sensitive_api_call",
                    "severity": severity,
                    "api": name,
                    "line": getattr(node, "lineno", None),
                    "message": message,
                })

    source_lines = source.splitlines()
    return {
        "ok": True,
        "valid_syntax": True,
        "metrics": {
            "source_lines": len(source_lines),
            "non_empty_lines": sum(bool(line.strip()) for line in source_lines),
            "ast_node_count": len(rows),
            "maximum_ast_depth": maximum_depth,
            "import_count": len(imports),
            "function_count": sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for n, _ in rows),
            "class_count": sum(isinstance(n, ast.ClassDef) for n, _ in rows),
            "decision_point_count": decision_points,
        },
        "imports": sorted(imports),
        "resolved_import_alias_count": len(safe_import_aliases),
        "shadowed_import_alias_count": len(shadowed_aliases),
        "functions": functions,
        "functions_truncated": sum(
            isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for n, _ in rows
        ) > MAX_REPORTED_FUNCTIONS,
        "classes": classes,
        "findings": findings,
        "risk_summary": {
            "finding_count": len(findings),
            "highest_severity": next(
                (level for level in ("critical", "high", "medium", "low")
                 if any(item["severity"] == level for item in findings)),
                "none",
            ),
        },
        "analysis_scope": (
            "Static AST inspection with straightforward import-alias resolution. Aliases rebound or used as parameters anywhere in the module are excluded conservatively, which can miss valid alias calls elsewhere. Indirect calls, dynamic getattr, reflection, monkey-patching and runtime dispatch may evade detection. No imports, execution, network access or filesystem access "
            "were performed. Findings are review indicators, not a safety certification."
        ),
    }
