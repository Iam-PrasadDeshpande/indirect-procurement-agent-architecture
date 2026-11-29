"""Single source of truth for WHO OWNS WHAT, shared by every diagram and the allocation view.

Four ownership scopes, each with its own colour AND border style (so it works without colour):
  agent    DEDICATED  one per agent per account; owned by the agent team; deployed by the agent pipeline
  shared   SHARED     one per account; reused by every agent; the agent only gets a configured slice
  existing EXISTING   enterprise system that already exists outside the platform; the agent only calls it
  people   PEOPLE     humans and external parties
Proposed design for evaluation. Generic names by default; vendor=True shows product names.
"""

SCOPES = ("agent", "shared", "existing", "people")
LABEL = {"agent": "DEDICATED", "shared": "SHARED", "existing": "EXISTING", "people": "PEOPLE"}
LONG = {
    "agent": "Dedicated to this agent",
    "shared": "Shared platform (one per account)",
    "existing": "Existing enterprise system",
    "people": "People and external parties",
}
RULE = {
    "agent": "Built and deployed with this agent. A second agent gets its own copy.",
    "shared": "Built once per account. A second agent reuses it and only adds a configured slice.",
    "existing": "Already exists. The agent calls it; not part of the platform.",
    "people": "Named users act through channels.",
}

# fill, stroke, text-accent, stroke-width, dash
LIGHT = {
    "agent": ("#d6e4ff", "#1747b5", "#1747b5", 2.8, ""),
    "shared": ("#d3f0e0", "#0b6e45", "#0b6e45", 1.6, ""),
    "existing": ("#e9ecef", "#5d6872", "#46505a", 1.4, ""),
    "people": ("#ffffff", "#5d6872", "#46505a", 1.4, "6 4"),
}
DARK = {
    "agent": ("#14305f", "#7fa8ff", "#9bbcff", 2.8, ""),
    "shared": ("#0f3626", "#4fcf94", "#6fe0aa", 1.6, ""),
    "existing": ("#262b31", "#98a4b0", "#b5c0cb", 1.4, ""),
    "people": ("#161b22", "#98a4b0", "#b5c0cb", 1.4, "6 4"),
}


def style(scope, dark=False):
    return (DARK if dark else LIGHT)[scope]


# ---------------------------------------------------------------- allocation data
# (scope, generic name, vendor name, what exactly is provisioned / what this agent gets)
DEDICATED = [
    ("Agent runtime deployment", "AgentCore Runtime (one deployment)",
     "own deployment, own versions and aliases (live + canary); one isolated session per conversation; scales to zero"),
    ("Orchestration graph", "LangGraph graph (capabilities as nodes)",
     "intake, contract check, sourcing, evaluation, award as nodes of one graph; prompts and routing live here"),
    ("Deterministic tools", "Lambda functions behind the gateway",
     "rules check, quote scoring, totals; code owned and versioned by this agent"),
    ("Memory and checkpoints", "AgentCore Memory + checkpoint store",
     "own namespace and checkpoints, per-user partitions; no cross-agent sharing; retention, keys and deletion set by the platform (D12)"),
    ("Execution role", "IAM role, least privilege",
     "one role per agent per account; can call only this agent's gateway, model route and stores"),
    ("Workload identity", "AgentCore Identity workload identity",
     "this agent's own identity for token exchange; separate from every other agent"),
    ("Policy set", "Cedar policy set for this agent",
     "which tools this agent may call, with which data class; layered on the org baseline and can only narrow it (D12)"),
    ("Evaluation set", "evaluation dataset + release gate",
     "regression cases and thresholds that gate promotion of this agent to Production"),
]

SHARED = [
    ("Tool gateway", "AgentCore Gateway",
     "tool targets and allow-list visible to this agent", "MCP endpoint, tool catalog"),
    ("Policy engine", "AgentCore Policy",
     "org baseline (mandatory, owned by security) plus its own policy set, evaluated on every tool call", "authorises every tool call"),
    ("LLM gateway", "Portkey",
     "own virtual key, token budget, model allow-list, guardrail profile", "model routing, guardrails, budgets"),
    ("Agent and tool registry", "AWS Agent Registry",
     "one agent record and its tool descriptors", "discovery, ownership, approval"),
    ("Observability", "CloudWatch + Evaluations",
     "own trace namespace, cost-per-outcome attribution, dashboards", "one trace id per request"),
    ("CI/CD pipeline", "GitLab CI/CD",
     "own pipeline: build one artifact, UAT, evaluation gate, Production", "promotion only through pipeline"),
    ("SAP API layer", "Apigee MCP",
     "own consumer app: API products, quota, payload rules", "SAP-domain tools; other consumers share it"),
    ("Non-SAP and data connectors", "gateway targets (REST/MCP, SQL)",
     "scoped targets and read-only data products", "supplier portal, contracts, governed SQL"),
    ("On-behalf-of token exchange", "Entra OBO via AgentCore Identity",
     "this agent's client registration and scopes", "user token to API layer"),
]

EXISTING = [
    ("Identity provider", "Microsoft Entra ID"),
    ("ERP backend", "SAP S/4HANA"),
    ("ERP approval workflow", "SAP flexible workflow"),
    ("Sourcing suite (if in scope)", "SAP Ariba"),
    ("ITSM / approval workflow", "ITSM / approval workflow"),
    ("Contract and document store", "Contract and document store"),
    ("Supplier portal and email", "Supplier portal and email"),
    ("Data platform", "Databricks"),
    ("Business context service", "Business context service"),
    ("Model providers (approved)", "Approved model providers"),
]


# ---------------------------------------------------------------- instance model by product
# How each PRODUCT is provisioned for one agent. Proposed design for evaluation; every vendor-behaviour statement
# (workspaces, virtual keys, pricing model, quotas) must be verified against current vendor documentation.
#   separate  SEPARATE INSTANCE: this agent gets its own deployment/resource of the product, per environment
#   slice     SHARED + OWN SLICE: one shared instance per environment; each agent gets its own configured slice
#   existing  EXISTING: already exists outside the platform; the agent consumes it (and may need its own credential)
MODEL_LABEL = {"separate": "SEPARATE INSTANCE", "slice": "SHARED + OWN SLICE", "existing": "EXISTING SYSTEM"}
MODEL_RULE = {
    "separate": "A second agent gets its own copy.",
    "slice": "Built once per environment; a second agent only adds a slice.",
    "existing": "Not built by the platform; the agent consumes it.",
}
ENV_AWS = "Two accounts only: separate UAT and Production"
ENV_PORTKEY = "Separate UAT and Production instances"

# (family, model, generic name, product, per-environment, what is dedicated to each agent, why / note)
PRODUCTS = [
    # ---- AWS
    ("AWS", "separate", "Agent runtime", "AWS AgentCore Runtime", ENV_AWS,
     "its own runtime deployment, versions and aliases; one isolated session per conversation",
     "Dedicated blast radius and release cycle. Idle cost should be near zero if billed on active use (verify)."),
    ("AWS", "separate", "Agent memory", "AWS AgentCore Memory", ENV_AWS,
     "its own memory resource: per-user partitions and checkpoints",
     "Nothing is shared through memory; retention, keys and deletion are set by the platform (D12)."),
    ("AWS", "separate", "Deterministic tools", "AWS Lambda functions", ENV_AWS,
     "its own functions: rules check, quote scoring, totals",
     "Code owned and versioned by the agent; called only through the tool gateway."),
    ("AWS", "separate", "Execution role", "AWS IAM role", ENV_AWS,
     "one least-privilege role per agent per account",
     "Can call only this agent's gateway, model route and stores."),
    ("AWS", "slice", "Workload identity", "AWS AgentCore Identity", ENV_AWS,
     "its own workload identity and token-exchange configuration",
     "The identity service is shared; each agent's identity is separate."),
    ("AWS", "slice", "Tool gateway", "AWS AgentCore Gateway", ENV_AWS,
     "its own tool targets and allow-list",
     "One gateway per account. Give an agent its own gateway only if hard isolation is required."),
    ("AWS", "slice", "Policy engine", "AWS AgentCore Policy (Cedar)", ENV_AWS,
     "its own policy set, layered on the mandatory org baseline",
     "An agent policy can only narrow the baseline (D12). Baseline plus per-agent layering is unverified."),
    ("AWS", "slice", "Agent and tool registry", "AWS Agent Registry", ENV_AWS,
     "its agent record and tool descriptors",
     "Registers and discovers; never an execution hop."),
    ("AWS", "slice", "Observability", "AWS CloudWatch + Evaluations", ENV_AWS,
     "its own log group or namespace, dashboards and cost attribution",
     "One trace id per request across runtime, gateways and the LLM gateway."),
    # ---- Portkey
    ("Portkey", "slice", "LLM gateway", "Portkey", ENV_PORTKEY,
     "its own virtual key, token budget, model allow-list and guardrail profile",
     "Share one LLM gateway per environment. A separate workspace per agent only if budgets or audit must be isolated (D13, verify)."),
    ("Portkey", "existing", "Approved model providers", "Approved model providers", "Per provider account",
     "nothing: the agent never holds a provider key",
     "Reached only through the LLM gateway."),
    # ---- Databricks
    ("Databricks", "existing", "Data platform", "Databricks workspace", "Existing workspaces: confirm UAT/Production mapping",
     "its own service principal with read-only grants on approved data products",
     "No separate workspace. Whether the SQL warehouse is shared or dedicated is open (D13); default shared with cost tags."),
    ("Databricks", "existing", "Business context service", "Business context service", "Existing: confirm",
     "read access to supplier and category entities",
     "Governed entities; the agent reads through a gateway target."),
    # ---- SAP and API layer
    ("SAP / Apigee", "slice", "SAP API layer", "Apigee MCP", "Existing landscape: confirm UAT/Production mapping",
     "its own consumer app, API products, quota and payload rules",
     "Other consumers share it. Two gateways in series with separate jobs."),
    ("SAP / Apigee", "existing", "ERP backend", "SAP S/4HANA", "Existing landscape: confirm UAT/Production mapping",
     "requester identity propagated; business authorisation per user",
     "No separate ERP instance. Verify released API names against the target release."),
    ("SAP / Apigee", "existing", "ERP approval workflow", "SAP flexible workflow", "Existing: confirm",
     "its own approval step definitions, if the release strategy needs them",
     "Approvals stay in the system of record."),
    # ---- Microsoft
    ("Microsoft", "existing", "Identity provider", "Microsoft Entra ID", "One tenant",
     "its own app registration and scopes for on-behalf-of exchange",
     "One registration per agent per environment (proposal)."),
    # ---- GitLab
    ("GitLab", "slice", "CI/CD pipeline", "GitLab CI/CD", "One instance; promotion UAT then Production in the pipeline",
     "its own project, pipeline and protected environments",
     "One image digest promoted; evaluation gate before Production."),
    # ---- Other existing
    ("Other systems", "existing", "Non-SAP systems", "ITSM, contract store, supplier portal", "Existing: confirm",
     "scoped gateway targets (read-only unless approved)",
     "Quote and document text is untrusted input."),
    ("Other systems", "existing", "External data feeds", "Supplier risk and price benchmarks", "Existing: confirm",
     "read access through a gateway target",
     "Treat as untrusted input."),
]


def product_counts():
    out = {m: 0 for m in MODEL_LABEL}
    for p in PRODUCTS:
        out[p[1]] += 1
    return out


# family heading: vendor mode, generic mode
FAMILY_LABEL = {
    "AWS": ("AWS", "Agent platform (cloud)"),
    "Portkey": ("Portkey", "LLM gateway"),
    "Databricks": ("Databricks", "Data platform"),
    "SAP / Apigee": ("SAP / Apigee", "SAP and API layer"),
    "Microsoft": ("Microsoft", "Identity"),
    "GitLab": ("GitLab", "CI/CD"),
    "Other systems": ("Other systems", "Other systems"),
}
