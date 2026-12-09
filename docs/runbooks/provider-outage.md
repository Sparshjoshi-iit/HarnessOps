# Runbook: provider outage

1. The model gateway opens a circuit breaker after repeated provider failures and falls back to the
   next healthy provider.
2. If every provider is failing, the gateway raises `CircuitOpen`; the run ends cleanly (typed error),
   it does not hang.
3. Cached responses keep serving; cache hits are reported separately so costs are not double-counted.
4. If a run cannot proceed, mark it terminal with an explicit reason code.
5. Do not retry non-idempotent side effects without reconciliation.
