"""Replay the recovered hosted migration ledger in a disposable PostgreSQL database."""
from __future__ import annotations

import os
from pathlib import Path

import psycopg

FIXTURES = Path(__file__).parent / "fixtures" / "supabase_migration_ledger"
DATABASE = "mindloom_migration_replay"


def connection_kwargs(database: str) -> dict[str, str]:
    return {
        "host": os.environ.get("PGHOST", "localhost"),
        "port": os.environ.get("PGPORT", "5432"),
        "user": os.environ.get("PGUSER", "postgres"),
        "password": os.environ.get("PGPASSWORD", "postgres"),
        "dbname": database,
    }


def main() -> None:
    migrations = sorted(FIXTURES.glob("*.sql"))
    if len(migrations) != 13:
        raise AssertionError(f"Expected 13 recovered migrations, found {len(migrations)}")

    # CI uses a disposable PostgreSQL service. Create a separate database so
    # this replay cannot collide with any other migration-validation fixture.
    with psycopg.connect(**connection_kwargs("postgres"), autocommit=True) as admin:
        admin.execute(f'CREATE DATABASE "{DATABASE}"')

    with psycopg.connect(**connection_kwargs(DATABASE)) as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                DO $$
                BEGIN
                  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'anon') THEN
                    CREATE ROLE anon NOLOGIN;
                  END IF;
                  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'authenticated') THEN
                    CREATE ROLE authenticated NOLOGIN;
                  END IF;
                  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'service_role') THEN
                    CREATE ROLE service_role NOLOGIN;
                  END IF;
                END $$;
            """)
            cursor.execute("CREATE SCHEMA auth")
            cursor.execute("CREATE TABLE auth.users (id uuid PRIMARY KEY)")
            cursor.execute("""
                CREATE FUNCTION auth.uid() RETURNS uuid
                LANGUAGE sql STABLE
                AS $$
                  SELECT NULLIF(current_setting('request.jwt.claim.sub', true), '')::uuid
                $$;
            """)
            cursor.execute("GRANT USAGE ON SCHEMA auth TO anon, authenticated, service_role")
            cursor.execute("GRANT EXECUTE ON FUNCTION auth.uid() TO anon, authenticated, service_role")

            for migration in migrations:
                cursor.execute(migration.read_text(encoding="utf-8"))

            cursor.execute("""
                SELECT count(*) FROM information_schema.tables
                WHERE table_schema = 'public'
                  AND table_name = ANY (ARRAY[
                    'student_profiles', 'learning_sessions', 'assessment_attempts',
                    'skill_mastery', 'error_patterns', 'learning_recommendations',
                    'platform_settings', 'activity_events', 'admin_audit_log',
                    'assessment_questions', 'voice_generation_jobs'
                  ])
            """)
            if cursor.fetchone()[0] != 11:
                raise AssertionError("Recovered migration replay did not create all 11 expected tables")

            cursor.execute("""
                SELECT relrowsecurity FROM pg_class
                WHERE oid = 'public.voice_generation_jobs'::regclass
            """)
            if cursor.fetchone()[0] is not True:
                raise AssertionError("Voice jobs table must have RLS enabled")

            cursor.execute("""
                SELECT
                  has_table_privilege('anon', 'public.voice_generation_jobs', 'SELECT'),
                  has_table_privilege('authenticated', 'public.voice_generation_jobs', 'SELECT'),
                  has_table_privilege('service_role', 'public.voice_generation_jobs', 'SELECT')
            """)
            privileges = cursor.fetchone()
            if privileges != (False, False, True):
                raise AssertionError(f"Unexpected voice-job table grants: {privileges}")

            user_a = "11111111-1111-4111-8111-111111111111"
            user_b = "22222222-2222-4222-8222-222222222222"
            cursor.execute(
                "INSERT INTO auth.users (id) VALUES (%s), (%s)",
                (user_a, user_b),
            )

        connection.commit()

        with connection.cursor() as cursor:
            cursor.execute("SET LOCAL ROLE authenticated")
            cursor.execute("SELECT set_config('request.jwt.claim.sub', %s, true)", (user_a,))
            cursor.execute("SELECT user_id FROM public.student_profiles ORDER BY user_id")
            visible = [str(row[0]) for row in cursor.fetchall()]
            if visible != [user_a]:
                raise AssertionError(f"RLS owner isolation failed: user A saw {visible}")

    print("Recovered Supabase migration ledger replay: PASS (13 migrations, 11 tables, voice grants, profile RLS isolation)")


if __name__ == "__main__":
    main()
