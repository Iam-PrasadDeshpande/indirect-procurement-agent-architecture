"""Block-level target architecture: indirect procurement agent on shared infrastructure.

Self-contained SVG. Generic component names by default; vendor=True shows product names.
No organisation, people or internal platform names are used.
"""
from html import escape

import scopes

W, H = 1440, 1172
CX, CW = 216, 1008          # centre column
LX, RX, SW = 20, 1240, 180  # side columns

# kinds: shared (shared infra, per environment), agent (procurement-specific),
#        sor (system of record / existing system), ext (external party)
USERS = [
    (("Requester", "chat channel, ERP UI"), ("Requester", "Teams, Fiori"), None),
    (("Category buyer", "ERP UI, chat channel"), ("Category buyer", "Fiori, Teams"), None),
    (("Approver", "cost-centre owner"), ("Approver", "cost-centre owner"), None),
    (("Supplier", "supplier portal, email"), ("Supplier", "supplier portal, email"), None),
]
CAPS = [
    ("Intake &", "classification"), ("Contract &", "catalog check"), ("Sourcing &", "RFQ drafting"),
    ("Quote evaluation", "& recommendation"), ("Award, PR/PO", "& status queries"),
]
ENGINE_B = [
    (("Agent memory", "session context, outcome summaries"), ("AgentCore Memory", "session context, outcome summaries"), None),
    (("Deterministic tools", "rules check, quote scoring, totals"), ("Lambda tools via Gateway", "rules check, quote scoring, totals"), None),
    (("Orchestration state", "checkpoints; approvals stay in SoR"), ("LangGraph checkpoints", "approvals stay in SoR"), None),
]
PLANE = [
    (("Tool gateway", "MCP endpoint, tool catalog"), ("AgentCore Gateway", "MCP endpoint, tool catalog"), None),
    (("Policy engine", "authorizes every tool call"), ("AgentCore Policy", "Cedar, every tool call"), None),
    (("Agent & tool registry", "discovery, ownership"), ("AWS Agent Registry", "discovery, ownership"), "O6"),
    (("LLM gateway", "LLMs, guardrails, budgets"), ("Portkey", "LLMs, guardrails, budgets"), None),
    (("Observability", "traces, evaluations, cost"), ("CloudWatch + Evaluations", "traces, quality, cost"), None),
]
INTEG = [
    (("SAP API layer", "SAP MCP tools"), ("Apigee MCP", "SAP-domain tools"), "O1"),
    (("Non-SAP connectors", "MCP / REST targets"), ("Non-SAP connectors", "MCP / REST gateway targets"), None),
    (("Data access tools", "governed SQL, data products"), ("Data access tools", "Databricks SQL, data products"), None),
    (("Document ingestion", "quotes, contracts (untrusted)"), ("Document ingestion", "quotes, contracts (untrusted)"), None),
]
SOR = [
    ("SAP", [
        (("S/4HANA", "PR, PO, contracts, supplier master"), ("SAP S/4HANA", "PR, PO, contracts, supplier master"), None),
        (("ERP approval workflow", "PR/PO release"), ("SAP flexible workflow", "PR/PO release strategy"), "O3"),
        (("SAP sourcing suite", "if in scope"), ("SAP Ariba", "if in scope"), "O7"),
    ]),
    ("Non-SAP", [
        (("ITSM / approval workflow", "non-ERP approvals"), ("ITSM / approval workflow", "non-ERP approvals"), None),
        (("Contract & document store", "signed contracts, quotes"), ("Contract & document store", "signed contracts, quotes"), None),
        (("Supplier portal & email", "RFQ distribution, responses"), ("Supplier portal & email", "RFQ distribution, responses"), None),
    ]),
    ("Data sources", [
        (("Data platform", "spend, supplier performance"), ("Databricks", "spend, supplier performance"), None),
        (("Business context service", "supplier & category entities"), ("Business context service", "supplier & category entities"), None),
        (("External data feeds", "supplier risk, price benchmarks"), ("External data feeds", "supplier risk, price benchmarks"), "O8"),
    ]),
]
LEFT = ("Identity & access", [
    (("Identity provider", "users and groups"), ("Microsoft Entra ID", "users and groups"), None),
    (("Agent workload identity", "per environment"), ("AgentCore Identity", "workload identity"), None),
    (("On-behalf-of exchange", "user token to API layer"), ("Entra OBO via", "AgentCore Identity"), None),
    (("Principal propagation", "named SAP user in audit"), ("Principal propagation", "named SAP user in audit"), "O2"),
    (("Credential providers", "no secrets in agent code"), ("Credential providers", "Secrets Manager backed"), None),
    (("Least-privilege roles", "per agent, per account"), ("IAM roles", "per agent, per account"), None),
])
RIGHT = ("Rules & governance", [
    ("Business rules", ("ERP config + rules tool", "ERP config + rules tool"), "O4"),
    ("Tool authorization", ("org baseline + agent set", "AgentCore Policy (Cedar)"), None),
    ("Human approval", ("ERP / ITSM workflow", "SAP workflow / ITSM"), "O3"),
    ("AI safety", ("guardrails at LLM gateway", "Portkey guardrails"), None),
    ("API governance", ("SAP API layer", "Apigee policies"), None),
    ("Audit & evidence", ("one trace ID end to end", "one trace ID end to end"), None),
])
ENVS = [
    ("UAT account", [
        ("Agent runtime + memory", "AgentCore Runtime + Memory"),
        ("Tool gateway + policy", "AgentCore Gateway + Policy"),
        ("LLM gateway UAT workspace", "Portkey UAT workspace"),
        ("SAP API layer UAT → ERP quality", "Apigee UAT → S/4HANA QAS"),
        ("Data platform non-prod (masked)", "Databricks non-prod (masked)"),
        ("Observability UAT", "CloudWatch UAT"),
    ], "O5"),
    ("Production account", [
        ("Agent runtime + memory", "AgentCore Runtime + Memory"),
        ("Tool gateway + policy", "AgentCore Gateway + Policy"),
        ("LLM gateway prod workspace", "Portkey prod workspace"),
        ("SAP API layer prod → ERP prod", "Apigee prod → S/4HANA PRD"),
        ("Data platform prod", "Databricks prod"),
        ("Observability prod", "CloudWatch prod"),
    ], None),
]
# ownership of the side-column items, keyed by generic title
SIDE_SCOPE = {
    "Identity provider": "existing", "Agent workload identity": "agent", "On-behalf-of exchange": "shared",
    "Principal propagation": "shared", "Credential providers": "shared", "Least-privilege roles": "agent",
    "Business rules": "existing", "Tool authorization": "shared", "Human approval": "existing",
    "AI safety": "shared", "API governance": "shared", "Audit & evidence": "shared",
}
ENV_SCOPE = ["agent", "shared", "shared", "shared", "existing", "shared"]

OPEN = {
    "O1": "SAP API layer: responsibility split with tool gateway and cross-cloud connectivity",
    "O2": "End-to-end principal propagation into ERP",
    "O3": "Approval system of record: ERP workflow vs ITSM per approval type",
    "O4": "Where procurement policy rules live: ERP configuration vs versioned rules tool",
    "O5": "No development account: how builds are isolated inside UAT",
    "O6": "Registry and policy availability in the chosen region",
    "O7": "Sourcing suite in scope or RFQ in ERP",
    "O8": "External data feeds: licensing and data classification",
}


def palette(dark):
    if dark:
        return dict(bg="#16191c", ink="#eef1f3", mute="#b0bac3", rule="#4a5159", band="#1c2024", red="#ff6a5e", dark=True)
    return dict(bg="#ffffff", ink="#0d0f11", mute="#46505a", rule="#b3bcc4", band="#f7f8f9", red="#d91f14", dark=False)


def _t(x, y, s, size=13, weight=400, fill="#000", anchor="middle"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="Inter, Helvetica, Arial, sans-serif" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" dominant-baseline="middle">{escape(s)}</text>')


def _rect(x, y, w, h, fill, stroke, sw=1.1, dash=False, rx=5):
    d = ' stroke-dasharray="5 4"' if dash else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'


def _badge(x, y, code, p):
    return (f'<rect x="{x - 30:.1f}" y="{y - 9:.1f}" width="34" height="18" rx="9" fill="{p["red"]}"/>'
            + _t(x - 13, y, code, 11, 700, "#ffffff"))


KIND = {"shared": "shared", "agent": "agent", "sor": "existing", "ext": "people"}


def _box(x, y, w, h, kind, p, title, sub=None, badge=None, size=13, tag=False):
    fill, stroke, accent, sw, dash = scopes.style(KIND.get(kind, kind), p["dark"])
    o = [_rect(x, y, w, h, fill, stroke, sw, bool(dash))]
    if sub:
        o.append(_t(x + w / 2, y + h / 2 - 9, title, size, 600, p["ink"]))
        o.append(_t(x + w / 2, y + h / 2 + 9, sub, 12, 400, p["mute"]))
    else:
        o.append(_t(x + w / 2, y + h / 2, title, size, 600, p["ink"]))
    if tag:
        o.append(_t(x + w / 2, y + h - 10, scopes.LABEL[KIND.get(kind, kind)], 9.5, 700, accent))
    if badge:
        o.append(_badge(x + w - 4, y + 2, badge, p))
    return "".join(o)


def _band(x, y, w, h, title, p, note=None, scope=None):
    o = [_rect(x, y, w, h, p["band"], p["rule"], rx=6), _t(x + 14, y + 17, title, 14, 700, p["ink"], "start")]
    if scope:
        _, stroke, accent, _, _ = scopes.style(scope, p["dark"])
        lab = scopes.LONG[scope].upper()
        cw = len(lab) * 6.6 + 18
        o.append(_rect(x + w - 14 - cw, y + 5, cw, 20, scopes.style(scope, p["dark"])[0], stroke, 1.4, rx=10))
        o.append(_t(x + w - 14 - cw / 2, y + 15, lab, 10.5, 700, accent))
    elif note:
        o.append(_t(x + w - 14, y + 17, note, 12, 400, p["mute"], "end"))
    return "".join(o)


def _row(y, items, kind, p, vendor, h, top=32, pad=14, gap=10):
    n = len(items)
    cw = (CW - 2 * pad - (n - 1) * gap) / n
    o = []
    for i, (g, v, b) in enumerate(items):
        t, s = v if vendor else g
        o.append(_box(CX + pad + i * (cw + gap), y + top, cw, h, kind, p, t, s, b))
    return o


def _arrow(x, y1, y2, p, horiz=False):
    if horiz:
        return (f'<line x1="{y1}" y1="{x}" x2="{y2 - 7}" y2="{x}" stroke="{p["mute"]}" stroke-width="1.8"/>'
                f'<path d="M{y2 - 9},{x - 5} L{y2},{x} L{y2 - 9},{x + 5} Z" fill="{p["mute"]}"/>')
    return (f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2 - 6}" stroke="{p["mute"]}" stroke-width="1.6"/>'
            f'<path d="M{x - 5},{y2 - 8} L{x},{y2} L{x + 5},{y2 - 8} Z" fill="{p["mute"]}"/>')


def block_svg(vendor=False, dark=False):
    p = palette(dark)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" style="max-width:{W}px;'
         f'background:{p["bg"]}" role="img" aria-label="Indirect procurement agent target block architecture">',
         _rect(0, 0, W, H, p["bg"], p["bg"], rx=0),
         _t(20, 30, "Indirect procurement agent – target block architecture", 22, 700, p["ink"], "start"),
         _t(20, 54, "One dedicated agent on a shared platform. Two accounts (UAT, production). "
                    "Rules and transactions stay in systems of record.", 13, 400, p["mute"], "start")]
    # legend: ownership scopes (colour + border style + label)
    lg = [("agent", "Dedicated to this agent"), ("shared", "Shared platform, per account"),
          ("existing", "Existing enterprise system"), ("people", "People, external")]
    for i, (k, t) in enumerate(lg):
        x, y = 900 + (i % 2) * 255, 12 + (i // 2) * 22
        f, st, _, sw, dash = scopes.style(k, p["dark"])
        o.append(_rect(x, y, 26, 15, f, st, sw, bool(dash)))
        o.append(_t(x + 34, y + 8, t, 12, 500, p["ink"], "start"))
    o.append(_badge(930, 66, "O#", p))
    o.append(_t(936, 66, "Open decision (see list)", 12, 400, p["ink"], "start"))

    # rows
    r1, r2, r3, r4, r5 = 84, 200, 432, 568, 690
    o.append(_band(CX, r1, CW, 96, "User layer", p, "named users only; agent acts on their behalf", scope="people"))
    o += _row(r1, USERS, "ext", p, vendor, 50)

    o.append(_band(CX, r2, CW, 212,
                   "Processing engine – " + ("AgentCore Runtime, LangGraph agent" if vendor else "agent runtime, orchestration graph"),
                   p, scope="agent"))
    n, pad, gap = len(CAPS), 14, 10
    cw = (CW - 2 * pad - (n - 1) * gap) / n
    for i, (a, b) in enumerate(CAPS):
        o.append(_box(CX + pad + i * (cw + gap), r2 + 32, cw, 64, "agent", p, a, b))
    o += _row(r2, ENGINE_B, "agent", p, vendor, 84, top=110, gap=12)

    o.append(_band(CX, r3, CW, 116, "Shared control plane – one instance per account, reused by future agents", p, scope="shared"))
    o += _row(r3, PLANE, "shared", p, vendor, 64)

    o.append(_band(CX, r4, CW, 102, "Integration layer – all tools reached through the tool gateway", p, scope="shared"))
    o += _row(r4, INTEG, "shared", p, vendor, 56)

    o.append(_band(CX, r5, CW, 226, "Systems of record and data sources", p, scope="existing"))
    gw, gpad, ggap = (CW - 28 - 24) / 3, 14, 12
    for gi, (gt, items) in enumerate(SOR):
        gx = CX + gpad + gi * (gw + ggap)
        o.append(_rect(gx, r5 + 30, gw, 186, p["bg"], p["rule"]))
        o.append(_t(gx + 12, r5 + 46, gt, 13, 700, p["ink"], "start"))
        for j, (g, v, b) in enumerate(items):
            t, s = v if vendor else g
            o.append(_box(gx + 10, r5 + 58 + j * 52, gw - 20, 44, "sor", p, t, s, b))

    for y1, y2 in [(180, r2), (r2 + 212, r3), (r3 + 116, r4), (r4 + 102, r5)]:
        for f in (0.2, 0.5, 0.8):
            o.append(_arrow(CX + CW * f, y1, y2, p))

    # side columns
    top, bot = r1, r5 + 226
    for (title, items), x, kind in ((LEFT, LX, "left"), (RIGHT, RX, "right")):
        o.append(_rect(x, top, SW, bot - top, p["band"], p["rule"], rx=6))
        o.append(_t(x + SW / 2, top + 18, title, 14, 700, p["ink"]))
        n = len(items)
        bh = (bot - top - 44 - (n - 1) * 12 - 10) / n
        for i, it in enumerate(items):
            y = top + 40 + i * (bh + 12)
            if kind == "left":
                g, v, b = it
                t, s = v if vendor else g
            else:
                t, (gw_, vw_), b = it
                s = vw_ if vendor else gw_
            sc = SIDE_SCOPE[t if not vendor else (it[0][0] if kind == "left" else it[0])]
            fill, stroke, accent, sw, dash = scopes.style(sc, p["dark"])
            o.append(_rect(x + 10, y, SW - 20, bh, fill, stroke, sw, bool(dash)))
            o.append(_t(x + SW / 2, y + bh / 2 - 9, t, 12.5, 600, p["ink"]))
            o.append(_t(x + SW / 2, y + bh / 2 + 9, s, 11.5, 400, p["mute"]))
            o.append(_t(x + SW / 2, y + bh - 12, scopes.LABEL[sc], 9.5, 700, accent))
            if b:
                o.append(_badge(x + SW - 14, y + 2, b, p))

    # environments and delivery
    ey, eh = bot + 22, 196
    o.append(_band(20, ey, W - 40, eh, "Environments and delivery", p,
                   "promotion UAT → production only through the pipeline; UAT never connects to production systems"))
    gx, gwid = 34, 220
    o.append(_box(gx, ey + 32, gwid, eh - 46, "shared", p,
                  "GitLab CI/CD" if vendor else "CI/CD pipeline", "build, test, evaluate, deploy", tag=True))
    o.append(_t(gx + gwid / 2, ey + eh - 58, "evaluation gate before prod", 11.5, 400, p["mute"]))
    ex = gx + gwid + 44
    ew = (W - 40 - 14 - ex + 20 - 44) / 2
    for k, (name, pills, b) in enumerate(ENVS):
        x = ex + k * (ew + 44)
        o.append(_arrow(ey + 32 + (eh - 46) / 2, x - 40, x - 2, p, horiz=True))
        o.append(_rect(x, ey + 32, ew, eh - 46, p["bg"], p["ink"], 1.4))
        o.append(_t(x + 12, ey + 48, name, 13, 700, p["ink"], "start"))
        if b:
            o.append(_badge(x + ew - 4, ey + 34, b, p))
        pw = (ew - 34) / 2
        for j, (g, v) in enumerate(pills):
            px, py = x + 12 + (j % 2) * (pw + 10), ey + 62 + (j // 2) * 38
            f_, st_, _a, sw_, d_ = scopes.style(ENV_SCOPE[j], p["dark"])
            o.append(_rect(px, py, pw, 30, f_, st_, min(sw_, 2.2), bool(d_)))
            o.append(_t(px + pw / 2, py + 15, v if vendor else g, 11.5, 500, p["ink"]))

    o.append(_t(20, H - 16, "Illustrative target state. O# marks decisions still open. Sample landscape; "
                            "component choices are subject to technical validation.", 12, 400, p["mute"], "start"))
    o.append("</svg>")
    return "".join(o)


if __name__ == "__main__":
    import sys
    sys.stdout.write(block_svg("--vendor" in sys.argv, "--dark" in sys.argv))
