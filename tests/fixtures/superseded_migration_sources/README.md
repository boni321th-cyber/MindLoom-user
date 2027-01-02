# Superseded migration source archive

These files were present in the working tree but did not match a version/name
entry in the linked Supabase project's applied migration ledger on 2027-01-02.
They are preserved here for auditability and are intentionally outside
`supabase/migrations`.

The timestamp-renamed files corresponded to applied ledger migrations whose
canonical versions are restored in `supabase/migrations`. The
`20261220000000_mindloom_api_rate_limits.sql` file was not present in the
applied ledger and creates a public-schema rate-limit table/function; the
applied ledger instead records the later private-schema implementation
`20261222025358_restore_private_api_rate_limit_rpc.sql`. Keeping the old
file in the deployable migration directory could cause it to run as pending
and replace the private RPC with the obsolete public-table implementation.

Do not deploy these archived files. They are retained as evidence of source
drift only.

The active migration directory is checked by `tests/verify_supabase_migration_source_alignment.py`; the historical ledger snapshot is replayed separately by `tests/replay_recovered_migration_baseline.py`.
