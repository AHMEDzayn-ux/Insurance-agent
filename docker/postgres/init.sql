DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'claims_migration') THEN
        CREATE ROLE claims_migration LOGIN PASSWORD 'local-migration-only' NOSUPERUSER NOCREATEDB NOCREATEROLE;
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'claims_runtime') THEN
        CREATE ROLE claims_runtime LOGIN PASSWORD 'local-runtime-only' NOSUPERUSER NOCREATEDB NOCREATEROLE;
    END IF;
END $$;
ALTER DATABASE claims OWNER TO claims_migration;
ALTER SCHEMA public OWNER TO claims_migration;
GRANT CONNECT ON DATABASE claims TO claims_runtime;
