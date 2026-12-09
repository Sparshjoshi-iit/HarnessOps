"""Postgres row-level-security store: rows are visible only to their tenant."""

import psycopg


class TenantStore:
    def __init__(self, dsn: str) -> None:
        self.dsn = dsn

    def setup(self) -> None:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            conn.execute("DROP TABLE IF EXISTS tenant_records")
            conn.execute(
                "CREATE TABLE tenant_records ("
                "tenant_id text NOT NULL, id text PRIMARY KEY, payload text NOT NULL)"
            )
            conn.execute("ALTER TABLE tenant_records ENABLE ROW LEVEL SECURITY")
            conn.execute("ALTER TABLE tenant_records FORCE ROW LEVEL SECURITY")
            conn.execute("DROP POLICY IF EXISTS tenant_isolation ON tenant_records")
            conn.execute(
                "CREATE POLICY tenant_isolation ON tenant_records "
                "USING (tenant_id = current_setting('app.tenant_id', true)) "
                "WITH CHECK (tenant_id = current_setting('app.tenant_id', true))"
            )

    def teardown(self) -> None:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            conn.execute("DROP TABLE IF EXISTS tenant_records")

    def insert(self, tenant_id: str, record_id: str, payload: str) -> None:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            conn.execute(
                "INSERT INTO tenant_records (tenant_id, id, payload) VALUES (%s, %s, %s)",
                (tenant_id, record_id, payload),
            )

    def list_records(self, tenant_id: str) -> list[tuple[str, str]]:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            rows = conn.execute("SELECT id, payload FROM tenant_records").fetchall()
        return [(str(row[0]), str(row[1])) for row in rows]
