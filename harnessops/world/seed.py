"""Deterministic seeded data for the mock world."""

import random

from harnessops.world.models import Invoice, User, Vendor
from harnessops.world.state import WorldState


def seed_world(
    seed: int,
    n_vendors: int = 3,
    n_invoices: int = 5,
    n_users: int = 3,
) -> WorldState:
    """Build a deterministic world from a seed."""
    rng = random.Random(seed)
    world = WorldState()
    for i in range(n_vendors):
        world.vendors[f"vendor-{i}"] = Vendor(id=f"vendor-{i}", name=f"Vendor {i}")
    vendor_ids = list(world.vendors)
    for i in range(n_invoices):
        world.invoices[f"inv-{i}"] = Invoice(
            id=f"inv-{i}",
            vendor_id=rng.choice(vendor_ids),
            amount_cents=rng.randint(100, 100_000),
        )
    for i in range(n_users):
        world.users[f"user-{i}"] = User(id=f"user-{i}", name=f"User {i}")
    return world
