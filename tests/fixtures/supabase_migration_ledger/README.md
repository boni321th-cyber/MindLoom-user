# Recovered Supabase migration ledger snapshot

These SQL files are an archival, exact-source recovery of the 13 migration
statements recorded in the linked Supabase project's
`supabase_migrations.schema_migrations` ledger on 2027-01-02.

They are stored under `tests/fixtures` intentionally: this snapshot is evidence
for reconstructing and replaying the applied historical baseline. It is not a
second deployable migration directory and must not be passed to the Supabase CLI
as a new set of pending production migrations.

The source of truth for each file's SQL body is the database ledger's
`statements` array, not the current working-tree migration file. This matters
because some working-tree filenames have different timestamps, some historical
files were absent, and several SQL files have drifted from the exact applied
statement. The replay test uses a disposable PostgreSQL database and does not
connect to or modify the hosted project.
