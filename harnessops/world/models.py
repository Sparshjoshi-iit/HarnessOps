"""Pydantic models for the mock enterprise world."""

from enum import StrEnum

from pydantic import BaseModel


class ProviderContract(StrEnum):
    """How an effectful tool protects against duplicate application."""

    KEY = "key"
    NATURAL_KEY = "natural_key"
    NONE = "none"


class Vendor(BaseModel):
    id: str
    name: str


class Invoice(BaseModel):
    id: str
    vendor_id: str
    amount_cents: int
    status: str = "open"


class Payment(BaseModel):
    id: str
    invoice_id: str
    amount_cents: int


class User(BaseModel):
    id: str
    name: str


class AccessGrant(BaseModel):
    id: str
    user_id: str
    resource: str
    role: str


class EffectKind(StrEnum):
    PAYMENT = "payment"
    ACCESS_GRANT = "access_grant"


class EffectRecord(BaseModel):
    seq: int
    kind: EffectKind
    natural_key: str
    idempotency_key: str | None = None
    detail: str = ""
