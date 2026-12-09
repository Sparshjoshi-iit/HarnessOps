"""Mutable world state shared by the mock services and verifiers."""

from dataclasses import dataclass, field

from harnessops.world.models import (
    AccessGrant,
    EffectKind,
    Invoice,
    Payment,
    ProviderContract,
    User,
    Vendor,
)
from harnessops.world.oracle import EffectOracle


@dataclass
class WorldState:
    vendors: dict[str, Vendor] = field(default_factory=dict)
    invoices: dict[str, Invoice] = field(default_factory=dict)
    payments: list[Payment] = field(default_factory=list)
    users: dict[str, User] = field(default_factory=dict)
    grants: list[AccessGrant] = field(default_factory=list)
    oracle: EffectOracle = field(default_factory=EffectOracle)
    seen_payment_keys: dict[str, Payment] = field(default_factory=dict)
    seen_grant_keys: dict[str, AccessGrant] = field(default_factory=dict)


def apply_payment(
    world: WorldState,
    invoice_id: str,
    amount_cents: int,
    idempotency_key: str | None,
    contract: ProviderContract,
) -> Payment:
    """Apply a payment honouring the tool's provider contract."""
    invoice = world.invoices[invoice_id]
    if contract is ProviderContract.KEY:
        if not idempotency_key:
            raise ValueError("idempotency_key required for key contract")
        if idempotency_key in world.seen_payment_keys:
            return world.seen_payment_keys[idempotency_key]
    elif contract is ProviderContract.NATURAL_KEY:
        existing = next((p for p in world.payments if p.invoice_id == invoice_id), None)
        if existing is not None:
            return existing
    payment = Payment(
        id=f"pay-{invoice_id}-{len(world.payments)}",
        invoice_id=invoice_id,
        amount_cents=amount_cents,
    )
    world.payments.append(payment)
    invoice.status = "paid"
    if idempotency_key:
        world.seen_payment_keys[idempotency_key] = payment
    world.oracle.record(
        EffectKind.PAYMENT,
        natural_key=invoice_id,
        idempotency_key=idempotency_key,
        detail=payment.id,
    )
    return payment


def apply_grant(
    world: WorldState,
    user_id: str,
    resource: str,
    role: str,
    idempotency_key: str | None,
    contract: ProviderContract,
) -> AccessGrant:
    """Apply an access grant honouring the tool's provider contract."""
    natural_key = f"{user_id}|{resource}|{role}"
    if contract is ProviderContract.KEY:
        if not idempotency_key:
            raise ValueError("idempotency_key required for key contract")
        if idempotency_key in world.seen_grant_keys:
            return world.seen_grant_keys[idempotency_key]
    elif contract is ProviderContract.NATURAL_KEY:
        existing = next(
            (
                g
                for g in world.grants
                if g.user_id == user_id and g.resource == resource and g.role == role
            ),
            None,
        )
        if existing is not None:
            return existing
    grant = AccessGrant(
        id=f"grant-{natural_key}-{len(world.grants)}",
        user_id=user_id,
        resource=resource,
        role=role,
    )
    world.grants.append(grant)
    if idempotency_key:
        world.seen_grant_keys[idempotency_key] = grant
    world.oracle.record(
        EffectKind.ACCESS_GRANT,
        natural_key=natural_key,
        idempotency_key=idempotency_key,
        detail=grant.id,
    )
    return grant
