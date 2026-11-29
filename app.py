"""Agentic indirect procurement: live architecture walkthrough and alignment board.

Run:  streamlit run app.py
Simulation only. No cloud, API-management or ERP system is called.
Labels are generic by default; vendor product names can be shown from the sidebar.
"""
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

import block_diagram as bd
import bundle
import topology_diagram as td
import flow_engine as fe

STATE_FILE = Path(__file__).with_name("board_state.json")
LAYER_STATUS = ["Not discussed", "Aligned", "Needs validation", "Gap"]
DEC_STATUS = ["Open", "Proposed", "Agreed", "Deferred"]

st.set_page_config(page_title="Agentic Procurement Architecture", layout="wide")
st.markdown("""
<style>
.block-container{padding-top:1.6rem;max-width:1900px}
.card{border:1px solid #c3cbd2;border-radius:4px;padding:14px 16px;margin-bottom:10px}
.card.deny{border:2px solid #e8251a}
.tag{display:inline-block;font-size:12px;font-weight:600;padding:2px 8px;border-radius:2px;margin-right:6px;border:1px solid currentColor}
.t-LLM{color:#3b4fd8}.t-Deterministic{color:#0b7a4b}.t-Human{color:#9a6a00}.t-Policy{color:#e8251a}.t-Platform{color:#5a6670}
.phase{display:inline-block;padding:4px 10px;margin:0 4px 4px 0;border:1px solid #c3cbd2;border-radius:2px;font-size:13px}
.phase.on{background:#0d0f11;color:#fff;border-color:#0d0f11}
.phase.done{border-color:#0d0f11}
.small{font-size:13px;opacity:.75}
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


if "board" not in st.session_state:
    st.session_state.board = load_board()
ss = st.session_state
ss.setdefault("idx", 0)
ss.setdefault("approvals", {})
ss.setdefault("playing", False)
ss.setdefault("cfg", None)

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.header("Scenario")
    budget_ok = st.toggle("Budget available on cost centre", value=True)
    inject = st.toggle("Supplier quote contains prompt injection", value=True)
    st.header("Display")
    vendor = st.toggle("Show vendor product names", value=False,
                       help="Off: generic component names only.")
    dark = st.toggle("Dark diagrams", value=False)
    speed = st.slider("Play speed (seconds per step)", 0.5, 4.0, 1.5, 0.5)
    st.divider()
    st.caption("Simulation of the proposed target architecture. Amounts, IDs, token counts and "
               "costs are sample values. No external system is called.")

cfg = (budget_ok, inject)
if ss.cfg != cfg:
    ss.cfg, ss.idx, ss.approvals, ss.playing = cfg, 0, {}, False

steps = fe.build_steps(budget_ok=budget_ok, inject=inject, approvals=ss.approvals)
ss.idx = min(ss.idx, len(steps) - 1)
cur = steps[ss.idx]
at_gate = bool(cur["gate"]) and cur["gate"] not in ss.approvals
at_end = ss.idx == len(steps) - 1 and not at_gate

st.title("Agentic indirect procurement: end-to-end architecture flow")
st.caption(f"Request: “{fe.SAMPLE_REQUEST}”")


@st.cache_data(show_spinner=False)
def _bundle():
    data = bundle.build_zip()
    return data, bundle.sha256(data)


with st.expander("Run it on your laptop (Windows)"):
    _zip, _sha = _bundle()
    c_a, c_b = st.columns([3, 1])
    c_a.markdown(f"Small bundle ({len(_zip) / 1024:.0f} KB): source and a launcher only. Python 3.10+ is needed on first "
                 f"launch; packages install once. Simulation only, nothing external is called.<br>"
                 f"<span class='small'>SHA-256 {_sha}</span>", unsafe_allow_html=True)
    c_b.download_button("Download Windows bundle", _zip, bundle.NAME, "application/zip", width="stretch")

tab_block, tab_topo, tab_deploy, tab_review, tab_flow, tab_align, tab_dec = st.tabs(
    ["Block architecture", "Reference topology", "Deployment model", "Architecture review", "Live flow",
     "Architecture alignment", "Decision board"])

# ---------------------------------------------------------------- block architecture
with tab_block:
    svg = bd.block_svg(vendor=vendor, dark=dark)
    st.markdown(f'<div style="overflow-x:auto">{svg}</div>', unsafe_allow_html=True)
    st.download_button("Download diagram (.svg)", svg, "block_architecture.svg", "image/svg+xml")
    st.subheader("Open decisions on the diagram")
    st.dataframe(pd.DataFrame([{"id": k, "open decision": v} for k, v in bd.OPEN.items()]),
                 hide_index=True, width="stretch")

# ---------------------------------------------------------------- topology and deployment
with tab_topo:
    st.caption("Reference topology for one agent in one environment, with a worked example. "
               "Proposed design for evaluation; not an approved or tenant-verified architecture.")
    tsvg = td.topology_svg(vendor=vendor, dark=dark)
    st.markdown(f'<div style="overflow-x:auto">{tsvg}</div>', unsafe_allow_html=True)
    st.download_button("Download topology (.svg)", tsvg, "reference_topology.svg", "image/svg+xml")

with tab_deploy:
    dsvg = td.deployment_svg(vendor=vendor, dark=dark)
    st.markdown(f'<div style="overflow-x:auto">{dsvg}</div>', unsafe_allow_html=True)
    st.download_button("Download deployment model (.svg)", dsvg, "deployment_model.svg", "image/svg+xml")
    opts = Path(__file__).with_name("DEPLOYMENT_OPTIONS.md")
    if opts.exists():
        st.markdown(opts.read_text(encoding="utf-8"))

# ---------------------------------------------------------------- review
with tab_review:
    review = Path(__file__).with_name("REVIEW.md")
    if review.exists():
        st.markdown(review.read_text(encoding="utf-8"))
    else:
        st.info("REVIEW.md not found next to app.py.")

# ---------------------------------------------------------------- live flow
with tab_flow:
    b = st.columns([1, 1, 1, 1.2, 1.4, 3])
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

    if ss.idx >= 0 and any(s["title"].startswith("Score quotes") for s in done):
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

# ---------------------------------------------------------------- alignment
with tab_align:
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

# ---------------------------------------------------------------- decisions
with tab_dec:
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
               "using the same app instance.")

# ---------------------------------------------------------------- autoplay
if ss.playing:
    if at_gate or at_end:
        ss.playing = False
        st.rerun()
    time.sleep(speed)
    ss.idx += 1
    st.rerun()
