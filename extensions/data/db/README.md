# .db — database artifact

**Status:** storage-format guidance, not a proprietary database engine.

## Purpose
Store a database in its native format, for example SQLite. Keep schema migrations, provenance, and backup policy alongside the artifact.

## Example schema
```sql
CREATE TABLE experiment (
  id TEXT PRIMARY KEY,
  seed INTEGER NOT NULL,
  result_json TEXT NOT NULL
);
```

## Safety
Do not store credentials in the database. Use transactions, migrations, backups, and least-privilege access. Binary database files must not be replaced with misleading text placeholders.
