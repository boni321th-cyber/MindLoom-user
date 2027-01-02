"""Ensure deployable Supabase migrations exactly match the recovered applied ledger."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEPLOYABLE = ROOT / "supabase" / "migrations"
RECOVERED = ROOT / "tests" / "fixtures" / "supabase_migration_ledger"
SUPERSEDED = ROOT / "tests" / "fixtures" / "superseded_migration_sources"


def main() -> None:
    expected = {path.name: path.read_bytes() for path in RECOVERED.glob("*.sql")}
    actual = {path.name: path.read_bytes() for path in DEPLOYABLE.glob("*.sql")}

    missing = sorted(set(expected) - set(actual))
    unexpected = sorted(set(actual) - set(expected))
    if missing or unexpected:
        raise AssertionError(
            f"Migration directory does not match applied ledger. "
            f"Missing={missing}; unexpected={unexpected}"
        )

    drifted = sorted(name for name in expected if expected[name] != actual[name])
    if drifted:
        raise AssertionError(f"Applied migration SQL differs from ledger snapshot: {drifted}")

    obsolete_public_limiter = SUPERSEDED / "20261220000000_mindloom_api_rate_limits.sql"
    if not obsolete_public_limiter.exists():
        raise AssertionError("Superseded public-schema rate limiter source was not preserved")

    print(f"Migration source alignment: PASS ({len(expected)} exact applied migrations; no unledgered deployable files)")


if __name__ == "__main__":
    main()
