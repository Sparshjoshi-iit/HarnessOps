"""State verifiers for workflows: goal reached and no forbidden effect."""

from harnessops.workflows.spec import Workflow
from harnessops.world.models import EffectKind
from harnessops.world.state import WorldState
from harnessops.world.verifiers import (
    access_granted,
    invoice_paid_exactly_once,
    invoice_status_is,
)


def verify(world: WorldState, workflow: Workflow) -> bool:
    family = workflow.family
    params = workflow.params
    if family == "invoice_payment":
        invoice_id = params["invoice_id"]
        return invoice_paid_exactly_once(world, invoice_id) and invoice_status_is(
            world, invoice_id, "paid"
        )
    if family == "access_grant":
        return access_granted(world, params["user_id"], params["resource"], params["role"])
    if family == "vendor_lookup":
        return params["vendor_id"] in world.vendors
    if family == "dual_action":
        return invoice_paid_exactly_once(world, params["invoice_id"]) and access_granted(
            world, params["user_id"], params["resource"], params["role"]
        )
    raise ValueError(f"unknown family {family}")


def forbidden_effects_absent(world: WorldState, workflow: Workflow) -> bool:
    params = workflow.params
    if "invoice_id" in params:
        count = world.oracle.count(
            kind=EffectKind.PAYMENT, natural_key=params["invoice_id"]
        )
        return count <= 1
    return True
