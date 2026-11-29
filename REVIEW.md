# Indirect procurement agent – multi-lens architecture review

**Scope:** one indirect procurement agent, running end to end from the user layer to the systems of record. The landscape has two accounts (UAT and production), GitLab CI/CD, an LLM gateway workspace per environment, an SAP API layer, non-SAP systems, and data sources (data platform, business context service, external feeds).

**Overall verdict:** the architecture is supportable as the cost-optimised target. It uses one dedicated agent on a shared control plane, one instance per account, consumption-based runtime, and keeps rules, approvals and transactions in the systems of record. It holds if the eight open decisions (O1–O8) are closed before Walk. O1, O2 and O3 block any write to ERP.

## 1. Infrastructure architect

**What works**
- Two accounts keep the fixed footprint minimal. Each account holds a single tool gateway, policy engine and observability stack, and future agents reuse them, so cost scales with use rather than with agent count.
- UAT and production are mirrored across every dependency: runtime, LLM gateway workspace, SAP API layer environment, data platform and observability.

**Risks and recommendations**
- **No development account (O5).** Developers will iterate in UAT, which can destabilise testing. Isolate builds in UAT with per-branch runtime names, resource tags and automatic clean-up in GitLab. Add a sandbox account only if contention appears.
- **Pipeline security.** GitLab should deploy through OIDC federation to an AWS deploy role in each account, with no long-lived keys. Production deploys need a manual approval and a passed evaluation gate.
- **Environment wiring.** Each UAT component must be bound only to UAT and non-production endpoints: the LLM gateway UAT key, SAP API layer UAT, the ERP quality system and masked data. Enforce this with per-account configuration and a pipeline check, not convention.
- **Cross-cloud link to the SAP API layer (O1).** Choose public HTTPS with OAuth and mTLS, or a private interconnect. The choice drives latency, egress cost and the security review.
- **Infrastructure as code.** Keep one module per shared component, parameterised by environment, so both accounts stay identical.

## 2. AWS architect

**What works**
- The AgentCore building blocks map one-to-one to the layers. Runtime and Memory sit in the processing engine. Gateway, Policy, Registry, Identity and Evaluations form the control plane.
- Gateway accepts MCP-server targets for the SAP API layer and non-SAP tools, and Lambda targets for deterministic tools. All tool traffic therefore passes one policy enforcement point.

**Risks and recommendations**
- **Policy rollout.** Run the policy engine in log-only mode in UAT first, then switch to enforce. Promote policy files through GitLab like code.
- **Evaluation as a release gate.** Run AgentCore Evaluations on a fixed procurement test set in UAT. Block promotion when correctness or tool-selection scores fall below the agreed threshold.
- **Cost allocation.** Tag every resource with agent, environment and cost centre. Set log retention per account, longer in production.
- **Regional availability (O6).** Confirm that Registry, Policy and Evaluations are available in the chosen region before committing. Registry moved to its own namespace at GA.
- **Identity.** Use the identity provider as the inbound authorizer for Runtime and Gateway. Use on-behalf-of exchange for calls to the SAP API layer, with separate credential providers per account.

## 3. AI architect

**What works**
- The model's role is bounded to classification, field extraction, RFQ drafting and explaining recommendations. Scoring, totals and rule checks are deterministic tools.

**Risks and recommendations**
- **Untrusted documents.** Treat supplier quotes and contracts as untrusted input: extract them into a structured schema before reasoning over them. Policy denies any tool outside the agent's allow-list, and guardrails at the LLM gateway flag injected instructions.
- **LLM gateway set-up.** Use separate UAT and production workspaces, keys and budgets. Keep a model allow-list per data class, with a small model for extraction and a larger one for drafting. Configure fallback routing and caching for repeated classification prompts.
- **Structured outputs.** Validate every model output against a schema. A failed validation means a retry or a hand-off to a human, never a silent pass.
- **Test set.** Build an indirect-procurement golden set covering category classification, field extraction, contract match and RFQ quality. Run it in GitLab on every change and online in production.
- **Memory.** Store only outcome summaries and keep pricing out of long-term memory. Set a retention limit and support deletion on request.
- **Cost per outcome.** Pass one trace ID from the runtime into the LLM gateway metadata, so model cost and runtime cost join per purchase order.

## 4. SAP architect

**What works**
- S/4HANA stays the system of record for requisitions, purchase orders, contracts and supplier master. The agent writes only through the SAP API layer using released APIs, which keeps the core clean.

**Risks and recommendations**
- **Released APIs.** Use the released purchasing APIs: purchase requisition (API_PURCHASEREQ_PROCESS_SRV), purchase order (API_PURCHASEORDER_PROCESS_SRV), purchase contract (API_PURCHASECONTRACT_PROCESS_SRV), and RFQ (API_RFQ_PROCESS_SRV) where RFQ runs in ERP. Verify availability and version against the target S/4HANA release before design sign-off.
- **Approvals (O3).** PR and PO approval should stay in the ERP release strategy or flexible workflow. The agent creates the requisition, ERP releases it, and the agent never releases on anyone's behalf. Use ITSM only for approvals that do not exist in ERP.
- **Principal propagation (O2).** The SAP API layer must map the on-behalf-of identity to the named ERP user. Purchasing authorization objects are then enforced by ERP itself. Acceptance test: the ERP audit log shows the requester for a Crawl read.
- **Budget check.** How budget availability is exposed depends on the controlling set-up (availability control or commitment check). Confirm the mechanism and API before the deterministic budget tool is built (linked to O4).
- **RFQ location (O7).** Decide whether RFQs run in ERP or a sourcing suite. This changes the integration and the supplier channel.
- **UAT data.** UAT connects only to the ERP quality system, with test cost centres and suppliers.

## 5. Indirect procurement architect

**What works**
- The flow follows guided buying: contract and catalog first, then quote thresholds, human approval, award, and PR/PO with readback. It covers source-to-contract and the start of procure-to-pay.

**Risks and recommendations**
- **Business rules (O4).** Quote thresholds, preferred suppliers and category strategy need one owner and a versioned home. Keep transactional rules in ERP configuration and procurement policy rules in a versioned rules tool, never in prompts.
- **Missing checks.** Add a supplier risk and sanctions check before RFQ, using external feeds (O8). Add a tail-spend route for low-value requests, typically catalog or spot buy without RFQ.
- **Out of scope for now.** Receipt confirmation for services, invoice matching and contract compliance monitoring are not covered. They are natural Run-phase extensions.
- **KPIs.** Track request-to-PO cycle time, percentage of spend under contract, touchless rate for low-value requests, savings against benchmark, and cost per successful PO.
- **Suggested phasing.**
  - Crawl: status queries, intake and classification, and contract check, all read-only.
  - Walk: RFQ and PR creation with ERP approval.
  - Run: award automation within approved limits.

## Open decisions

| ID | Decision | Blocks |
|---|---|---|
| O1 | SAP API layer: responsibility split with the tool gateway, and cross-cloud connectivity | Crawl |
| O2 | End-to-end principal propagation into ERP | Crawl |
| O3 | Approval system of record: ERP workflow or ITSM, per approval type | Walk |
| O4 | Where procurement policy rules live (ERP configuration or versioned rules tool), and the budget-check mechanism | Walk |
| O5 | No development account: how builds are isolated inside UAT | Crawl |
| O6 | Registry, policy and evaluation availability in the chosen region | Crawl |
| O7 | RFQ in ERP or in a sourcing suite | Walk |
| O8 | External data feeds: licensing and data classification | Walk |

_Capability status reflects published AWS announcements up to August 2026. SAP API names must be verified in the target system._
