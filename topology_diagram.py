"""Reference topology for ONE agent (runtime path, control plane, deployment) with a worked example.

Self-contained SVG. Generic component names by default; vendor=True shows product names.
No organisation, people or internal platform names are used. Sample values only.
Status: proposed design for evaluation, not an approved or tenant-verified architecture.
"""
from html import escape
from textwrap import wrap

import scopes

W, H = 1740, 1400
COL = [30 + 290 * i for i in range(6)]
BW, BH = 220, 110
ROW = {"A": 120, "B": 330, "C": 540, "D": 760}

LIGHT = dict(bg="#f1f4f7", ink="#14202e", mut="#46505a", card="#ffffff", line="#5a6670", red="#b3261e",
             edge="#14202e", hum=("#fff1d6", "#b36b00"), dark=False)
DARK = dict(bg="#0d1117", ink="#e8edf2", mut="#b0bac4", card="#161b22", line="#8b98a5", red="#ff8a80",
            edge="#e8edf2", hum=("#3a2a10", "#f0b24a"), dark=True)

# ownership scope of every topology component (see scopes.py)
OWN = {"idp": "existing", "llmgw": "shared", "model": "existing", "appr": "existing", "chan": "people",
       "rt": "agent", "tgw": "shared", "sapapi": "shared", "integ": "existing", "erp": "existing",
       "tools": "shared", "nsys": "existing", "dsrc": "existing", "ci": "shared", "reg": "shared",
       "pol": "shared", "obs": "shared", "state": "agent"}

# key: (generic title, generic sub, vendor title, vendor sub)
N = {
    "idp":   ("Identity provider", "users, groups, workload identity; user token on sign-in",
              "Enterprise identity provider", "users, groups; workload identity per environment"),
    "llmgw": ("LLM gateway", "model routing, guardrails, budgets, fallback",
              "Portkey", "model routing, guardrails, budgets, fallback"),
    "model": ("Approved model providers", "reached only through the LLM gateway",
              "Approved model providers", "reached only through Portkey"),
    "appr":  ("Approval workflow", "named human decides; system of record keeps the result",
              "ERP release / ITSM workflow", "named human decides; result stays in the system of record"),
    "chan":  ("Requester channel", "chat or ERP UI; application unchanged",
              "Teams / Fiori", "chat or ERP UI; application unchanged"),
    "rt":    ("Agent runtime", "one dedicated deployment; one isolated session per conversation",
              "AgentCore Runtime", "one dedicated deployment; one isolated session per conversation"),
    "tgw":   ("Tool gateway + policy", "MCP endpoint; every tool call authorised",
              "AgentCore Gateway + Policy", "MCP endpoint; Cedar check on every tool call"),
    "sapapi": ("SAP API layer", "SAP API products, quotas, payload validation",
               "Apigee MCP", "SAP API products, quotas, payload validation"),
    "integ": ("Integration + private link", "conditional; only if backend is private",
              "Integration Suite + Cloud Connector", "conditional; only if backend is private"),
    "erp":   ("ERP backend", "contracts, budget, PR, PO; business authorisation",
              "SAP S/4HANA", "contracts, budget, PR, PO; business authorisation"),
    "tools": ("Non-SAP and data tools", "gateway targets; quotes are untrusted input",
              "Gateway targets (REST/MCP, SQL)", "supplier portal, contract store, Databricks SQL"),
    "nsys":  ("Non-SAP systems", "supplier portal, contract store, ITSM",
              "Non-SAP systems", "supplier portal, contract store, ITSM"),
    "dsrc":  ("Data sources", "spend, supplier performance, business context",
              "Databricks + business context", "spend, supplier performance, entities"),
    "ci":    ("CI/CD pipeline", "builds one artifact; deploys UAT, then Production",
              "GitLab CI/CD", "one image digest promoted UAT to Production"),
    "reg":   ("Agent and tool registry", "agent record, tool descriptors, owners, approval",
              "AWS Agent Registry", "agent record, tool descriptors, owners, approval"),
    "pol":   ("Policy store", "org baseline plus per-agent set; who may call which tool, which data class",
              "AgentCore Policy (Cedar)", "org baseline plus per-agent set; who may call which tool, which data class"),
    "obs":   ("Observability", "one trace id per request; cost per outcome",
              "CloudWatch + Evaluations", "one trace id per request; cost per outcome"),
    "state": ("Memory + checkpoints", "agent-own namespace, per user; resume state; platform sets retention",
              "AgentCore Memory + checkpoint store", "agent-own namespace, per user; resume state; platform sets retention"),
}

EXAMPLE = [
    ("Sign in", "Requester signs in; the identity provider issues a user token."),
    ("Request", "“External data-engineering consultant, 3 months from 1 Feb, about EUR 45,000, cost centre 4100.” A new isolated session starts in the agent runtime."),
    ("Understand", "Runtime asks the LLM gateway to classify: services request, above the 3-quote threshold. Guardrails and budget apply; the model decides nothing binding."),
    ("Tool call", "Runtime calls “check_contract_and_budget” through the tool gateway with the user’s identity attached."),
    ("Policy", "Policy engine checks principal, tool, data class: read tool, allowed. Write tools would also need an approval reference."),
    ("ERP lookup", "SAP API layer, then ERP backend: no framework contract; EUR 61,200 available on cost centre 4100. Requester identity is propagated, so the ERP audit log shows the requester."),
    ("Quotes", "Non-SAP tools fetch 3 supplier quotes. Quote text is untrusted: an embedded instruction is stripped and logged, never followed."),
    ("Score", "A deterministic tool scores the quotes (price, delivery, risk). The model only explains the ranking."),
    ("Human gate", "RFQ and award go to the approval workflow. The runtime saves a checkpoint and ends the invocation, so nothing runs or bills while waiting hours or days."),
    ("Resume + write", "Approval event resumes the session. The write tool carries the approval reference, passes policy, and the ERP returns RFQ 6000000412, PR 10004711, PO 4500098812."),
    ("Trace", "Every hop emitted a span under one trace id; tokens and cost are attributed to this request, so cost per successful outcome is measurable."),
]


def _theme(dark):
    return DARK if dark else LIGHT


def _esc(s):
    return escape(s, quote=False)


class _Svg:
    def __init__(self, vendor, dark, w, h):
        self.v, self.t, self.o = vendor, _theme(dark), []
        self.w, self.h = w, h

    def add(self, s):
        self.o.append(s)

    def text(self, x, y, s, size=14, weight=400, fill=None, anchor="start", italic=False):
        fill = fill or self.t["ink"]
        st = ' font-style="italic"' if italic else ""
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
                 f'text-anchor="{anchor}"{st}>{_esc(s)}</text>')

    def box(self, key, x, y, kind=None, dashed=False, w=BW, h=BH):
        sc = OWN[key]
        fill, stroke, accent, sw, sdash = scopes.style(sc, self.t["dark"])
        n = N[key]
        title, sub = (n[2], n[3]) if self.v else (n[0], n[1])
        dash = ' stroke-dasharray="7 5"' if (dashed or sdash) else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="{sw}"{dash}/>')
        tl = wrap(title, 24)[:2]
        yy = y + 26
        for ln in tl:
            self.text(x + 12, yy, ln, 15, 700)
            yy += 19
        for ln in wrap(sub, 30)[: (3 if len(tl) == 1 else 2)]:
            self.text(x + 12, yy + 2, ln, 12.5, 400, self.t["mut"])
            yy += 16
        self.text(x + w - 10, y + h - 9, scopes.LABEL[sc], 10.5, 700, accent, "end")

    def group(self, x, y, w, h, label, kind=None):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="{self.t["line"]}" '
                 f'stroke-width="2" stroke-dasharray="3 6"/>')
        self.text(x + 14, y + 22, label, 14, 700, self.t["mut"])

    def _ecol(self, kind):
        return self.t["red"] if kind == "pol" else self.t["edge"] if kind in ("run", "llm", "tok") else self.t["line"]

    def edge(self, pts, kind="run", label=None, lx=None, ly=None, both=False, dash=None):
        col = self._ecol(kind)
        dash = dash or {"llm": "14 5", "tok": "9 4 2 4", "reg": "9 5", "dep": "2 6", "pol": "4 4"}.get(kind, "")
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        ms = f' marker-start="url(#as-{kind})"' if both else ""
        self.add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{2.4 if kind in ("reg", "dep") else 3}"{da} '
                 f'marker-end="url(#ae-{kind})"{ms}/>')
        if label:
            pw = int(len(label) * 6.9 + 10)
            self.add(f'<rect x="{lx - pw / 2}" y="{ly - 14}" width="{pw}" height="20" rx="4" '
                     f'fill="{self.t["bg"]}" fill-opacity="0.94"/>')
            self.text(lx, ly, label, 12.5, 600, col, "middle")

    def badge(self, x, y, n):
        self.add(f'<circle cx="{x}" cy="{y}" r="13" fill="{self.t["red"]}"/>')
        self.text(x, y + 5, str(n), 13, 700, "#ffffff", "middle")

    def defs(self):
        out = ['<defs>']
        for k in ("run", "llm", "tok", "reg", "dep", "pol"):
            c = self._ecol(k)
            out.append(f'<marker id="ae-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" '
                       f'markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>')
            out.append(f'<marker id="as-{k}" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="8" '
                       f'markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>')
        out.append('</defs>')
        return "".join(out)

    def done(self, title, desc):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'style="width:100%;height:auto" role="img" aria-label="{_esc(title)}" '
                f'font-family="Segoe UI, Helvetica, Arial, sans-serif"><title>{_esc(title)}</title>'
                f'<desc>{_esc(desc)}</desc>')
        bg = f'<rect width="{self.w}" height="{self.h}" fill="{self.t["bg"]}"/>'
        return head + self.defs() + bg + "".join(self.o) + "</svg>"


def topology_svg(vendor=False, dark=False):
    s = _Svg(vendor, dark, W, H)
    t = s.t
    s.text(30, 44, "Agent reference topology · one agent, one environment", 30, 700)
    s.text(30, 72, "Channel → agent runtime → tool gateway → SAP API layer → integration → ERP; "
                   "non-SAP and data branch; human approval gate; control plane and deployment below", 15, 400, t["mut"])
    s.text(30, 98, "PROPOSED DESIGN FOR EVALUATION · ILLUSTRATIVE EXAMPLE · NOT AN APPROVED OR TENANT-VERIFIED ARCHITECTURE",
           14, 700, t["red"])
    s.add(f'<rect x="1360" y="26" width="350" height="40" rx="20" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="2"/>')
    s.text(1535, 52, "Same topology in UAT and Production", 14, 700, t["ink"], "middle")
    for key, lab in (("A", "IDENTITY · LLM · HUMAN"), ("B", "RUNTIME PATH"),
                     ("C", "NON-SAP · DATA"), ("D", "CONTROL PLANE · DEPLOY")):
        s.text(W - 30, ROW[key] - 12, lab, 13, 700, t["mut"], "end")

    # boundaries (neutral; colour is reserved for ownership)
    s.group(300, 300, 550, 185, "Agent account (UAT or Production)")
    s.group(880, 300, 260, 185, "API management")
    s.group(1170, 300, 550, 185, "SAP landscape")
    s.group(880, 505, 840, 200, "Non-SAP and data landscape")

    # boxes (scope comes from OWN)
    s.box("idp", COL[0], ROW["A"])
    s.box("llmgw", COL[1], ROW["A"])
    s.box("model", COL[2], ROW["A"])
    s.box("appr", COL[4], ROW["A"])
    s.box("chan", COL[0], ROW["B"])
    s.box("rt", COL[1], ROW["B"])
    s.box("tgw", COL[2], ROW["B"])
    s.box("sapapi", COL[3], ROW["B"])
    s.box("integ", COL[4], ROW["B"], dashed=True)
    s.box("erp", COL[5], ROW["B"])
    s.box("tools", COL[3], ROW["C"])
    s.box("nsys", COL[4], ROW["C"])
    s.box("dsrc", COL[5], ROW["C"])
    s.box("ci", COL[0], ROW["D"])
    s.box("reg", COL[1], ROW["D"])
    s.box("pol", COL[2], ROW["D"])
    s.box("obs", COL[3], ROW["D"])
    s.box("state", COL[4], ROW["D"])

    yb = ROW["B"] + 55
    yc = ROW["C"] + 55
    # runtime path
    s.edge([(250, yb), (320, yb)], "run", "user token", 285, yb + 78)
    s.edge([(540, yb), (610, yb)], "run", "MCP call", 575, yb + 78)
    s.edge([(830, yb), (900, yb)], "run", "API call", 865, yb + 78)
    s.edge([(1120, yb), (1190, yb)], "run", "OBO token", 1155, yb + 78)
    s.edge([(1410, yb), (1480, yb)], "run", "RFC / OData", 1445, yb + 78)
    # identity + llm + approval
    s.edge([(140, 230), (140, 330)], "tok", "sign-in, user token", 140, 268)
    s.edge([(380, 330), (380, 230)], "llm", "LLM request", 380, 288)
    s.edge([(540, 175), (610, 175)], "llm", "model call", 575, 160)
    s.edge([(500, 330), (500, 285), (1300, 285), (1300, 230)], "run", "approval request  /  resume event",
           900, 278, both=True)
    # non-SAP and data branch
    s.edge([(720, 440), (720, yc), (900, yc)], "run", "non-SAP / data tools", 812, yc - 7)
    s.edge([(1120, yc), (1190, yc)], "run", "REST / MCP", 1155, yc + 21)
    s.edge([(1010, 650), (1010, 684), (1590, 684), (1590, 650)], "run", "governed SQL", 1300, 700)
    # control plane
    s.edge([(110, 760), (110, 712), (360, 712), (360, 440)], "dep", "deploy", 235, 704)
    s.edge([(250, 815), (320, 815)], "dep", "publish", 285, 808)
    s.edge([(440, 760), (440, 440)], "reg", "agent record", 440, 660)
    s.edge([(500, 760), (500, 727), (650, 727), (650, 440)], "reg", "tool descriptor", 575, 744)
    s.edge([(780, 760), (780, 440)], "pol", "allow / deny", 780, 660)

    # badges for the worked example
    for n, (x, y) in enumerate([(140, 240), (285, yb - 22), (380, 248), (575, yb - 22), (780, 620),
                                (865, yb - 22), (720, 520), (1100, 562), (1300, 258),
                                (1445, yb - 22), (1100, 772)], start=1):
        s.badge(x, y, n)

    # legend: ownership (fill + border) and connection types (line style)
    ly = 905
    s.add(f'<rect x="30" y="{ly}" width="1680" height="112" rx="10" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.2"/>')
    s.text(48, ly + 28, "OWNERSHIP", 13, 700, t["mut"])
    x = 170
    for sc in scopes.SCOPES:
        f, st, ac, sw, sd = scopes.style(sc, t["dark"])
        da = ' stroke-dasharray="6 4"' if sd else ""
        s.add(f'<rect x="{x}" y="{ly + 13}" width="40" height="24" rx="5" fill="{f}" stroke="{st}" stroke-width="{sw}"{da}/>')
        s.text(x + 50, ly + 25, scopes.LONG[sc], 13.5, 700)
        s.text(x + 50, ly + 41, scopes.RULE[sc].split(". ")[0] + ".", 11.5, 400, t["mut"])
        x += 410
    s.text(48, ly + 70, "CONNECTIONS", 13, 700, t["mut"])
    items = [("run", "Runtime call", ""), ("llm", "LLM call", "14 5"), ("tok", "Identity / token", "9 4 2 4"),
             ("reg", "Registration / discovery", "9 5"), ("pol", "Policy decision", "4 4"), ("dep", "Deployment", "2 6")]
    x = 170
    for k, lab, dash in items:
        da = f' stroke-dasharray="{dash}"' if dash else ""
        s.add(f'<line x1="{x}" y1="{ly + 66}" x2="{x + 46}" y2="{ly + 66}" stroke="{s._ecol(k)}" stroke-width="3"{da}/>')
        s.text(x + 56, ly + 71, lab, 13.5, 400)
        x += 235
    s.add(f'<rect x="1580" y="{ly + 56}" width="28" height="20" rx="4" fill="none" stroke="{t["line"]}" '
          f'stroke-width="2" stroke-dasharray="6 4"/>')
    s.text(1616, ly + 71, "Conditional", 13.5)
    s.text(48, ly + 98, "Shared components are the same for every agent; a new agent only adds a configured slice (its own policy set, "
                        "budget, tool allow-list, trace namespace). The registry is never an execution hop. All hops also emit traces (not drawn).",
           12, 400, t["mut"])

    # worked example
    ey = 1050
    s.text(30, ey, "Worked example · one request through the topology (sample values)", 20, 700)
    colw, rowh = 830, 0
    pos = [(30, ey + 20), (880, ey + 20)]
    yy = [ey + 20, ey + 20]
    for i, (head, body) in enumerate(EXAMPLE):
        c = 0 if i < 6 else 1
        x, y = pos[c][0], yy[c]
        lines = wrap(body, 98)
        h = 34 + 18 * len(lines)
        s.add(f'<rect x="{x}" y="{y}" width="{colw}" height="{h}" rx="8" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1"/>')
        s.badge(x + 22, y + 22, i + 1)
        s.text(x + 44, y + 27, head, 15, 700)
        for j, ln in enumerate(lines):
            s.text(x + 44, y + 46 + 18 * j, ln, 13, 400, t["mut"])
        yy[c] += h + 10
    s.h = int(max(yy) + 24)  # size the canvas from the content so the last example steps are never clipped
    return s.done("Agent reference topology with worked example",
                  "Proposed reference topology for one agent: channel, agent runtime, tool gateway, SAP API layer, integration, ERP, "
                  "non-SAP and data branch, human approval gate, control plane and deployment, with an 11-step worked example.")


# ---------------------------------------------------------------------------- deployment view
DW, DH = 1740, 780

DEP_N = {
    "gw": (("Tool gateway", "one per account"), ("Gateway + Policy", "one per account")),
    "llm": (("LLM gateway", "one per account"), ("Portkey", "one per account")),
    "reg": (("Registry", "agents and tools"), ("AWS Agent Registry", "agents and tools")),
    "obs": (("Observability", "traces, cost, quality"), ("CloudWatch + Evaluations", "traces, cost, quality")),
    "idp": (("Identity exchange", "user token, workload identity"), ("Identity provider + exchange", "user token, workload identity")),
}


def deployment_svg(vendor=False, dark=False):
    s = _Svg(vendor, dark, DW, DH)
    t = s.t
    s.text(30, 44, "Recommended deployment model · shared platform, dedicated agent, isolated sessions", 28, 700)
    s.text(30, 72, "Unit of deployment = the agent. Identical module in the UAT account and the Production account; "
                   "one artifact promoted by the pipeline.", 15, 400, t["mut"])
    s.text(30, 98, "PROPOSED DESIGN FOR EVALUATION · NOT AN APPROVED OR TENANT-VERIFIED ARCHITECTURE", 14, 700, t["red"])
    short = {"agent": "Dedicated to this agent", "shared": "Shared platform", "existing": "Existing system", "people": "People"}
    for i, sc in enumerate(scopes.SCOPES):
        f, st, ac, sw, sd = scopes.style(sc, t["dark"])
        da = ' stroke-dasharray="6 4"' if sd else ""
        lx = 830 + i * 235
        s.add(f'<rect x="{lx}" y="85" width="26" height="16" rx="4" fill="{f}" stroke="{st}" stroke-width="{sw}"{da}/>')
        s.text(lx + 34, 98, short[sc], 13, 500)

    def card(x, y, w, h, title, lines, scope, dashed=False, tag=True):
        fill, stroke, accent, sw, sd = scopes.style(scope, t["dark"])
        da = ' stroke-dasharray="7 5"' if (dashed or sd) else ""
        s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}/>')
        s.text(x + 12, y + 25, title, 15, 700)
        for i, ln in enumerate(lines):
            s.text(x + 12, y + 46 + 17 * i, ln, 12.5, 400, t["mut"])
        if tag:
            s.text(x + w - 10, y + h - 9, scopes.LABEL[scope], 10.5, 700, accent, "end")

    # channels
    card(30, 130, 1680, 60, "Channels", ["chat and ERP UI; user token from the identity provider"], "people", tag=False)
    s.edge([(870, 190), (870, 222)], "run")
    # shared platform
    s.group(30, 222, 1680, 160, "Shared platform services · one set per account · reused by every agent")
    xs = 50
    for k in ("idp", "gw", "llm", "reg", "obs"):
        g, v = DEP_N[k]
        title, sub = v if vendor else g
        card(xs, 262, 310, 100, title, [sub], "existing" if k == "idp" else "shared")
        xs += 330
    s.edge([(870, 382), (870, 418)], "run", "MCP / LLM / registry / trace only through these", 1130, 406, both=True)
    # agent runtime layer
    s.group(30, 418, 1100, 300, "Agent runtime layer · one dedicated deployment per agent")
    rt = N["rt"][2] if vendor else N["rt"][0]
    card(50, 456, 1060, 250, rt + " · procurement agent", [], "agent")
    s.text(62, 500, "Versions and aliases: live version + canary version; promotion by pipeline, rollback by alias.", 13, 400, t["mut"])
    for i in range(3):
        card(62 + i * 340, 520, 320, 90, f"Session {i + 1}", ["isolated compute and memory", "ends on completion or checkpoint"], "agent", tag=False)
    s.text(62, 640, "Scales with concurrent sessions; no always-on instances; scale to zero while waiting for approvals.", 13, 400, t["mut"])
    s.text(62, 662, "Inside one deployment: single orchestration graph, capabilities as nodes, deterministic tools called through the gateway.", 13, 400, t["mut"])
    s.text(62, 684, "Own role, own policy set, own memory namespace, own evaluation gate (least privilege).", 13, 400, t["mut"])
    # future agents
    s.group(1160, 418, 550, 300, "Later agents (not in scope now)")
    card(1180, 456, 510, 100, "Another agent · own runtime deployment", ["own role, own version, own scaling", "reuses all shared platform services above"], "agent", True)
    card(1180, 574, 510, 100, "Only if a trigger fires", ["split a capability with different permissions or SLA", "per-tenant runtime for data residency"], "agent", True, tag=False)
    s.text(30, 752, "Outside the runtime: deterministic tools as functions behind the gateway; memory and checkpoints in managed stores; "
                    "approvals in the system of record.", 13.5, 400, t["mut"])
    return s.done("Recommended deployment model",
                  "Shared platform services per account, one dedicated runtime deployment per agent, isolated sessions, later agents reuse the platform.")
