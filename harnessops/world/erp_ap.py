"""FastAPI mock ERP/AP service. Reads/writes WorldState; never exposes the oracle."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from harnessops.world.models import ProviderContract
from harnessops.world.state import WorldState, apply_payment


class PayRequest(BaseModel):
    amount_cents: int
    idempotency_key: str | None = None


def create_erp_app(world: WorldState, contract: ProviderContract) -> FastAPI:
    """Build the ERP/AP app around a shared world and one provider contract."""
    app = FastAPI(title="HarnessOps ERP/AP")

    @app.get("/vendors")
    def list_vendors() -> list[dict[str, object]]:
        return [v.model_dump() for v in world.vendors.values()]

    @app.get("/invoices")
    def list_invoices() -> list[dict[str, object]]:
        return [i.model_dump() for i in world.invoices.values()]

    @app.get("/invoices/{invoice_id}")
    def get_invoice(invoice_id: str) -> dict[str, object]:
        invoice = world.invoices.get(invoice_id)
        if invoice is None:
            raise HTTPException(status_code=404, detail="invoice not found")
        return invoice.model_dump()

    @app.post("/invoices/{invoice_id}/pay")
    def pay(invoice_id: str, body: PayRequest) -> dict[str, object]:
        if invoice_id not in world.invoices:
            raise HTTPException(status_code=404, detail="invoice not found")
        try:
            payment = apply_payment(
                world, invoice_id, body.amount_cents, body.idempotency_key, contract
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return payment.model_dump()

    return app
