"""Ensure deployable Supabase migrations exactly match the recovered applied ledger."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEPLOYABLE = ROOT / "supabase" / "migrations"
RECOVERED = ROOT / "tests" / "fixtures" / "supabase_migration_ledger"
SUPERSEDED = ROOT / "tests" / "fixtures" / "superseded_migration_sources"
PENDING = ROOT / "tests" / "fixtures" / "pending_supabase_migrations"


def main() -> None:
    applied = {path.name: path.read_bytes() for path in RECOVERED.glob("*.sql")}
    pending = {path.name: path.read_bytes() for path in PENDING.glob("*.sql")}
    overlap = sorted(set(applied) & set(pending))
    if overlap:
        raise AssertionError(f"Migration cannot be both applied and pending: {overlap}")

    expected = {**applied, **pending}
    actual = {path.name: path.read_bytes() for path in DEPLOYABLE.glob("*.sql")}

    missing = sorted(set(expected) - set(actual))
    unexpected = sorted(set(actual) - set(expected))
    if missing or unexpected:
        raise AssertionError(
            f"Migration directory does not match recovered applied ledger plus "
            f"reviewed pending migrations. Missing={missing}; unexpected={unexpected}"
        )

    drifted = sorted(name for name in expected if expected[name] != actual[name])
    if drifted:
        raise AssertionError(f"Migration SQL differs from its applied/pending fixture: {drifted}")

    obsolete_public_limiter = SUPERSEDED / "20261220000000_mindloom_api_rate_limits.sql"
    if not obsolete_public_limiter.exists():
        raise AssertionError("Superseded public-schema rate limiter source was not preserved")

    print(
        f"Migration source alignment: PASS "
        f"({len(applied)} exact applied migrations + {len(pending)} reviewed pending migration)"
    )


if __name__ == "__main__":
    main()
