#!/bin/bash
set -e

# Runs once, when the database volume is first created (fresh installs only).
# jobs_loader: owns the tables and loads data. Not a superuser.
# jobs_reader: read-only, for Power BI.
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<EOSQL
  CREATE ROLE jobs_loader LOGIN PASSWORD '$POSTGRES_LOADER_PASSWORD';
  CREATE ROLE jobs_reader LOGIN PASSWORD '$POSTGRES_READONLY_PASSWORD';
  GRANT CONNECT ON DATABASE $POSTGRES_DB TO jobs_loader, jobs_reader;
  GRANT USAGE, CREATE ON SCHEMA public TO jobs_loader;
  GRANT USAGE ON SCHEMA public TO jobs_reader;
  ALTER DEFAULT PRIVILEGES FOR ROLE jobs_loader IN SCHEMA public GRANT SELECT ON TABLES TO jobs_reader;
  GRANT CREATE ON DATABASE $POSTGRES_DB TO jobs_loader;
  CREATE SCHEMA IF NOT EXISTS analytics AUTHORIZATION jobs_loader;
  GRANT USAGE ON SCHEMA analytics TO jobs_reader;
  ALTER DEFAULT PRIVILEGES FOR ROLE jobs_loader IN SCHEMA analytics GRANT SELECT ON TABLES TO jobs_reader;
EOSQL