"""Bounded, non-executing SQL AST inspection using optional SQLGlot."""
from __future__ import annotations

from typing import Any


_MAX_SQL_LENGTH = 10_000
_MAX_STATEMENTS = 10
_MAX_AST_NODES = 3_000
_MAX_NESTING_DEPTH = 40
_MAX_LEXICAL_TOKENS = 2_000
_ALLOWED_DIALECTS = {"", "sqlite", "postgres", "mysql", "duckdb", "bigquery", "snowflake", "tsql"}


def _preflight_sql(source: str) -> tuple[int, int, int]:
    """Bound nesting, non-empty statements and lexical complexity before parsing."""
    depth = 0
    maximum_depth = 0
    tokens = 0
    statements = 0
    statement_has_content = False
    index = 0
    length = len(source)
    while index < length:
        char = source[index]
        next_char = source[index + 1] if index + 1 < length else ""

        if char in ("'", '"', chr(96)):
            quote = char
            index += 1
            while index < length:
                if source[index] == "\\":
                    index += 2
                    continue
                if source[index] == quote:
                    if index + 1 < length and source[index + 1] == quote:
                        index += 2
                        continue
                    index += 1
                    break
                index += 1
            tokens += 1
            statement_has_content = True
            continue

        if char == "[":
            index += 1
            while index < length:
                if source[index] == "]":
                    if index + 1 < length and source[index + 1] == "]":
                        index += 2
                        continue
                    index += 1
                    break
                index += 1
            tokens += 1
            statement_has_content = True
            continue

        if char == "-" and next_char == "-":
            newline = source.find("\n", index + 2)
            index = length if newline < 0 else newline + 1
            continue
        if char == "/" and next_char == "*":
            end_comment = source.find("*/", index + 2)
            index = length if end_comment < 0 else end_comment + 2
            continue

        if char == "$":
            delimiter_end = source.find("$", index + 1)
            if delimiter_end >= 0:
                tag = source[index:delimiter_end + 1]
                tag_body = tag[1:-1]
                valid_tag = (
                    not tag_body
                    or ((tag_body[0].isalpha() or tag_body[0] == "_")
                        and all(character.isalnum() or character == "_" for character in tag_body))
                )
                if valid_tag:
                    closing = source.find(tag, delimiter_end + 1)
                    if closing >= 0:
                        index = closing + len(tag)
                        tokens += 1
                        statement_has_content = True
                        continue

        if char == "(":
            depth += 1
            maximum_depth = max(maximum_depth, depth)
            tokens += 1
            statement_has_content = True
        elif char == ")":
            depth = max(0, depth - 1)
            tokens += 1
            statement_has_content = True
        elif char == ";":
            if statement_has_content:
                statements += 1
            statement_has_content = False
            tokens += 1
        elif char.isalnum() or char in "_.$":
            tokens += 1
            statement_has_content = True
            while index + 1 < length and (
                source[index + 1].isalnum() or source[index + 1] in "_.$"
            ):
                index += 1
        elif not char.isspace() and char not in ",.":
            tokens += 1
            statement_has_content = True
        index += 1

    if statement_has_content:
        statements += 1
    return maximum_depth, tokens, statements

def _finding(code: str, severity: str, message: str, statement_index: int) -> dict[str, Any]:
    return {
        "code": code,
        "severity": severity,
        "message": message,
        "statement_index": statement_index,
    }


def analyze_sql_source(payload: dict[str, Any]) -> dict[str, Any]:
    """Inspect SQL syntax/shape and common risky patterns; never execute SQL."""
    if not isinstance(payload, dict):
        return {"ok": False, "status": "invalid_input", "error": "payload_must_be_an_object"}
    source = payload.get("sql") or payload.get("code")
    dialect = str(payload.get("dialect") or "").strip().lower()
    if not isinstance(source, str) or not source.strip():
        return {"ok": False, "status": "invalid_input", "error": "sql_source_required"}
    source = source.strip()
    if len(source) > _MAX_SQL_LENGTH:
        return {"ok": False, "status": "invalid_input", "error": "sql_source_exceeds_10000_characters"}
    if dialect not in _ALLOWED_DIALECTS:
        return {"ok": False, "status": "unsupported_dialect", "error": "dialect_not_in_allowlist"}

    nesting_depth, lexical_tokens, statement_count = _preflight_sql(source)
    if nesting_depth > _MAX_NESTING_DEPTH:
        return {"ok": False, "status": "invalid_input", "error": "sql_nesting_depth_exceeds_limit"}
    if lexical_tokens > _MAX_LEXICAL_TOKENS:
        return {"ok": False, "status": "invalid_input", "error": "sql_lexical_token_limit_exceeded"}
    if statement_count > _MAX_STATEMENTS:
        return {"ok": False, "status": "invalid_input", "error": "statement_count_exceeds_limit"}

    try:
        import sqlglot
        from sqlglot import exp
        from sqlglot.errors import ParseError
    except ImportError:
        return {"ok": False, "status": "dependency_missing", "dependency": "sqlglot"}

    try:
        parsed = sqlglot.parse(source, read=dialect or None, max_nodes=_MAX_AST_NODES)
    except ParseError as exc:
        parser_errors = getattr(exc, "errors", []) or []
        return {
            "ok": False,
            "status": "parse_error",
            "parser_errors": [
                {"description": str(item.get("description", "SQL parse error"))[:160],
                 "line": item.get("line"), "col": item.get("col")}
                for item in parser_errors[:8] if isinstance(item, dict)
            ] or [{"description": str(exc)[:160]}],
            "analysis_scope": "Static parser only; SQL was not executed and no database connection was opened.",
        }
    except RecursionError:
        return {"ok": False, "status": "invalid_input", "error": "sql_parser_recursion_limit_exceeded"}
    except MemoryError:
        return {"ok": False, "status": "resource_limit", "error": "sql_parser_memory_limit_exceeded"}
    except (ValueError, TypeError) as exc:
        return {"ok": False, "status": "parser_configuration_error", "error": str(exc)[:160]}

    statements = [statement for statement in parsed if statement is not None]
    if not statements:
        return {"ok": False, "status": "invalid_input", "error": "no_sql_statements_found"}
    if len(statements) > _MAX_STATEMENTS:
        return {"ok": False, "status": "invalid_input", "error": "statement_count_exceeds_limit"}

    findings: list[dict[str, Any]] = []
    statement_summaries = []
    tables: set[str] = set()
    columns: set[str] = set()
    placeholder_type = getattr(exp, "Placeholder", None)
    placeholder_count = 0
    total_nodes = 0

    for index, statement in enumerate(statements):
        nodes = list(statement.walk())
        total_nodes += len(nodes)
        if total_nodes > _MAX_AST_NODES:
            return {"ok": False, "status": "invalid_input", "error": "sql_ast_node_limit_exceeded"}

        statement_type = str(getattr(statement, "key", statement.__class__.__name__)).upper()
        statement_tables = []
        statement_columns = []
        for table in statement.find_all(exp.Table):
            name_parts = [str(getattr(table, key, "") or "") for key in ("catalog", "db", "name")]
            qualified = ".".join(part for part in name_parts if part)
            if qualified:
                statement_tables.append(qualified)
                tables.add(qualified)
        for column in statement.find_all(exp.Column):
            name = str(getattr(column, "name", "") or "")
            table_name = str(getattr(column, "table", "") or "")
            qualified = f"{table_name}.{name}" if table_name else name
            if qualified:
                statement_columns.append(qualified)
                columns.add(qualified)
        if placeholder_type is not None:
            placeholder_count += sum(1 for _ in statement.find_all(placeholder_type))

        if isinstance(statement, exp.Delete) and statement.args.get("where") is None:
            findings.append(_finding(
                "delete_without_where", "high",
                "DELETE has no WHERE clause and may affect every row.", index,
            ))
        if isinstance(statement, exp.Update) and statement.args.get("where") is None:
            findings.append(_finding(
                "update_without_where", "high",
                "UPDATE has no WHERE clause and may modify every row.", index,
            ))
        if isinstance(statement, exp.Drop):
            findings.append(_finding(
                "drop_statement", "high",
                "DROP is a destructive schema operation; verify target and migration intent.", index,
            ))
        if isinstance(statement, exp.TruncateTable):
            findings.append(_finding(
                "truncate_statement", "high",
                "TRUNCATE removes table rows; verify target and recovery plan.", index,
            ))
        if isinstance(statement, exp.Alter):
            findings.append(_finding(
                "alter_statement", "medium",
                "ALTER changes schema and should be reviewed before execution.", index,
            ))
        if isinstance(statement, exp.Select):
            for projection in statement.expressions:
                if isinstance(projection, exp.Star) or (
                    isinstance(projection, exp.Column) and isinstance(projection.this, exp.Star)
                ):
                    findings.append(_finding(
                        "select_star", "low",
                        "SELECT * can transfer unnecessary columns and make schemas brittle.", index,
                    ))
                    break

        statement_summaries.append({
            "index": index,
            "type": statement_type,
            "tables": sorted(set(statement_tables)),
            "columns": sorted(set(statement_columns)),
            "ast_node_count": len(nodes),
        })

    if len(statements) > 1:
        findings.append(_finding(
            "multiple_statements", "medium",
            "Input contains multiple SQL statements; review each statement independently.", -1,
        ))

    severity_counts = {
        severity: sum(1 for item in findings if item["severity"] == severity)
        for severity in ("high", "medium", "low")
    }
    return {
        "ok": True,
        "status": "analysis_complete_with_findings" if findings else "analysis_complete",
        "parser_status": "accepted",
        "dialect": dialect or "sqlglot_default",
        "statement_count": len(statements),
        "statements": statement_summaries,
        "tables": sorted(tables),
        "columns": sorted(columns),
        "parameterization": {
            "placeholder_count": placeholder_count,
            "status": "placeholders_present" if placeholder_count else "no_placeholder_detected",
            "note": "Absence of placeholders is not proof of SQL injection; review how application values are bound.",
        },
        "findings": findings,
        "risk_summary": {
            "finding_count": len(findings),
            "severity_counts": severity_counts,
        },
        "security_guarantee": False,
        "analysis_scope": (
            "Static SQL AST inspection only. SQL was not executed and no database connection was opened. "
            "SQLGlot is intentionally lenient: parser acceptance does not prove the target database will execute it. "
            "Findings are heuristic and not exhaustive; this is not a SQL-injection detector or security boundary."
        ),
    }
