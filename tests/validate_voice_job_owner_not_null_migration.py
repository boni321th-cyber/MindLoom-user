"""Validate the forward-only voice-job owner NOT NULL migration on disposable PostgreSQL."""
from __future__ import annotations

import os
from pathlib import Path

import psycopg
from psycopg import errors
from psycopg.conninfo import make_conninfo


ROOT = Path(__file__).resolve().parents[1]
MIGRATIONS = ROOT / "supabase" / "migrations"
TEST_DB = "mindloom_voice_owner_not_null_test"
OWNER_MIGRATION = MIGRATIONS / "20261223160045_mindloom_voice_job_ownership.sql"
NOT_NULL_MIGRATION = MIGRATIONS / "20270102082807_mindloom_voice_job_owner_not_null.sql"


def dsn(database: str) -> str:
    return make_conninfo(
        host=os.environ.get("PGHOST", "localhost"),
        port=os.environ.get("PGPORT", "5432"),
        user=os.environ.get("PGUSER", "postgres"),
        password=os.environ.get("PGPASSWORD", "postgres"),
        dbname=database,
    )


def execute_simple_sql(cursor, source: str) -> None:
    for statement in source.split(";"):
        if statement.strip():
            cursor.execute(statement)


def main() -> None:
    owner_sql = OWNER_MIGRATION.read_text(encoding="utf-8")
    migration_sql = NOT_NULL_MIGRATION.read_text(encoding="utf-8")
    marker = "\nALTER TABLE public.voice_generation_jobs"
    if marker not in migration_sql:
        raise AssertionError("NOT NULL migration is missing its final ALTER TABLE statement")
    preflight_sql, alter_tail = migration_sql.split(marker, 1)
    alter_sql = "ALTER TABLE public.voice_generation_jobs" + alter_tail

    with psycopg.connect(dsn("postgres"), autocommit=True) as admin:
        admin.execute(f"DROP DATABASE IF EXISTS {TEST_DB} WITH (FORCE)")
        admin.execute(f"CREATE DATABASE {TEST_DB}")
        for role in ("anon", "authenticated", "service_role"):
            existing = admin.execute(
                "SELECT 1 FROM pg_roles WHERE rolname = %s",
                (role,),
            ).fetchone()
            if not existing:
                admin.execute(f'CREATE ROLE "{role}"')

    try:
        with psycopg.connect(dsn(TEST_DB)) as connection:
            with connection.cursor() as cursor:
                cursor.execute("CREATE SCHEMA auth")
                cursor.execute("CREATE TABLE auth.users (id uuid PRIMARY KEY)")
                cursor.execute("""
                    CREATE TABLE public.voice_generation_jobs (
                        id uuid PRIMARY KEY,
                        status text NOT NULL CHECK (
                            status IN ('queued', 'processing', 'completed', 'failed')
                        ),
                        result jsonb,
                        error jsonb,
                        created_at timestamptz NOT NULL DEFAULT now(),
                        expires_at timestamptz NOT NULL DEFAULT (now() + interval '10 minutes')
                    )
                """)
                execute_simple_sql(cursor, owner_sql)
                cursor.execute("ALTER TABLE public.voice_generation_jobs ENABLE ROW LEVEL SECURITY")
                cursor.execute("REVOKE ALL ON TABLE public.voice_generation_jobs FROM anon, authenticated")
                cursor.execute("GRANT ALL ON TABLE public.voice_generation_jobs TO service_role")

                owner_id = "11111111-1111-4111-8111-111111111111"
                cursor.execute("INSERT INTO auth.users (id) VALUES (%s)", (owner_id,))
                cursor.execute(
                    "INSERT INTO public.voice_generation_jobs (id, status) "
                    "VALUES ('00000000-0000-0000-0000-000000000001', 'completed')"
                )
                cursor.execute(
                    "INSERT INTO public.voice_generation_jobs (id, status, user_id) "
                    "VALUES ('00000000-0000-0000-0000-000000000002', 'queued', %s)",
                    (owner_id,),
                )

                # A legacy NULL owner must stop the migration before ALTER TABLE runs.
                cursor.execute("SAVEPOINT owner_preflight_failure")
                try:
                    cursor.execute(preflight_sql)
                except errors.NotNullViolation as exc:
                    if "existing rows have no owner" not in str(exc):
                        raise AssertionError(f"Unexpected preflight error: {exc}") from exc
                    cursor.execute("ROLLBACK TO SAVEPOINT owner_preflight_failure")
                else:
                    raise AssertionError("Migration preflight accepted a legacy NULL owner")
                finally:
                    cursor.execute("RELEASE SAVEPOINT owner_preflight_failure")

                cursor.execute(
                    "SELECT is_nullable FROM information_schema.columns "
                    "WHERE table_schema='public' AND table_name='voice_generation_jobs' "
                    "AND column_name='user_id'"
                )
                assert cursor.fetchone()[0] == "YES", "failed preflight must leave schema unchanged"

                cursor.execute(
                    "DELETE FROM public.voice_generation_jobs "
                    "WHERE id='00000000-0000-0000-0000-000000000001'"
                )
                cursor.execute(preflight_sql)
                cursor.execute(alter_sql)

                cursor.execute(
                    "SELECT is_nullable FROM information_schema.columns "
                    "WHERE table_schema='public' AND table_name='voice_generation_jobs' "
                    "AND column_name='user_id'"
                )
                assert cursor.fetchone()[0] == "NO", "user_id must be NOT NULL"

                # A valid owner remains accepted.
                cursor.execute(
                    "INSERT INTO public.voice_generation_jobs (id, status, user_id) "
                    "VALUES ('00000000-0000-0000-0000-000000000003', 'queued', %s)",
                    (owner_id,),
                )

                # A NULL owner is rejected by the database constraint.
                cursor.execute("SAVEPOINT null_owner_insert")
                try:
                    cursor.execute(
                        "INSERT INTO public.voice_generation_jobs (id, status, user_id) "
                        "VALUES ('00000000-0000-0000-0000-000000000004', 'queued', NULL)"
                    )
                except errors.NotNullViolation:
                    cursor.execute("ROLLBACK TO SAVEPOINT null_owner_insert")
                else:
                    raise AssertionError("NULL owner insert unexpectedly succeeded")
                finally:
                    cursor.execute("RELEASE SAVEPOINT null_owner_insert")

                # Unknown owners remain rejected by the existing FK.
                cursor.execute("SAVEPOINT invalid_owner_insert")
                try:
                    cursor.execute(
                        "INSERT INTO public.voice_generation_jobs (id, status, user_id) "
                        "VALUES ('00000000-0000-0000-0000-000000000005', 'queued', "
                        "'22222222-2222-4222-8222-222222222222')"
                    )
                except errors.ForeignKeyViolation:
                    cursor.execute("ROLLBACK TO SAVEPOINT invalid_owner_insert")
                else:
                    raise AssertionError("Unknown owner UUID unexpectedly passed the FK")
                finally:
                    cursor.execute("RELEASE SAVEPOINT invalid_owner_insert")

                cursor.execute(
                    "SELECT relrowsecurity FROM pg_class "
                    "WHERE oid='public.voice_generation_jobs'::regclass"
                )
                assert cursor.fetchone()[0] is True, "RLS must remain enabled"

                for role in ("anon", "authenticated"):
                    cursor.execute(
                        "SELECT has_table_privilege(%s, "
                        "'public.voice_generation_jobs', 'SELECT')",
                        (role,),
                    )
                    assert cursor.fetchone()[0] is False, f"{role} must not gain SELECT"
                cursor.execute(
                    "SELECT has_table_privilege('service_role', "
                    "'public.voice_generation_jobs', 'SELECT')"
                )
                assert cursor.fetchone()[0] is True, "service_role access must remain intact"

                cursor.execute(
                    "DELETE FROM auth.users WHERE id=%s",
                    (owner_id,),
                )
                cursor.execute(
                    "SELECT count(*) FROM public.voice_generation_jobs "
                    "WHERE user_id=%s",
                    (owner_id,),
                )
                assert cursor.fetchone()[0] == 0, "owner FK cascade must remain intact"

        print(
            "Voice owner NOT NULL migration: null-row preflight, rollback safety, "
            "valid owner insert, NULL rejection, FK, RLS and grants PASS"
        )
    finally:
        with psycopg.connect(dsn("postgres"), autocommit=True) as admin:
            admin.execute(f"DROP DATABASE IF EXISTS {TEST_DB} WITH (FORCE)")


if __name__ == "__main__":
    main()
