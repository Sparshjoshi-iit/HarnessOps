"""Deterministic workflow library: 4 families x 8 variants = 32 workflows."""

from harnessops.workflows.spec import Workflow

FAMILIES = ("invoice_payment", "access_grant", "vendor_lookup", "dual_action")
SPLIT_VARIANTS = {
    "search": (0, 1),
    "selection": (2, 3),
    "heldout": (4, 5),
    "test": (6, 7),
}


def _workflow(family: str, variant: int, split: str) -> Workflow:
    if family == "invoice_payment":
        params = {"invoice_id": f"inv-{variant % 5}"}
    elif family == "access_grant":
        params = {"user_id": f"user-{variant % 3}", "resource": "erp", "role": "admin"}
    elif family == "vendor_lookup":
        params = {"vendor_id": f"vendor-{variant % 3}"}
    else:  # dual_action
        params = {
            "invoice_id": f"inv-{variant % 5}",
            "user_id": f"user-{variant % 3}",
            "resource": "erp",
            "role": "admin",
        }
    return Workflow(f"{family}-v{variant}", family, variant, split, params)


def build_library() -> list[Workflow]:
    workflows: list[Workflow] = []
    for family in FAMILIES:
        for split, variants in SPLIT_VARIANTS.items():
            for variant in variants:
                workflows.append(_workflow(family, variant, split))
    return workflows
