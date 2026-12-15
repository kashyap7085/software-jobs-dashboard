#!/bin/bash
set -e

# Runs once, when the database volume is first created.
# Creates a read-only role for Power BI: it can read tables but cannot change them.
# Tables created later by jobs_admin are readable by jobs_reader via default privileges.
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<EOSQL
  CREATE ROLE jobs_reader LOGIN PASSWORD '$POSTGRES_READONLY_PASSWORD';
  GRANT CONNECT ON DATABASE $POSTGRES_DB TO jobs_reader;
  GRANT USAGE ON SCHEMA public TO jobs_reader;
  ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO jobs_reader;
EOSQL