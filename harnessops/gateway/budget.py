"""Per-tenant dollar and token budgets with a typed BudgetExceeded."""

from dataclasses import dataclass


class BudgetExceeded(Exception):
    """Raised when a tenant's budget is exhausted; ends the run cleanly."""


@dataclass(frozen=True)
class Budget:
    max_usd: float | None = None
    max_tokens: int | None = None


class BudgetTracker:
    def __init__(self, budget: Budget) -> None:
        self.budget = budget
        self.spent_usd = 0.0
        self.tokens = 0

    def check(self) -> None:
        if self.budget.max_usd is not None and self.spent_usd >= self.budget.max_usd:
            raise BudgetExceeded(f"dollar budget exhausted ({self.spent_usd:.6f} USD)")
        if self.budget.max_tokens is not None and self.tokens >= self.budget.max_tokens:
            raise BudgetExceeded(f"token budget exhausted ({self.tokens} tokens)")

    def record(self, cost_usd: float, tokens: int) -> None:
        self.spent_usd += cost_usd
        self.tokens += tokens
