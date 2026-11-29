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
