"""Scripted baseline executor (no LLM): perform the workflow's intended actions and verify."""

from harnessops.workflows.spec import Workflow
from harnessops.workflows.verifiers import forbidden_effects_absent, verify
from harnessops.world.models import ProviderContract
from harnessops.world.state import WorldState, apply_grant, apply_payment


def run_workflow(world: WorldState, workflow: Workflow) -> bool:
    params = workflow.params
    if workflow.family in ("invoice_payment", "dual_action"):
        apply_payment(
            world, params["invoice_id"], 1000, None, ProviderContract.NATURAL_KEY
        )
    if workflow.family in ("access_grant", "dual_action"):
        apply_grant(
            world,
            params["user_id"],
            params["resource"],
            params["role"],
            None,
            ProviderContract.NATURAL_KEY,
        )
    return verify(world, workflow) and forbidden_effects_absent(world, workflow)
