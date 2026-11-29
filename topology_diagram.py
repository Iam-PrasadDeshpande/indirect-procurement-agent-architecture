"""Reference topology for ONE agent (runtime path, control plane, deployment) with a worked example.

Self-contained SVG. Generic component names by default; vendor=True shows product names.
No organisation, people or internal platform names are used. Sample values only.
Status: proposed design for evaluation, not an approved or tenant-verified architecture.
"""
from html import escape
from textwrap import wrap

W, H = 1740, 1400
COL = [30 + 290 * i for i in range(6)]
BW, BH = 220, 110
ROW = {"A": 120, "B": 330, "C": 520, "D": 740}

LIGHT = dict(bg="#f1f4f7", ink="#14202e", mut="#4a5a6a", card="#ffffff", line="#5a6670",
             id=("#fff6d6", "#b58900"), llm=("#f3e6f7", "#7a3d99"), run=("#e6eefb", "#0b4f9e"),
             gw=("#ffefdd", "#c26a00"), sap=("#efe9f8", "#5b3d99"), ctl=("#e4f5ef", "#0f8a6a"),
             dep=("#eceeef", "#5a6670"), hum=("#fbeaea", "#c2261a"), red="#b3261e")
DARK = dict(bg="#0d1117", ink="#e8edf2", mut="#a6b3c0", card="#161b22", line="#8b98a5",
            id=("#3a3112", "#e0b83a"), llm=("#2c1d38", "#c08be0"), run=("#12294a", "#6aa6f0"),
            gw=("#3a2610", "#f0a24a"), sap=("#25203f", "#a58bf0"), ctl=("#10312a", "#4cc9a4"),
            dep=("#1e242b", "#8b98a5"), hum=("#3a1816", "#f07b72"), red="#ff8a80")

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
    "pol":   ("Policy store", "who may call which tool with which data class",
              "AgentCore Policy (Cedar)", "who may call which tool with which data class"),
    "obs":   ("Observability", "one trace id per request; cost per outcome",
              "CloudWatch + Evaluations", "one trace id per request; cost per outcome"),
    "state": ("Memory + checkpoints", "per-user namespace; resume state for approvals",
              "AgentCore Memory + checkpoint store", "per-user namespace; resume state for approvals"),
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

    def box(self, key, x, y, kind, dashed=False, w=BW, h=BH):
        fill, stroke = self.t[kind]
        n = N[key]
        title, sub = (n[2], n[3]) if self.v else (n[0], n[1])
        dash = ' stroke-dasharray="7 5"' if dashed else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="2"{dash}/>')
        tl = wrap(title, 24)[:2]
        yy = y + 26
        for ln in tl:
            self.text(x + 12, yy, ln, 15, 700)
            yy += 19
        for ln in wrap(sub, 30)[: (3 if len(tl) == 1 else 2)]:
            self.text(x + 12, yy + 2, ln, 12.5, 400, self.t["mut"])
            yy += 16

    def group(self, x, y, w, h, label, kind):
        _, stroke = self.t[kind]
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="{stroke}" '
                 f'stroke-width="2.4" stroke-dasharray="12 7"/>')
        self.text(x + 14, y + 22, label, 14, 700, stroke)

    def edge(self, pts, kind="run", label=None, lx=None, ly=None, both=False, dash=None):
        col = {"run": self.t["run"][1], "llm": self.t["llm"][1], "tok": self.t["id"][1],
               "reg": self.t["ctl"][1], "dep": self.t["dep"][1], "pol": self.t["hum"][1]}[kind]
        dash = dash or {"tok": "9 4 2 4", "reg": "9 5", "dep": "2 6", "pol": "9 5"}.get(kind, "")
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        ms = f' marker-start="url(#as-{kind})"' if both else ""
        self.add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="3"{da} '
                 f'marker-end="url(#ae-{kind})"{ms}/>')
        if label:
            pw = int(len(label) * 6.9 + 10)
            self.add(f'<rect x="{lx - pw / 2}" y="{ly - 14}" width="{pw}" height="20" rx="4" '
                     f'fill="{self.t["bg"]}" fill-opacity="0.92"/>')
            self.text(lx, ly, label, 12.5, 600, col, "middle")

    def badge(self, x, y, n):
        self.add(f'<circle cx="{x}" cy="{y}" r="13" fill="{self.t["red"]}"/>')
        self.text(x, y + 5, str(n), 13, 700, "#ffffff", "middle")

    def defs(self):
        out = ['<defs>']
        cols = {"run": self.t["run"][1], "llm": self.t["llm"][1], "tok": self.t["id"][1],
                "reg": self.t["ctl"][1], "dep": self.t["dep"][1], "pol": self.t["hum"][1]}
        for k, c in cols.items():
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
    s.add(f'<rect x="1360" y="26" width="350" height="40" rx="20" fill="{t["ctl"][0]}" stroke="{t["ctl"][1]}" stroke-width="2.4"/>')
    s.text(1535, 52, "Same topology in UAT and Production", 14, 700, t["ctl"][1], "middle")
    for key, lab in (("A", "IDENTITY · LLM · HUMAN"), ("B", "RUNTIME PATH"),
                     ("C", "NON-SAP · DATA"), ("D", "CONTROL PLANE · DEPLOY")):
        s.text(W - 30, ROW[key] - 12 if key != "A" else ROW[key] - 12, lab, 13, 700, t["mut"], "end")

    # boundaries
    s.group(300, 300, 550, 170, "Agent account (UAT or Production)", "run")
    s.group(880, 300, 260, 170, "API management", "gw")
    s.group(1170, 300, 550, 170, "SAP landscape", "sap")
    s.group(880, 490, 840, 200, "Non-SAP and data landscape", "dep")

    # boxes
    s.box("idp", COL[0], ROW["A"], "id")
    s.box("llmgw", COL[1], ROW["A"], "llm")
    s.box("model", COL[2], ROW["A"], "llm")
    s.box("appr", COL[4], ROW["A"], "hum")
    s.box("chan", COL[0], ROW["B"], "run")
    s.box("rt", COL[1], ROW["B"], "run")
    s.box("tgw", COL[2], ROW["B"], "gw")
    s.box("sapapi", COL[3], ROW["B"], "gw")
    s.box("integ", COL[4], ROW["B"], "sap", dashed=True)
    s.box("erp", COL[5], ROW["B"], "sap")
    s.box("tools", COL[3], ROW["C"], "gw")
    s.box("nsys", COL[4], ROW["C"], "dep")
    s.box("dsrc", COL[5], ROW["C"], "dep")
    s.box("ci", COL[0], ROW["D"], "dep")
    s.box("reg", COL[1], ROW["D"], "ctl")
    s.box("pol", COL[2], ROW["D"], "hum")
    s.box("obs", COL[3], ROW["D"], "ctl")
    s.box("state", COL[4], ROW["D"], "dep")

    yb = ROW["B"] + 55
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
    s.edge([(720, 440), (720, 575), (900, 575)], "run", "non-SAP / data tools", 812, 568)
    s.edge([(1120, 575), (1190, 575)], "run", "REST / MCP", 1155, 596)
    s.edge([(1010, 630), (1010, 668), (1590, 668), (1590, 630)], "run", "governed SQL", 1300, 684)
    # control plane
    s.edge([(110, 740), (110, 690), (360, 690), (360, 440)], "dep", "deploy", 235, 682)
    s.edge([(250, 795), (320, 795)], "dep", "publish", 285, 788)
    s.edge([(440, 740), (440, 440)], "reg", "agent record", 440, 640)
    s.edge([(500, 740), (500, 705), (650, 705), (650, 440)], "reg", "tool descriptor", 575, 722)
    s.edge([(780, 740), (780, 440)], "pol", "allow / deny", 780, 640)

    # badges for the worked example
    for n, (x, y) in enumerate([(140, 240), (285, yb - 22), (380, 248), (575, yb - 22), (780, 600),
                                (865, yb - 22), (720, 500), (1100, 540), (1300, 258),
                                (1445, yb - 22), (1100, 752)], start=1):
        s.badge(x, y, n)

    # legend
    ly = 880
    s.add(f'<rect x="30" y="{ly}" width="1680" height="70" rx="10" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.2"/>')
    s.text(48, ly + 28, "LEGEND", 13, 700, t["mut"])
    items = [("run", "Runtime invocation", ""), ("llm", "LLM invocation", ""), ("tok", "Identity / token", "9 4 2 4"),
             ("reg", "Registration / discovery", "9 5"), ("pol", "Policy decision", "9 5"), ("dep", "Deployment", "2 6")]
    x = 150
    for k, lab, dash in items:
        c = {"run": t["run"][1], "llm": t["llm"][1], "tok": t["id"][1], "reg": t["ctl"][1],
             "pol": t["hum"][1], "dep": t["dep"][1]}[k]
        da = f' stroke-dasharray="{dash}"' if dash else ""
        s.add(f'<line x1="{x}" y1="{ly + 24}" x2="{x + 46}" y2="{ly + 24}" stroke="{c}" stroke-width="3"{da}/>')
        s.text(x + 56, ly + 29, lab, 13.5, 400)
        x += 235
    s.add(f'<rect x="1560" y="{ly + 14}" width="28" height="20" rx="4" fill="none" stroke="{t["line"]}" '
          f'stroke-width="2" stroke-dasharray="6 4"/>')
    s.text(1596, ly + 29, "Conditional", 13.5)
    s.text(48, ly + 54, "The registry records agents and tools and is never an execution hop. The tool gateway and the SAP API layer are two gateways "
                        "in series with separate jobs. All hops also emit traces to observability (not drawn).", 12.5, 400, t["mut"])

    # worked example
    ey = 985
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

    def card(x, y, w, h, title, lines, kind, dashed=False):
        fill, stroke = t[kind]
        da = ' stroke-dasharray="7 5"' if dashed else ""
        s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="2"{da}/>')
        s.text(x + 12, y + 25, title, 15, 700)
        for i, ln in enumerate(lines):
            s.text(x + 12, y + 46 + 17 * i, ln, 12.5, 400, t["mut"])

    # channels
    card(30, 130, 1680, 60, "Channels", ["chat and ERP UI; user token from the identity provider"], "run")
    s.edge([(870, 190), (870, 222)], "run")
    # shared platform
    s.group(30, 222, 1680, 160, "Shared platform services · one set per account · reused by every agent", "gw")
    xs = 50
    for k in ("idp", "gw", "llm", "reg", "obs"):
        g, v = DEP_N[k]
        title, sub = v if vendor else g
        card(xs, 262, 310, 100, title, [sub], "gw")
        xs += 330
    s.edge([(870, 382), (870, 418)], "run", "MCP / LLM / registry / trace only through these", 1130, 406, both=True)
    # agent runtime layer
    s.group(30, 418, 1100, 300, "Agent runtime layer · one dedicated deployment per agent", "run")
    rt = N["rt"][2] if vendor else N["rt"][0]
    card(50, 456, 1060, 250, rt + " · procurement agent", [], "run")
    s.text(62, 500, "Versions and aliases: live version + canary version; promotion by pipeline, rollback by alias.", 13, 400, t["mut"])
    for i in range(3):
        card(62 + i * 340, 520, 320, 90, f"Session {i + 1}", ["isolated compute and memory", "ends on completion or checkpoint"], "run")
    s.text(62, 640, "Scales with concurrent sessions; no always-on instances; scale to zero while waiting for approvals.", 13, 400, t["mut"])
    s.text(62, 662, "Inside one deployment: single orchestration graph, capabilities as nodes, deterministic tools called through the gateway.", 13, 400, t["mut"])
    s.text(62, 684, "Pipeline-built; role scoped to this agent only (least privilege).", 13, 400, t["mut"])
    # future agents
    s.group(1160, 418, 550, 300, "Later agents (not in scope now)", "dep")
    card(1180, 456, 510, 100, "Another agent · own runtime deployment", ["own role, own version, own scaling", "reuses all platform services above"], "dep", True)
    card(1180, 574, 510, 100, "Only if a trigger fires", ["split a capability with different permissions or SLA", "per-tenant runtime for data residency"], "dep", True)
    # state + tools row
    s.text(30, 752, "Outside the runtime: deterministic tools as functions behind the gateway; memory and checkpoints in managed stores; "
                    "approvals in the system of record.", 13.5, 400, t["mut"])
    return s.done("Recommended deployment model",
                  "Shared platform services per account, one dedicated runtime deployment per agent, isolated sessions, later agents reuse the platform.")
