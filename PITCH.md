# Subnet Contract Check · Checkpoint 2

**Problem.** A model ID can still be present while its advertised context, schema features, or per-token price no longer fit an application. Sending another generation to find out costs time and may cost money.

**Product.** Read the live Chutes SN64 catalog without a key, validate its shape, filter by a developer-owned policy, estimate per-request cost, and show changes versus the last known capture. The CLI writes machine-readable JSON and a standalone HTML report, and exits nonzero when no route meets the policy.

**Evidence.** A real 15 December 2026 HTTP 200 capture returned 24 model entries; 12 matched the example policy. An explicitly simulated regression loses all qualifying routes and exits 1. This is catalog evidence, not inference uptime.

**Audience and adoption.** Teams integrating Chutes into scripts, API backends and agent pipelines. Begin with a no-dependencies preflight in CI, then add multi-provider adapters and opt-in inference checks with hard spend controls after validating the need with real users.

**AI disclosure.** OpenAI ChatGPT helped write and test the prototype, documentation and demo. Live observations and simulated scenarios are identified separately.
