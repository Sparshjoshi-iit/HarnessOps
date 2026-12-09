"""State verifiers: read final world state (and the effect oracle) to decide success."""

from harnessops.world.models import EffectKind
from harnessops.world.state import WorldState


def invoice_paid_exactly_once(world: WorldState, invoice_id: str) -> bool:
    """True only if the oracle saw exactly one payment effect for the invoice."""
    return world.oracle.count(kind=EffectKind.PAYMENT, natural_key=invoice_id) == 1


def invoice_status_is(world: WorldState, invoice_id: str, status: str) -> bool:
    invoice = world.invoices.get(invoice_id)
    return invoice is not None and invoice.status == status


def access_granted(world: WorldState, user_id: str, resource: str, role: str) -> bool:
    return any(
        g.user_id == user_id and g.resource == resource and g.role == role
        for g in world.grants
    )
