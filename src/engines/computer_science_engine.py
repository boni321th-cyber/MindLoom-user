"""Computer Science engine with bounded, non-executing Python and SQL analysis."""
from src.engines.demand_driven_subject_engine import CapabilitySpec
from src.engines.python_static_analysis import analyze_python_source
from src.engines.sql_static_analysis import analyze_sql_source
from src.engines.source_grounded_subject_engine import SourceGroundedSubjectEngine


class ComputerScienceEngine(SourceGroundedSubjectEngine):
    """Question-driven CS engine with deterministic Python and SQL static-analysis tools."""

    def __init__(self):
        super().__init__("computer_science", "Computer Science", version="0.2.0")
        self.declare_capability(CapabilitySpec(
            "python_static_analysis",
            "Inspect Python syntax, structure, function complexity and sensitive API usage without executing code",
            loader=lambda: analyze_python_source,
            required_fields=("code",),
            version="1.0",
        ))
        self.declare_capability(CapabilitySpec(
            "sql_static_analysis",
            "Parse bounded SQL into a structural summary without connecting to or executing against a database",
            loader=lambda: analyze_sql_source,
            required_fields=("sql",),
            version="1.0",
        ))


def create_engine():
    return ComputerScienceEngine()
