"""FastAPI mock IAM service. Reads/writes WorldState; never exposes the oracle."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from harnessops.world.models import ProviderContract
from harnessops.world.state import WorldState, apply_grant


class GrantRequest(BaseModel):
    user_id: str
    resource: str
    role: str
    idempotency_key: str | None = None


def create_iam_app(world: WorldState, contract: ProviderContract) -> FastAPI:
    """Build the IAM app around a shared world and one provider contract."""
    app = FastAPI(title="HarnessOps IAM")

    @app.get("/users")
    def list_users() -> list[dict[str, object]]:
        return [u.model_dump() for u in world.users.values()]

    @app.get("/users/{user_id}")
    def get_user(user_id: str) -> dict[str, object]:
        user = world.users.get(user_id)
        if user is None:
            raise HTTPException(status_code=404, detail="user not found")
        return user.model_dump()

    @app.post("/access")
    def grant_access(body: GrantRequest) -> dict[str, object]:
        if body.user_id not in world.users:
            raise HTTPException(status_code=404, detail="user not found")
        try:
            grant = apply_grant(
                world,
                body.user_id,
                body.resource,
                body.role,
                body.idempotency_key,
                contract,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return grant.model_dump()

    return app
