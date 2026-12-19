"""Bounded SQL AST inspection for Computer Science learning.

This adapter parses learner-supplied SQL but never connects to a database or
executes statements. Findings describe syntax-tree structure, not query safety.
"""
from __future__ import annotations

from typing import Any

MAX_SQL_CHARS = 20_000
MAX_STATEMENTS = 10
MAX_AST_NODES = 12_000
_ALLOWED_DIALECTS = {"generic", "postgres", "mysql", "sqlite", "bigquery"}
_WRITE_TYPES = {"Insert", "Update", "Delete", "Create", "Drop", "Alter", "Merge", "TruncateTable", "Replace", "Copy"}
# Only these top-level statement classes are positively classified as read-only.
# Unknown dialect commands and transaction/control statements remain unclassified.
_READ_ONLY_TYPES = {"Select", "Union", "Intersect", "Except", "Values"}
_SIDE_EFFECT_NODE_TYPES = {"Into", "Lock", "Command"}


def analyze_sql_source(payload: dict[str, Any]) -> dict[str, Any]:
    """Parse bounded SQL and summarize its structure without execution."""
    sql = payload.get("sql")
    if not isinstance(sql, str) or not sql.strip():
        return {"ok": False, "error": "sql_must_be_non_empty_text"}
    if len(sql) > MAX_SQL_CHARS:
        return {"ok": False, "error": "sql_too_large", "max_characters": MAX_SQL_CHARS}

    dialect = payload.get("dialect", "generic")
    if not isinstance(dialect, str) or dialect not in _ALLOWED_DIALECTS:
        return {"ok": False, "error": "unsupported_sql_dialect",
                "supported_dialects": sorted(_ALLOWED_DIALECTS)}
    try:
        from sqlglot import exp, parse
        expressions = [node for node in parse(sql, read=None if dialect == "generic" else dialect)
                       if node is not None]
    except ImportError:
        return {"ok": False, "error": "optional_dependency_unavailable",
                "dependency": "sqlglot", "install_profile": "requirements-optional/computer-science.txt"}
    except Exception as exc:
        return {"ok": False, "error": "sql_parse_failed",
                "parser_error": type(exc).__name__}

    if not expressions:
        return {"ok": False, "error": "no_sql_statements_found"}
    if len(expressions) > MAX_STATEMENTS:
        return {"ok": False, "error": "too_many_sql_statements",
                "max_statements": MAX_STATEMENTS}

    statement_types: list[str] = []
    tables: set[str] = set()
    columns: set[str] = set()
    joins = predicates = aggregations = subqueries = placeholders = 0
    node_count = 0
    write_statements = 0
    unclassified_statements = 0
    nested_write_nodes = 0
    side_effect_nodes = 0
    for expression in expressions:
        statement_type = type(expression).__name__
        statement_types.append(statement_type)
        write_statements += int(statement_type in _WRITE_TYPES)
        unclassified_statements += int(
            statement_type not in _WRITE_TYPES and statement_type not in _READ_ONLY_TYPES
        )
        for node in expression.walk():
            node_count += 1
            if node_count > MAX_AST_NODES:
                return {"ok": False, "error": "sql_ast_too_large",
                        "max_ast_nodes": MAX_AST_NODES}
            kind = type(node).__name__
            if node is not expression and kind in _WRITE_TYPES:
                nested_write_nodes += 1
            if kind in _SIDE_EFFECT_NODE_TYPES:
                side_effect_nodes += 1
            if kind == "Table":
                name = getattr(node, "name", "")
                if name:
                    tables.add(str(name)[:256])
            elif kind == "Column":
                name = getattr(node, "name", "")
                if name:
                    columns.add(str(name)[:256])
            elif kind == "Join":
                joins += 1
            elif kind in {"Where", "Having"}:
                predicates += 1
            elif kind == "Subquery":
                subqueries += 1
            elif kind == "Placeholder":
                placeholders += 1
            # SQLGlot's aggregate-function base class includes COUNT/SUM/AVG/etc.
            if isinstance(node, exp.AggFunc):
                aggregations += 1

    return {
        "ok": True,
        "dialect": dialect,
        "statement_count": len(expressions),
        "statement_types": statement_types,
        "read_only": (
            write_statements == 0 and nested_write_nodes == 0
            and side_effect_nodes == 0 and unclassified_statements == 0
        ),
        "read_only_status": (
            "contains_write" if write_statements or nested_write_nodes else
            "contains_lock_or_side_effect_clause" if side_effect_nodes else
            "unknown_or_non_read_only_statement" if unclassified_statements else
            "read_only"
        ),
        "write_statement_count": write_statements + nested_write_nodes,
        "unclassified_statement_count": unclassified_statements,
        "side_effect_clause_count": side_effect_nodes,
        "tables": sorted(tables),
        "columns": sorted(columns),
        "metrics": {
            "ast_node_count": node_count,
            "join_count": joins,
            "predicate_clause_count": predicates,
            "aggregate_function_count": aggregations,
            "subquery_count": subqueries,
            "placeholder_count": placeholders,
        },
        "analysis_scope": (
            "SQLGlot AST parsing only. No database connection, statement execution, "
            "schema lookup, permission check or query-plan analysis was performed. "
            "A read-only syntax tree is not a guarantee that a query is safe."
        ),
        "tool": "SQLGlot",
    }
