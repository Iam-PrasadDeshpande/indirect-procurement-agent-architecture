"""Agentic indirect procurement: architecture explorer, live flow and alignment board.

Run:  streamlit run app.py
Simulation only. No cloud, API-management, ERP or data-platform system is called.
Labels are generic by default; vendor product names can be shown from the header selector.
"""
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import streamlit as st

import allocation_diagram as ad
import instances_diagram as idg
import block_diagram as bd
import bundle
import flow_engine as fe
import mobile
import viewer
import topology_diagram as td

STATE_FILE = Path(__file__).with_name("board_state.json")
LAYER_STATUS = ["Not discussed", "Aligned", "Needs validation", "Gap"]
DEC_STATUS = ["Open", "Proposed", "Agreed", "Deferred"]

# scenario label -> (budget available, quote contains prompt injection)
SCENARIOS = {
    "Budget available · quote contains an injection attempt": (True, True),
    "Budget available · clean quote": (True, False),
    "Budget exhausted · quote contains an injection attempt": (False, True),
    "Budget exhausted · clean quote": (False, False),
}
SCN = list(SCENARIOS)
PAGES = {"home": "Home", "flow": "Live flow", "review": "Architecture review",
         "align": "Alignment board", "dec": "Decision board"}
LABELS = ["Generic names", "Vendor product names"]
DIAGRAMS = ["Light diagrams", "Dark diagrams"]

st.set_page_config(page_title="Agentic Procurement Architecture", layout="wide",
                   initial_sidebar_state="collapsed")

st.markdown("""
<style>
:root{--blue:#0a6ed1;--ink:#1d2d3e;--mut:#5b6b7b;--line:#d9dee3;--bg:#f4f6f8}
header[data-testid=stHeader],[data-testid=stSidebar],[data-testid=stSidebarCollapsedControl],
#MainMenu,footer{display:none!important}
.stApp{background:var(--bg)}
[data-testid=stElementContainer]:has(style){display:none!important}
.block-container{padding:0 0 3.5rem 0!important;max-width:none!important}
/* shell bar */
.st-key-shell{background:#fff;border-bottom:1px solid var(--line);padding:.55rem 1.5rem;
  position:sticky;top:0;z-index:50;align-items:center}
.st-key-shell [data-testid=stPopover] button{border:0;background:transparent;font-weight:600;color:var(--ink)}
.brand{display:flex;align-items:center;gap:12px;line-height:1.15}
.logo{width:36px;height:36px;border-radius:9px;background:var(--blue);color:#fff;font-weight:700;
  display:flex;align-items:center;justify-content:center;font-size:17px}
.brand small{display:block;font-size:10.5px;letter-spacing:.06em;color:var(--mut);font-weight:600;text-transform:uppercase}
.brand b{font-size:15px;color:var(--ink)}
.pill{display:inline-block;font-size:10.5px;font-weight:700;letter-spacing:.05em;color:var(--blue);
  background:#e8f1fb;border:1px solid #bcd6f2;padding:5px 10px;border-radius:4px;white-space:nowrap}
.st-key-shell [data-baseweb=select]>div{min-height:34px;font-size:13px}
/* page */
.st-key-page{max-width:1320px;margin:0 auto;padding:1.6rem 1.5rem 1rem}
.eyebrow{font-size:11px;letter-spacing:.09em;font-weight:700;color:var(--mut);text-transform:uppercase}
h1.hero{font-size:34px;line-height:1.15;margin:.35rem 0 .6rem;color:var(--ink);font-weight:700;padding:0}
.lede{max-width:700px;color:#3c4d5e;font-size:15px;line-height:1.55;margin-bottom:1rem}
.st-key-chips button{border-radius:999px;border:1px solid #a9cdf0;background:#fff;color:var(--blue);
  min-height:0;padding:3px 12px;font-size:12.5px}
.st-key-chips button:hover{background:#e8f1fb;border-color:var(--blue)}
.meta{font-size:12.5px;color:var(--mut)}
.meta b{color:var(--ink)}
.chip{display:inline-block;border:1px solid var(--line);background:#fff;border-radius:999px;padding:2px 10px;
  margin-left:8px;font-size:12px;color:var(--ink)}
/* how it works */
.steps{display:flex;align-items:stretch;gap:0;margin:.6rem 0 1rem}
.stp{flex:1;background:#fff;border:1px solid var(--line);border-radius:6px;padding:14px 16px}
.stp.on{border-color:var(--blue);background:#f1f7fd}
.stp b{display:block;font-size:14.5px;color:var(--ink)}
.stp i{display:block;font-style:normal;font-size:12.5px;color:var(--mut);margin:2px 0 6px}
.stp span{font-size:13px;color:#3c4d5e;line-height:1.4;display:block}
.arr{align-self:center;color:var(--blue);padding:0 10px;font-size:17px}
.st-key-laptop{border:1px dashed #a9cdf0;background:#f1f7fd;border-radius:6px;padding:12px 16px;margin-top:.4rem}
.st-key-laptop p{margin:0;font-size:13px;color:#3c4d5e}
.st-key-laptop b{color:var(--ink)}
/* cards used by live flow */
.card{border:1px solid #c3cbd2;border-radius:4px;padding:14px 16px;margin-bottom:10px;background:#fff}
.card.deny{border:2px solid #e8251a}
.tag{display:inline-block;font-size:12px;font-weight:600;padding:2px 8px;border-radius:2px;margin-right:6px;border:1px solid currentColor}
.t-LLM{color:#3b4fd8}.t-Deterministic{color:#0b7a4b}.t-Human{color:#9a6a00}.t-Policy{color:#e8251a}.t-Platform{color:#5a6670}
.phase{display:inline-block;padding:4px 10px;margin:0 4px 4px 0;border:1px solid #c3cbd2;border-radius:2px;font-size:13px;background:#fff}
.phase.on{background:#0d0f11;color:#fff;border-color:#0d0f11}
.phase.done{border-color:#0d0f11}
.small{font-size:13px;opacity:.75}
/* footer */
.foot{position:fixed;left:0;right:0;bottom:0;background:#fff;border-top:1px solid var(--line);
  padding:7px 1.5rem;font-size:11.5px;color:var(--mut);display:flex;justify-content:space-between;gap:24px;z-index:40}
.foot b{color:var(--ink)}
@media(max-width:900px){.steps{flex-direction:column}.arr{transform:rotate(90deg);padding:6px 0}
  .foot span:last-child{display:none}h1.hero{font-size:27px}}
/* phone */
@media(max-width:640px){
  html,body,.stApp{overflow-x:hidden}
  .block-container{padding-bottom:4.5rem!important}
  .st-key-shell{flex-wrap:wrap!important;gap:.4rem .6rem!important;padding:.5rem .8rem}
  .brand small{display:none}.brand b{font-size:14px}.pill{display:none}
  .st-key-shell>div:nth-child(3),.st-key-shell>div:nth-child(6){display:none!important}
  .st-key-shell>div:nth-child(2){flex:1 1 200px!important}
  .st-key-shell{position:static!important}
  .st-key-shell>div:nth-child(4),.st-key-shell>div:nth-child(5){width:auto!important;flex:1 1 140px!important;
    min-width:0!important}
  .st-key-page{padding:1rem .8rem .6rem}
  h1.hero{font-size:24px}.lede{font-size:14px}
  .st-key-chips{flex-wrap:wrap!important}
  .st-key-chips button{min-height:38px;white-space:normal;text-align:left}
  .stButton button,.stDownloadButton button{min-height:44px}
  .meta{line-height:1.9}.chip{margin:4px 0 0 0;display:inline-block}
  .stp{padding:12px 14px}
  .st-key-laptop{padding:10px 12px}
  .hint{display:block}
  div[style*="overflow-x:auto"]>svg{min-width:900px!important;width:900px!important;max-width:none!important}
  .foot{padding:6px .8rem;font-size:10.5px}
  [data-testid=stMetric]{padding:2px 0}
}
.hint{display:none;font-size:12px;color:var(--mut);margin:.2rem 0}
</style>""", unsafe_allow_html=True)


# ---------------------------------------------------------------- shared board state
def default_board():
    return {
        "layers": [{"layer": l, "component": c, "responsibility": r, "status": "Not discussed", "notes": ""}
                   for l, c, r in fe.LAYERS],
        "decisions": [{**d, "status": "Open", "owner": "Platform architecture lead", "notes": ""}
                      for d in fe.DECISIONS],
        "updated": None,
    }


def load_board():
    if STATE_FILE.exists():
        try:
            board = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            have = {d["id"] for d in board.get("decisions", [])}
            board.setdefault("decisions", []).extend(  # decisions added after the board was saved
                {**d, "status": "Open", "owner": "Platform architecture lead", "notes": ""}
                for d in fe.DECISIONS if d["id"] not in have)
            return board
        except (json.JSONDecodeError, OSError):
            st.warning("Saved board could not be read; starting from defaults.")
    return default_board()


def save_board(board):
    board["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    STATE_FILE.write_text(json.dumps(board, indent=2), encoding="utf-8")


def board_markdown(board):
    lines = ["# Architecture alignment summary", f"_Updated: {board.get('updated') or 'not saved'}_", "",
             "## Layers", "| Layer | Component | Status | Notes |", "|---|---|---|---|"]
    lines += [f"| {l['layer']} | {l['component']} | {l['status']} | {l['notes']} |" for l in board["layers"]]
    lines += ["", "## Decisions", "| ID | Priority | Decision | Status | Owner | Notes |", "|---|---|---|---|---|---|"]
    lines += [f"| {d['id']} | {d['priority']} | {d['decision']} | {d['status']} | {d['owner']} | {d['notes']} |"
              for d in board["decisions"]]
    return "\n".join(lines)


@st.cache_data(show_spinner=False)
def _bundle():
    data = bundle.build_zip()
    return data, bundle.sha256(data)


if "board" not in st.session_state:
    st.session_state.board = load_board()
ss = st.session_state
ss.setdefault("labels_val", LABELS[0])
ss.setdefault("diagrams_val", DIAGRAMS[0])

_TO_MOBILE = {"review": "more", "align": "board", "dec": "board"}
_TO_DESKTOP = {"diag": "home", "board": "dec", "more": "review"}


def _detect_view():
    """Phones get the mobile app layout. ?view=mobile|desktop overrides and is remembered for the session."""
    q = st.query_params.get("view")
    if q in ("mobile", "desktop"):
        return q
    if "view" in ss:
        return ss.view
    try:
        ua = st.context.headers.get("user-agent", "") or ""
    except Exception:
        ua = ""
    return "mobile" if re.search(r"Mobi|Android|iPhone|iPod", ua) else "desktop"


_first = "view" not in ss
ss.view = _detect_view()
MOBILE = ss.view == "mobile"
_q = st.query_params.get("page")
ss.setdefault("page", _q if _q in PAGES or _q in mobile.MPAGES else "home")
if MOBILE and ss.page in _TO_MOBILE:
    ss.page = _TO_MOBILE[ss.page]
if not MOBILE and ss.page in _TO_DESKTOP:
    ss.page = _TO_DESKTOP[ss.page]
ss.setdefault("scn", 0)
ss.setdefault("idx", 0)
ss.setdefault("approvals", {})
ss.setdefault("playing", False)
ss.setdefault("cfg", None)


# ---------------------------------------------------------------- navigation and scenario callbacks
def go(page_key):
    ss.page = page_key
    ss.playing = False


def sync_labels(key="labels"):
    ss.labels_val = ss[key]


def sync_diagrams(key="diagrams"):
    ss.diagrams_val = ss[key]


def show_vendor():
    """Switch to vendor product names (generic is the default). Also resets the selectors that mirror it."""
    ss.labels_val = LABELS[1]
    for k in ("labels", "m_labels"):
        if k in ss:
            ss[k] = LABELS[1]


def set_view(v):
    ss.view = v
    st.query_params["view"] = v
    ss.page = "home"
    ss.playing = False


def on_scn_select():
    ss.scn = SCN.index(ss["scn_sel"])


def run_flow(i=None):
    if i is not None:
        ss.scn = i
        ss["scn_sel"] = SCN[i]
    ss.idx, ss.approvals, ss.playing = 0, {}, False
    ss.page = "flow"


# ---------------------------------------------------------------- shell bar
if not MOBILE:
    with st.container(horizontal=True, vertical_alignment="center", key="shell"):
        with st.popover("☰  Menu"):
            st.caption("PROCUREMENT AGENT WORKSPACE")
            for k, v in PAGES.items():
                st.button(v, key=f"nav_{k}", on_click=go, args=(k,), width="stretch",
                          type="primary" if ss.page == k else "secondary")
            st.divider()
            st.button("Switch to mobile view", key="to_mobile", on_click=set_view, args=("mobile",), width="stretch")
        st.markdown(f'<div class="brand"><div class="logo">A</div><div><small>Indirect procurement agent · '
                    f'local demo</small><b>{PAGES[ss.page]}</b></div></div>', unsafe_allow_html=True)
        st.space("stretch")
        ss["labels"], ss["diagrams"] = ss.labels_val, ss.diagrams_val  # source of truth; no separate default
        st.selectbox("Labels", LABELS, key="labels", on_change=sync_labels, args=("labels",), label_visibility="collapsed", width=190)
        st.selectbox("Diagrams", DIAGRAMS, key="diagrams", on_change=sync_diagrams, args=("diagrams",), label_visibility="collapsed", width=160)
        st.markdown('<span class="pill">LOCAL SIMULATION</span>', unsafe_allow_html=True)

vendor = ss.labels_val == LABELS[1]
dark = ss.diagrams_val == DIAGRAMS[1]
budget_ok, inject = SCENARIOS[SCN[ss.scn]]

cfg = (budget_ok, inject)
if ss.cfg != cfg:
    ss.cfg, ss.idx, ss.approvals, ss.playing = cfg, 0, {}, False

steps = fe.build_steps(budget_ok=budget_ok, inject=inject, approvals=ss.approvals)
ss.idx = min(ss.idx, len(steps) - 1)
cur = steps[ss.idx]
at_gate = bool(cur["gate"]) and cur["gate"] not in ss.approvals
at_end = ss.idx == len(steps) - 1 and not at_gate


def diagram_view(svg, key, plain_first=False):
    """Pan/zoom/full-screen viewer, plus a plain scrolling page. Tall tables show the plain page first."""
    plain = '<div style="overflow-x:auto;-webkit-overflow-scrolling:touch">' + svg + '</div>'
    if plain_first:
        st.markdown(plain, unsafe_allow_html=True)
        with st.expander("Open in the zoom, pan and full-screen viewer"):
            viewer.show(svg, dark, 760, key=f"dv_{key}")  # content generated by this app only
        return
    st.caption("Drag to pan, Ctrl + scroll or pinch to zoom, double-click to fit. ⛶ is full screen, ↗ opens the diagram in its own tab.")
    viewer.show(svg, dark, 760, key=f"dv_{key}")  # content generated by this app only
    with st.expander("Show as a normal scrolling page instead"):
        st.markdown(plain, unsafe_allow_html=True)


def scenario_row(run_label):
    c1, c2 = st.columns([4.2, 1], vertical_alignment="bottom")
    ss["scn_sel"] = SCN[ss.scn]  # ss.scn is the source of truth; keeps the widget in step with chips
    c1.selectbox("Scenario", SCN, key="scn_sel", on_change=on_scn_select)
    c2.button(run_label, type="primary", width="stretch", on_click=run_flow)


def scenario_row_mobile(run_label="Run flow"):
    ss["scn_sel"] = SCN[ss.scn]
    st.selectbox("Scenario", SCN, key="scn_sel", on_change=on_scn_select)
    st.button(run_label, type="primary", width="stretch", on_click=run_flow, icon=":material/play_arrow:")


page = st.container(key="page")

# ================================================================ MOBILE APP
if MOBILE:
    mobile.render(SimpleNamespace(
        ss=ss, fe=fe, bd=bd, td=td, steps=steps, cur=cur, at_gate=at_gate, at_end=at_end, vendor=vendor, dark=dark,
        SCN=SCN, LABELS=LABELS, DIAGRAMS=DIAGRAMS, DEC_STATUS=DEC_STATUS, LAYER_STATUS=LAYER_STATUS,
        go=go, run_flow=run_flow, set_view=set_view, show_vendor=show_vendor, sync_labels=sync_labels, sync_diagrams=sync_diagrams,
        scenario_row_mobile=scenario_row_mobile, save_board=save_board, load_board=load_board,
        board_markdown=board_markdown))

# ================================================================ HOME
elif ss.page == "home":
    with page:
        st.markdown('<div class="eyebrow">Procurement / Agent</div>'
                    '<h1 class="hero">Explore the indirect procurement agent</h1>'
                    '<div class="lede">One dedicated agent plans a purchase request, calls typed tools through a gateway '
                    'with policy checks, and reads simulated SAP and non-SAP systems. People approve; nothing is posted. '
                    'Pick a scenario and run the flow end to end.</div>', unsafe_allow_html=True)
        st.caption(f"Sample request: “{fe.SAMPLE_REQUEST}”")
        scenario_row("Run flow →")
        with st.container(horizontal=True, key="chips"):
            for i, name in enumerate(SCN):
                st.button(name, key=f"chip{i}", on_click=run_flow, args=(i,))
        st.markdown(f'<div class="meta">Effective scenario: <b>{SCN[ss.scn]}</b>'
                    f'<span class="chip">Routed to <b>Indirect procurement agent</b></span></div>',
                    unsafe_allow_html=True)
        st.write("")

        t1, t2, t2b, t2c, t3, t4 = st.tabs(["→  How it works", "▦  Block architecture", "▣  Who owns what",
                                            "⧉  Separate vs shared", "◇  Reference topology", "▤  Deployment model"])
        with t1:
            st.markdown(
                '<div class="steps">'
                '<div class="stp"><b>You ask</b><i>Plain request</i><span>Describe what you need and the cost centre. '
                'The requester signs in; identity travels with every call.</span></div><div class="arr">→</div>'
                '<div class="stp on"><b>Agent runtime</b><i>One agent · plans and calls</i><span>Classifies the request, '
                'checks contract and budget, drafts the RFQ, explains the ranking. One isolated session per conversation.'
                '</span></div><div class="arr">→</div>'
                '<div class="stp"><b>Tools and policy</b><i>Gateway · policy · typed tools</i><span>Every tool call is '
                'authorised. Rules and scoring are deterministic; people approve RFQ and award.</span></div>'
                '<div class="arr">→</div>'
                '<div class="stp"><b>Systems of record</b><i>SAP · non-SAP · data</i><span>Simulated layers answer the '
                'tool calls. Orders and approvals stay in the system of record; no tenant is connected.</span></div>'
                '</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="meta" style="gap:8px;flex-wrap:wrap"><b>Colours in every diagram:</b>'
                '<span class="chip" style="background:#d6e4ff;border:2.5px solid #1747b5">Dedicated to this agent</span>'
                '<span class="chip" style="background:#d3f0e0;border:1.5px solid #0b6e45">Shared platform (per account)</span>'
                '<span class="chip" style="background:#e9ecef;border:1.5px solid #5d6872">Existing enterprise system</span>'
                '<span class="chip" style="background:#fff;border:1.5px dashed #5d6872">People</span></div>',
                unsafe_allow_html=True)
            st.markdown("**Open decisions on the diagram**")
            st.dataframe(pd.DataFrame([{"id": k, "open decision": v} for k, v in bd.OPEN.items()]),
                         hide_index=True, width="stretch")
        with t2:
            svg = bd.block_svg(vendor=vendor, dark=dark)
            diagram_view(svg, "block")
            st.download_button("Download diagram (.svg)", svg, "block_architecture.svg", "image/svg+xml")
        with t2b:
            st.caption("Which components are dedicated to the agent, which are shared platform services (and what slice each "
                       "agent gets), and which already exist. Same colours as every other diagram.")
            asvg = ad.allocation_svg(vendor=vendor, dark=dark)
            diagram_view(asvg, "own")
            st.download_button("Download ownership view (.svg)", asvg, "ownership.svg", "image/svg+xml")
        with t2c:
            st.caption("Product by product: which ones need their own instance for each agent, which are one shared instance "
                       "with an own slice per agent, and which already exist. Proposed design; verify product behaviour with the vendor.")
            if not vendor:
                n1, n2 = st.columns([4, 1.4], vertical_alignment="center")
                n1.info("Product names are hidden (Labels: Generic names). Show them to see AWS, Portkey, Databricks and the rest.")
                n2.button("Show product names", key="show_vendor_d", on_click=show_vendor, width="stretch")
            isvg = idg.instances_svg(vendor=vendor, dark=dark)
            diagram_view(isvg, "inst", plain_first=True)
            st.download_button("Download separate-vs-shared view (.svg)", isvg, "instances.svg", "image/svg+xml")
        with t3:
            st.caption("Reference topology for one agent in one environment, with a worked example. "
                       "Proposed design for evaluation; not an approved or tenant-verified architecture.")
            tsvg = td.topology_svg(vendor=vendor, dark=dark)
            diagram_view(tsvg, "topo")
            st.download_button("Download topology (.svg)", tsvg, "reference_topology.svg", "image/svg+xml")
        with t4:
            dsvg = td.deployment_svg(vendor=vendor, dark=dark)
            diagram_view(dsvg, "dep")
            st.download_button("Download deployment model (.svg)", dsvg, "deployment_model.svg", "image/svg+xml")
            opts = Path(__file__).with_name("DEPLOYMENT_OPTIONS.md")
            if opts.exists():
                st.markdown(opts.read_text(encoding="utf-8"))

        _zip, _sha = _bundle()
        with st.container(key="laptop"):
            c_a, c_b = st.columns([4, 1.1], vertical_alignment="center")
            c_a.markdown(f"**Run it on your laptop**  \nWindows bundle. Python 3.10+ is needed on first launch. "
                         f"{len(_zip) / 1024:.0f} KB · SHA-256 {_sha[:16]}…")
            c_b.download_button("Download Windows bundle ↓", _zip, bundle.NAME, "application/zip", width="stretch")

# ================================================================ REVIEW
elif ss.page == "review":
    with page:
        review = Path(__file__).with_name("REVIEW.md")
        if review.exists():
            st.markdown(review.read_text(encoding="utf-8"))
        else:
            st.info("REVIEW.md not found next to app.py.")

# ================================================================ LIVE FLOW
elif ss.page == "flow":
    with page:
        scenario_row("Restart")
        b = st.columns([1, 1, 1, 1.2, 1.5, 2.3], vertical_alignment="bottom")
        if b[0].button("Reset", width="stretch"):
            ss.idx, ss.approvals, ss.playing = 0, {}, False
            st.rerun()
        if b[1].button("Back", width="stretch", disabled=ss.idx == 0):
            ss.idx -= 1
            ss.playing = False
            st.rerun()
        if b[2].button("Step", width="stretch", disabled=at_gate or at_end):
            ss.idx += 1
            ss.playing = False
            st.rerun()
        if b[3].button("Pause" if ss.playing else "Play", width="stretch",
                       disabled=(at_gate or at_end) and not ss.playing):
            ss.playing = not ss.playing
            st.rerun()
        if b[4].button("Run to next stop", width="stretch", disabled=at_gate or at_end):
            while ss.idx < len(steps) - 1 and not (steps[ss.idx]["gate"] and steps[ss.idx]["gate"] not in ss.approvals):
                ss.idx += 1
            ss.playing = False
            st.rerun()
        speed = b[5].select_slider("Seconds per step", options=[0.5, 1.0, 1.5, 2.0, 3.0, 4.0], value=1.5)

        phase_now = cur["phase"]
        seen = {s["phase"] for s in steps[: ss.idx + 1]}
        chips = "".join(
            f'<span class="phase {"on" if p == phase_now else "done" if p in seen else ""}">{p}</span>'
            for p in fe.PHASES)
        st.markdown(chips + f' <span class="small">Step {ss.idx + 1} of {len(steps)}'
                    f'{" so far (branch pending)" if at_gate else ""}</span>', unsafe_allow_html=True)

        left, right = st.columns([2.3, 1])
        with left:
            st.graphviz_chart(fe.to_dot(steps, ss.idx, vendor=vendor, dark=dark))
        with right:
            deny = " deny" if cur["deny"] else ""
            frm, to = fe.label(cur["frm"], vendor).replace("\n", " "), fe.label(cur["to"], vendor).replace("\n", " ")
            st.markdown(
                f'<div class="card{deny}"><span class="tag t-{cur["control"]}">{cur["control"]}</span>'
                f'<span class="small">{frm} → {to}</span><h4 style="margin:.4rem 0">{cur["title"]}</h4>'
                f'<div>{cur["detail"]}</div>'
                f'<div class="small" style="margin-top:8px">{fe.CONTROL_HELP[cur["control"]]}</div></div>',
                unsafe_allow_html=True)
            if cur["end"]:
                (st.error if cur["deny"] else st.success)(cur["end"])
            st.markdown(f"**Acting principal:** {cur['principal'] or 'unchanged'}  \n"
                        f"**Policy decision:** {cur['policy'] or 'none at this step'}")
            done = steps[: ss.idx + 1]
            tok = sum(s["tokens"] for s in done)
            cost = sum(fe.step_cost(s) for s in done)
            c1, c2 = st.columns(2)
            c1.metric("LLM tokens", f"{tok:,}")
            c2.metric("LLM cost (sample)", f"${cost:.4f}")
            mix = pd.Series([s["control"] for s in done]).value_counts()
            st.caption("Who decided so far: " + ", ".join(f"{k} {v}" for k, v in mix.items()))
            if cur["data"]:
                with st.expander("Data passed at this step", expanded=False):
                    st.json(cur["data"])
            if cur["decisions"]:
                dmap = {d["id"]: d for d in ss.board["decisions"]}
                st.markdown("**Architecture decisions this step depends on**")
                for did in cur["decisions"]:
                    d = dmap.get(did)
                    if d:
                        st.markdown(f"- `{did}` {d['decision']} — **{d['status']}**")

            if at_gate:
                who = "category buyer" if cur["gate"] == "rfq" else "cost-centre owner"
                st.warning(f"Waiting for the {who}. Approve or reject to continue.")
                g1, g2 = st.columns(2)
                if g1.button("Approve", type="primary", width="stretch"):
                    ss.approvals = {**ss.approvals, cur["gate"]: "approved"}
                    ss.idx += 1
                    st.rerun()
                if g2.button("Reject", width="stretch"):
                    ss.approvals = {**ss.approvals, cur["gate"]: "rejected"}
                    ss.idx += 1
                    st.rerun()

        if any(s["title"].startswith("Score quotes") for s in done):
            st.subheader("Deterministic quote scoring")
            st.caption("Calculated in code; the model only explains the result.")
            st.dataframe(pd.DataFrame(fe.score_quotes()), hide_index=True, width="stretch")

        st.subheader("Execution trace")
        trace = pd.DataFrame([{
            "#": k + 1, "phase": s["phase"],
            "from": fe.label(s["frm"], vendor).replace("\n", " "),
            "to": fe.label(s["to"], vendor).replace("\n", " "),
            "step": s["title"], "control": s["control"],
            "policy": s["policy"] or "", "tokens": int(s["tokens"] or 0),
            "decisions": ", ".join(s["decisions"]),
        } for k, s in enumerate(done)])
        st.dataframe(trace, hide_index=True, width="stretch")

# ================================================================ ALIGNMENT
elif ss.page == "align":
    with page:
        st.subheader("Is each layer understood and agreed?")
        layers = pd.DataFrame(ss.board["layers"])
        if not vendor:
            st.caption("Component column uses generic names.")
        cnt = layers["status"].value_counts()
        k = st.columns(4)
        for col, s_ in zip(k, LAYER_STATUS):
            col.metric(s_, int(cnt.get(s_, 0)))
        edited = st.data_editor(
            layers, hide_index=True, width="stretch", key="layers_ed",
            disabled=["layer", "component", "responsibility"],
            column_config={
                "status": st.column_config.SelectboxColumn("Status", options=LAYER_STATUS, required=True),
                "notes": st.column_config.TextColumn("Notes", width="large"),
            })
        ss.board["layers"] = edited.to_dict("records")

# ================================================================ DECISIONS
elif ss.page == "dec":
    with page:
        st.subheader("Architecture decisions")
        dec = pd.DataFrame(ss.board["decisions"])
        cnt = dec["status"].value_counts()
        k = st.columns(4)
        for col, s_ in zip(k, DEC_STATUS):
            col.metric(s_, int(cnt.get(s_, 0)))
        used = {}
        for s in steps:
            for d in s["decisions"]:
                used[d] = used.get(d, 0) + 1
        dec["flow steps"] = dec["id"].map(lambda x: used.get(x, 0))
        edited = st.data_editor(
            dec, hide_index=True, width="stretch", key="dec_ed",
            disabled=["id", "priority", "decision", "options", "recommendation", "flow steps"],
            column_config={
                "status": st.column_config.SelectboxColumn("Status", options=DEC_STATUS, required=True),
                "owner": st.column_config.TextColumn("Owner role"),
                "notes": st.column_config.TextColumn("Notes", width="large"),
                "flow steps": st.column_config.NumberColumn("Steps in current flow"),
            })
        ss.board["decisions"] = edited.drop(columns=["flow steps"]).to_dict("records")

        st.divider()
        s1, s2, s3, s4 = st.columns(4)
        if s1.button("Save board", type="primary", width="stretch"):
            save_board(ss.board)
            st.success(f"Saved {ss.board['updated']}")
        if s2.button("Reload saved", width="stretch"):
            ss.board = load_board()
            ss.pop("layers_ed", None)
            ss.pop("dec_ed", None)
            st.rerun()
        s3.download_button("Download JSON", json.dumps(ss.board, indent=2), "alignment_board.json",
                           "application/json", width="stretch")
        s4.download_button("Download summary (.md)", board_markdown(ss.board), "alignment_summary.md",
                           "text/markdown", width="stretch")
        st.caption(f"Last saved: {ss.board.get('updated') or 'never'}. Saved state is shared by everyone "
                   "using the same app instance; on a hosted app it is temporary, so download the JSON to keep it.")

# ---------------------------------------------------------------- footer
if not MOBILE:
  st.markdown('<div class="foot"><span><b>Demo and learning purposes only.</b> Sample data; no cloud, API-management, '
            'ERP or data-platform system is connected.</span>'
              '<span>Proposed design for evaluation, not an approved or tenant-verified architecture.</span></div>',
              unsafe_allow_html=True)

# ---------------------------------------------------------------- autoplay
if ss.playing and ss.page == "flow" and not MOBILE:
    if at_gate or at_end:
        ss.playing = False
        st.rerun()
    time.sleep(speed)
    ss.idx += 1
    st.rerun()
