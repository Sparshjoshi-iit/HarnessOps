# ADR-006: Model access, caching and spend caps

- Status: Accepted (2026-12-09).
- Context: O7 needs an OpenAI-compatible model gateway; calls must default to cheap/cached and never spend money without approval.
- Options: (a) direct provider SDK calls from agents; (b) a gateway that owns routing, cache, budgets, rate limits and circuit breaking.
- Decision: (b) an OpenAI-compatible gateway with a content-addressed cache, per-tenant dollar and token budgets raising a typed `BudgetExceeded` that ends the run cleanly, token-bucket rate limits, circuit breakers, and a dated price table so cached traces can be re-priced.
- Default model: a cached or fake model for all development and CI; real provider calls only after explicit approval. No paid API calls or cloud resources without asking.
- Consequences: every cost is attributable and reproducible; the price table drifts, so re-pricing cached traces is a first-class operation (E5 sensitivity).
