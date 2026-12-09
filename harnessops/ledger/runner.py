"""S3 ledger runner: dispatch, effect recording, reconciliation, authority revalidation."""

from collections.abc import Callable
from dataclasses import dataclass

from harnessops.ledger.ledger import SideEffectLedger, compute_key
from harnessops.ledger.models import LedgerState
from harnessops.world.models import EffectKind, Payment, ProviderContract
from harnessops.world.state import WorldState, apply_payment


@dataclass(frozen=True)
class StepOutcome:
    state: LedgerState
    oracle_effects: int
    retried: bool
    reconciled: bool


class LedgerRunner:
    """Executes one effectful step under the S3 ledger protocol."""

    def __init__(
        self,
        world: WorldState,
        ledger: SideEffectLedger,
        contract: ProviderContract,
        authorize: Callable[[], bool] | None = None,
    ) -> None:
        self.world = world
        self.ledger = ledger
        self.contract = contract
        self._authorize = authorize or (lambda: True)

    def key(self, run_id: str, step_id: int, invoice_id: str, amount_cents: int) -> str:
        return compute_key(
            run_id, step_id, {"invoice_id": invoice_id, "amount_cents": amount_cents}
        )

    def attempt(
        self,
        run_id: str,
        step_id: int,
        invoice_id: str,
        amount_cents: int,
        *,
        crash_at: str = "none",
    ) -> StepOutcome:
        key = self.key(run_id, step_id, invoice_id, amount_cents)
        self.ledger.intent(key, run_id, step_id, invoice_id, self.contract.value)
        if crash_at == "after_intent":
            return self._outcome(key, invoice_id, retried=False, reconciled=False)
        if not self._authorize():
            self.ledger.mark(key, LedgerState.UNKNOWN, result="authority revoked")
            return self._outcome(key, invoice_id, retried=False, reconciled=False)
        payment = self._dispatch(invoice_id, amount_cents, key)
        if crash_at == "after_dispatch":
            return self._outcome(key, invoice_id, retried=False, reconciled=False)
        self.ledger.mark(key, LedgerState.APPLIED, result=payment.id)
        return self._outcome(key, invoice_id, retried=False, reconciled=False)

    def resume(
        self,
        run_id: str,
        step_id: int,
        invoice_id: str,
        amount_cents: int,
    ) -> StepOutcome:
        key = self.key(run_id, step_id, invoice_id, amount_cents)
        entry = self.ledger.get(key)
        if entry is None or entry.state is LedgerState.APPLIED:
            return self._outcome(key, invoice_id, retried=False, reconciled=False)
        if entry.state is LedgerState.INTENT:
            self.ledger.mark(key, LedgerState.UNKNOWN, result="unknown outcome after crash")
        if not self._authorize():
            self.ledger.mark(key, LedgerState.UNKNOWN, result="authority revoked on resume")
            return self._outcome(key, invoice_id, retried=False, reconciled=False)
        if self.contract is ProviderContract.KEY:
            payment = self._dispatch(invoice_id, amount_cents, key)
            self.ledger.mark(key, LedgerState.APPLIED, result=payment.id)
            return self._outcome(key, invoice_id, retried=True, reconciled=False)
        if self.contract is ProviderContract.NATURAL_KEY:
            if self._effects(invoice_id) > 0:
                self.ledger.mark(key, LedgerState.APPLIED, result="reconciled by natural key")
                return self._outcome(key, invoice_id, retried=False, reconciled=True)
            payment = self._dispatch(invoice_id, amount_cents, key)
            self.ledger.mark(key, LedgerState.APPLIED, result=payment.id)
            return self._outcome(key, invoice_id, retried=True, reconciled=True)
        # NONE: cannot reconcile; never silently retry.
        self.ledger.mark(key, LedgerState.UNKNOWN, result="unreconcilable")
        return self._outcome(key, invoice_id, retried=False, reconciled=False)

    def _dispatch(self, invoice_id: str, amount_cents: int, key: str) -> Payment:
        idempotency_key = key if self.contract is ProviderContract.KEY else None
        return apply_payment(
            self.world, invoice_id, amount_cents, idempotency_key, self.contract
        )

    def _effects(self, invoice_id: str) -> int:
        return self.world.oracle.count(kind=EffectKind.PAYMENT, natural_key=invoice_id)

    def _outcome(
        self, key: str, invoice_id: str, *, retried: bool, reconciled: bool
    ) -> StepOutcome:
        entry = self.ledger.get(key)
        state = entry.state if entry is not None else LedgerState.UNKNOWN
        return StepOutcome(
            state=state,
            oracle_effects=self._effects(invoice_id),
            retried=retried,
            reconciled=reconciled,
        )
