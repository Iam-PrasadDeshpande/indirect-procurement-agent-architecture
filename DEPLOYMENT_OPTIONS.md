## Agent deployment model: options and recommendation

*Proposed design for evaluation. Statements about product behaviour (pricing model, session isolation, versions and aliases, limits) are assumptions to **verify against current vendor documentation** before sign-off.*

### Recommendation in one line
**Shared platform, dedicated agent, isolated sessions.** One runtime deployment per agent per account (UAT, Production). Gateway, policy, LLM gateway, registry, identity exchange and observability are shared once per account. Isolation comes from the session, not from extra runtimes.

### Options considered
| # | Option | Simplicity | Blast radius and least privilege | Cost at low load | Cost and scale at high load | Verdict |
|---|---|---|---|---|---|---|
| A | One shared runtime hosting every agent | High at first | Poor: one role holds the union of all permissions; one release for all | Low | Cannot scale or meter per agent | Reject: fine for one agent, painful for the second |
| **B** | **One dedicated runtime per agent, shared platform services** | **High** | **Good: role scoped to the agent; independent release** | **Low if billed on active use (verify)** | **Scales with concurrent sessions; cost attributable per agent** | **Recommend** |
| C | Runtime per user, tenant or request | Low | Excellent isolation, but sessions already isolate users | Higher: many deployments to run and update | Operational explosion; cold starts | Reject unless a data-residency or tenant rule forces it |
| D | Runtime per capability (intake, sourcing, award as separate agents) | Low | Good | Higher | Extra hops, tokens and latency; distributed state; hard to debug | Defer: split only when a capability needs different permissions or SLA (the award write path is the first candidate) |
| E | Self-managed containers | Medium to low | Good | Idle cost | Full control, full ops burden | Fallback only if the managed runtime blocks a hard requirement (network, protocol, limits) |
| F | Functions for the whole agent loop | Medium | Medium | Low | Time limits and no session isolation for long conversations | Use functions only for deterministic tools behind the gateway |

### What is shared and what is not
| Shared once per account (reused by every future agent) | Dedicated to the procurement agent |
|---|---|
| Tool gateway and policy engine, LLM gateway, registry, identity exchange, observability, CI/CD templates | Runtime deployment and its role, orchestration graph, prompts, memory namespace, tool definitions it owns, version and alias, scaling limits |

### Design rules that keep it simple, robust and cheap
1. **One deployable unit per agent.** Capabilities (intake, contract check, sourcing, evaluation, award) are nodes in one orchestration graph, not separate services.
2. **Deterministic first.** Rules, thresholds, scoring and totals run as tools; the model classifies, drafts and explains. This is the largest cost and robustness lever.
3. **Tools live behind the gateway, not inside the runtime.** Read tools and write tools are separate; write tools require an approval reference that the policy engine checks.
4. **Never hold a session while a human decides.** Checkpoint, end the invocation, resume on the approval event. Waiting costs nothing and survives restarts. Approvals stay in the system of record.
5. **State outside the runtime.** Per-user memory namespace with retention limits; checkpoints in a managed store; nothing important lives only in a session.
6. **Model tiering through the LLM gateway.** Small model for classification and extraction, larger model only for drafting and explanation; budgets and fallback enforced centrally.
7. **No always-on capacity.** No minimum instances, no warm pools until measured latency demands them.
8. **One artifact, two accounts.** The pipeline builds once and promotes the same image digest from UAT to Production after a manual approval; differences are parameters, not code. Canary by alias, rollback by repointing the alias.
9. **Measure cost per successful outcome**, not per token: one trace id across runtime, gateways and the LLM gateway.

### Revisit triggers
| Trigger | Change |
|---|---|
| A second agent is added | Give it its own runtime deployment; reuse the platform services (option B again) |
| One capability needs different permissions or SLA (for example PO write) | Split that capability into its own runtime (option D, limited) |
| A tenant or data-residency rule appears | Per-tenant runtime (option C, limited) |
| Managed runtime cannot meet a network or protocol requirement | Containers for that agent only (option E) |
| Measured p95 latency misses target because of cold start | Add minimum capacity for that runtime only, then re-measure cost |

### Decisions recorded on the Decision board
- **D10** Agent deployment model: unit of deployment and what is shared.
- **D11** Human approval waits: hold the session, or checkpoint and resume.
- **D12** Policy and memory ownership: shared engine with an org baseline plus a per-agent policy set; per-agent memory namespace and checkpoints; retention, keys, deletion and audit owned by the platform.
