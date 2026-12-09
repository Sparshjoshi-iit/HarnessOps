"""Tenant-scoped FastAPI app; the X-Tenant header selects the tenant."""

from fastapi import FastAPI, Header
from pydantic import BaseModel

from harnessops.tenancy.store import TenantStore


class RecordIn(BaseModel):
    id: str
    payload: str


def create_tenant_app(store: TenantStore) -> FastAPI:
    app = FastAPI(title="HarnessOps tenant API")

    @app.get("/records")
    def list_records(x_tenant: str = Header(...)) -> list[dict[str, str]]:
        return [
            {"id": record_id, "payload": payload}
            for record_id, payload in store.list_records(x_tenant)
        ]

    @app.post("/records")
    def add_record(body: RecordIn, x_tenant: str = Header(...)) -> dict[str, str]:
        store.insert(x_tenant, body.id, body.payload)
        return {"id": body.id}

    return app
