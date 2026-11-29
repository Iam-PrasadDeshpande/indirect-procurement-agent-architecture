"""Mobile app experience: bottom tab bar, step-by-step flow player, pinch-zoom diagram viewer,
card-based boards. Chosen automatically on phones (see app.py) or with ?view=mobile.

Simulation only. Generic labels by default; vendor names only behind the labels setting.
"""
import json
import time
from pathlib import Path

import pandas as pd
import streamlit as st

import allocation_diagram
import instances_diagram
import viewer

MPAGES = {  # key: (label, material icon, title)
    "home": ("Home", ":material/home:", "Home"),
    "flow": ("Flow", ":material/play_circle:", "Live flow"),
    "diag": ("Diagrams", ":material/account_tree:", "Diagrams"),
    "board": ("Board", ":material/fact_check:", "Alignment board"),
    "more": ("More", ":material/more_horiz:", "More"),
}
CONTROL_COLOUR = {"LLM": "#3b4fd8", "Deterministic": "#0b7a4b", "Human": "#9a6a00",
                  "Policy": "#e8251a", "Platform": "#5a6670"}

CSS = """
<style>
:root{--blue:#0a6ed1;--ink:#1d2d3e;--mut:#5b6b7b;--line:#d9dee3;--bg:#f4f6f8}
header[data-testid=stHeader],[data-testid=stSidebar],[data-testid=stSidebarCollapsedControl],
#MainMenu,footer{display:none!important}
html,body,.stApp{background:var(--bg);overflow-x:hidden;-webkit-tap-highlight-color:transparent;overscroll-behavior-y:contain}
.block-container{padding:0 0 6.5rem 0!important;max-width:none!important}
[data-testid=stElementContainer]:has(style){display:none!important}
.stMainBlockContainer>[data-testid=stVerticalBlock]{gap:0!important}
/* top app bar */
.mbar{position:sticky;top:0;z-index:60;background:#fff;border-bottom:1px solid var(--line);
  padding:calc(.55rem + env(safe-area-inset-top)) 14px .55rem;display:flex;align-items:center;gap:10px}
.mbar .logo{width:32px;height:32px;border-radius:8px;background:var(--blue);color:#fff;font-weight:700;
  display:flex;align-items:center;justify-content:center}
.mbar small{display:block;font-size:10px;letter-spacing:.06em;color:var(--mut);font-weight:600;text-transform:uppercase}
.mbar b{font-size:16px;color:var(--ink)}
.mbar .pill{margin-left:auto;font-size:9.5px;font-weight:700;letter-spacing:.05em;color:var(--blue);
  background:#e8f1fb;border:1px solid #bcd6f2;padding:4px 8px;border-radius:4px}
.st-key-mpage{padding:12px 14px 0}
/* bottom tab bar */
.st-key-bnav{position:fixed!important;left:0;right:0;bottom:0;z-index:100;background:#fff;border-top:1px solid var(--line);
  padding:4px 4px calc(4px + env(safe-area-inset-bottom));gap:0!important;flex-wrap:nowrap!important}
.st-key-bnav>div{flex:1 1 0!important;min-width:0!important}
.st-key-bnav button{border:0!important;background:transparent!important;min-height:54px;padding:2px 0!important;
  flex-direction:column;gap:0!important;color:var(--mut)!important;font-size:10.5px}
.st-key-bnav button p{font-size:10.5px!important;line-height:1.1;margin:0}
.st-key-bnav button span[data-testid=stIconMaterial]{font-size:24px!important;margin:0!important}
.st-key-bnav button[kind=primary]{color:var(--blue)!important;background:#e8f1fb!important;border-radius:12px}
.st-key-bnav button div[data-testid=stButtonContent],.st-key-bnav button>div{flex-direction:column;gap:0}
/* flow action bar */
.st-key-actionbar{position:fixed!important;left:0;right:0;bottom:calc(62px + env(safe-area-inset-bottom));z-index:95;
  background:rgba(255,255,255,.97);border-top:1px solid var(--line);padding:8px 12px;gap:8px!important;flex-wrap:nowrap!important}
.st-key-actionbar>div{flex:1 1 0!important;min-width:0!important}
.st-key-actionbar button{min-height:50px;font-size:15px;font-weight:600}
/* cards and bits */
.mcard{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin-bottom:10px}
.mcard.deny{border:2px solid #e8251a}
.mcard h4{margin:.35rem 0 .3rem;font-size:17px;color:var(--ink)}
.mcard .d{font-size:14.5px;line-height:1.5;color:#2b3b4b}
.eyebrow{font-size:10.5px;letter-spacing:.09em;font-weight:700;color:var(--mut);text-transform:uppercase}
h1.mh{font-size:24px;line-height:1.2;margin:.25rem 0 .5rem;color:var(--ink);font-weight:700;padding:0}
.lede{color:#3c4d5e;font-size:14.5px;line-height:1.55;margin-bottom:.8rem}
.tag{display:inline-block;font-size:11.5px;font-weight:700;padding:2px 8px;border-radius:999px;border:1px solid currentColor;margin-right:6px}
.small{font-size:12.5px;color:var(--mut)}
.prog{display:flex;gap:4px;margin:2px 0 6px}
.prog i{flex:1;height:6px;border-radius:3px;background:#d3dae0}
.prog i.done{background:#0d0f11}.prog i.on{background:var(--blue)}
.plabels{display:flex;justify-content:space-between;font-size:10.5px;color:var(--mut);margin-bottom:8px}
.plabels b{color:var(--ink)}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:6px 0 10px}
.kpis div{background:#fff;border:1px solid var(--line);border-radius:10px;padding:6px 4px;text-align:center;font-size:10.5px;color:var(--mut)}
.kpis b{display:block;font-size:18px;color:var(--ink)}
.tl{position:relative;margin:.4rem 0 1rem;padding-left:34px}
.tl .s{position:relative;background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin-bottom:10px}
.tl .s:before{content:attr(data-n);position:absolute;left:-34px;top:10px;width:24px;height:24px;border-radius:50%;
  background:var(--blue);color:#fff;font-size:12px;font-weight:700;display:flex;align-items:center;justify-content:center}
.tl .s b{display:block;font-size:14.5px;color:var(--ink)}
.tl .s i{display:block;font-style:normal;font-size:12px;color:var(--mut);margin:1px 0 4px}
.tl .s span{font-size:13px;color:#3c4d5e;line-height:1.45}
.row{display:flex;gap:8px;align-items:flex-start;padding:8px 0;border-bottom:1px solid #edf0f2;font-size:13px}
.row:last-child{border-bottom:0}.row .n{min-width:22px;color:var(--mut)}
.stButton button,.stDownloadButton button{min-height:48px;font-size:15px}
.st-key-mchips button{justify-content:flex-start;text-align:left;border-radius:12px;background:#fff;border:1px solid #a9cdf0;color:var(--blue);min-height:46px}
[data-testid=stExpander]{background:#fff;border-radius:12px;border:1px solid var(--line)}
[data-testid=stExpander] summary{padding:.7rem .9rem;font-size:14.5px}
[data-testid=stMarkdownContainer] table{display:block;overflow-x:auto;max-width:100%;font-size:12.5px}
[data-testid=stSelectbox] [data-baseweb=select]>div{min-height:48px}
input,textarea{font-size:16px!important}
.vwr{border:1px solid var(--line);border-radius:12px;overflow:hidden;background:#fff}
</style>
"""


def viewer_html(svg: str, dark: bool, height: int) -> str:
    bg = "#0d1117" if dark else "#f1f4f7"
    return f"""<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<style>html,body{{margin:0;height:100%;background:{bg};overflow:hidden;font-family:system-ui,sans-serif}}
#v{{position:absolute;inset:0;touch-action:none;overflow:hidden;cursor:grab}}
#c{{transform-origin:0 0;position:absolute;left:0;top:0;will-change:transform}}
.b{{position:absolute;right:8px;bottom:8px;display:flex;flex-direction:row;gap:6px;z-index:5;opacity:.94}}
.b button{{width:42px;height:42px;border-radius:10px;border:1px solid #8a97a3;background:#fff;color:#14202e;font-size:20px;line-height:1}}
.hint{{position:absolute;left:8px;bottom:8px;font-size:12px;color:#fff;background:rgba(20,32,46,.72);padding:4px 8px;border-radius:6px;z-index:5}}
</style></head><body>
<div id="v"><div id="c">{svg}</div></div>
<div class="b"><button id="fs" aria-label="Full screen" title="Full screen">&#x26F6;</button><button id="nt" aria-label="Open in new tab" title="Open in new tab">&#x2197;</button><button id="zi" aria-label="Zoom in">+</button><button id="zo" aria-label="Zoom out">&minus;</button><button id="fit" aria-label="Fit width">&#x2922;</button></div>
<div class="hint" id="h">Drag to pan &middot; pinch to zoom &middot; double-tap to fit</div>
<script>
(function(){{
const v=document.getElementById('v'),c=document.getElementById('c'),s=c.querySelector('svg');
const vb=s.viewBox.baseVal;const W=vb.width,H=vb.height;
s.removeAttribute('width');s.removeAttribute('height');
s.style.cssText='width:'+W+'px;height:'+H+'px;max-width:none;min-width:0;display:block';
c.style.width=W+'px';c.style.height=H+'px';
let st={{x:0,y:0,k:1}},fitK=1;
function apply(){{c.style.transform='translate('+st.x+'px,'+st.y+'px) scale('+st.k+')'}}
function fit(){{const r=v.getBoundingClientRect();fitK=r.width/W;st={{x:0,y:0,k:fitK}};apply()}}
function zoomAt(cx,cy,f){{const r=v.getBoundingClientRect();const px=cx-r.left,py=cy-r.top;
 const nk=Math.max(fitK*0.8,Math.min(4,st.k*f));const g=nk/st.k;st.x=px-(px-st.x)*g;st.y=py-(py-st.y)*g;st.k=nk;apply()}}
const pts=new Map();let prev=null;
function metrics(){{const a=[...pts.values()];if(!a.length)return null;
 if(a.length===1)return{{cx:a[0].x,cy:a[0].y,d:0}};
 return{{cx:(a[0].x+a[1].x)/2,cy:(a[0].y+a[1].y)/2,d:Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y)}}}}
v.addEventListener('pointerdown',e=>{{try{{v.setPointerCapture(e.pointerId)}}catch(_){{}};pts.set(e.pointerId,{{x:e.clientX,y:e.clientY}});prev=metrics();document.getElementById('h').style.display='none'}});
v.addEventListener('pointermove',e=>{{if(!pts.has(e.pointerId))return;pts.set(e.pointerId,{{x:e.clientX,y:e.clientY}});
 const m=metrics();if(prev){{st.x+=m.cx-prev.cx;st.y+=m.cy-prev.cy;if(m.d&&prev.d)zoomAt(m.cx,m.cy,m.d/prev.d)}}prev=m;apply()}});
['pointerup','pointercancel'].forEach(t=>v.addEventListener(t,e=>{{pts.delete(e.pointerId);prev=metrics()}}));
v.addEventListener('wheel',e=>{{e.preventDefault();zoomAt(e.clientX,e.clientY,e.deltaY<0?1.15:1/1.15)}},{{passive:false}});
v.addEventListener('dblclick',fit);
const ctr=()=>{{const r=v.getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]}};
document.getElementById('zi').onclick=()=>{{const[x,y]=ctr();zoomAt(x,y,1.4)}};
document.getElementById('zo').onclick=()=>{{const[x,y]=ctr();zoomAt(x,y,1/1.4)}};
document.getElementById('fit').onclick=fit;
function newTab(){{const h='<!doctype html>'+document.documentElement.outerHTML;
 const u=URL.createObjectURL(new Blob([h],{{type:'text/html'}}));if(!window.open(u,'_blank'))location.href=u}}
document.getElementById('nt').onclick=newTab;
document.getElementById('fs').onclick=()=>{{const d=document,el=d.documentElement;
 if(d.fullscreenElement||d.webkitFullscreenElement){{(d.exitFullscreen||d.webkitExitFullscreen).call(d);return}}
 const rq=el.requestFullscreen||el.webkitRequestFullscreen;
 if(!rq){{newTab();return}}
 try{{const r=rq.call(el);if(r&&r.catch)r.catch(newTab)}}catch(_){{newTab()}}}};
['fullscreenchange','webkitfullscreenchange'].forEach(t=>document.addEventListener(t,()=>setTimeout(fit,60)));
addEventListener('resize',fit);fit();
}})();
</script></body></html>"""


def render(c):
    """c: namespace from app.py with session state, helpers and computed flow state."""
    ss = c.ss
    page = ss.page if ss.page in MPAGES else "home"
    ss.page = page
    st.markdown(CSS, unsafe_allow_html=True)
    if page == "flow":
        st.markdown("<style>.block-container{padding-bottom:10.5rem!important}</style>", unsafe_allow_html=True)
    st.markdown(f'<div class="mbar"><div class="logo">A</div><div><small>Procurement agent · local demo</small>'
                f'<b>{MPAGES[page][2]}</b></div><span class="pill">SIMULATION</span></div>', unsafe_allow_html=True)

    body = st.container(key="mpage")
    with body:
        {"home": _home, "flow": _flow, "diag": _diag, "board": _board, "more": _more}[page](c)

    with st.container(horizontal=True, key="bnav"):
        for k, (label, icon, _t) in MPAGES.items():
            st.button(label, key=f"bn_{k}", icon=icon, on_click=c.go, args=(k,), width="stretch",
                      type="primary" if page == k else "secondary")

    if page == "flow" and ss.playing:
        if c.at_gate or c.at_end:
            ss.playing = False
            st.rerun()
        time.sleep(ss.get("speed_m", 1.5))
        ss.idx += 1
        st.rerun()


# ---------------------------------------------------------------- home
def _home(c):
    ss, fe = c.ss, c.fe
    st.markdown('<div class="eyebrow">Procurement / Agent</div><h1 class="mh">Explore the indirect procurement agent</h1>'
                '<div class="lede">One dedicated agent plans a request, calls typed tools through a gateway with policy checks '
                'and reads simulated systems. People approve; nothing is posted.</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="mcard"><div class="eyebrow">Sample request</div><div class="d">“{fe.SAMPLE_REQUEST}”</div></div>',
                unsafe_allow_html=True)
    c.scenario_row_mobile()
    st.markdown('<div class="eyebrow" style="margin:6px 0">Quick start</div>', unsafe_allow_html=True)
    with st.container(key="mchips"):
        for i, name in enumerate(c.SCN):
            st.button(name, key=f"mchip{i}", on_click=c.run_flow, args=(i,), width="stretch", icon=":material/play_arrow:")
    st.markdown('<div class="eyebrow" style="margin:12px 0 4px">How it works</div>'
                '<div class="tl">'
                '<div class="s" data-n="1"><b>You ask</b><i>Plain request</i><span>Describe what you need and the cost centre. '
                'Identity travels with every call.</span></div>'
                '<div class="s" data-n="2"><b>Agent runtime</b><i>One agent · plans and calls</i><span>Classifies, checks contract and '
                'budget, drafts the RFQ, explains the ranking.</span></div>'
                '<div class="s" data-n="3"><b>Tools and policy</b><i>Gateway · policy · typed tools</i><span>Every call is authorised. '
                'Rules and scoring are deterministic; people approve.</span></div>'
                '<div class="s" data-n="4"><b>Systems of record</b><i>SAP · non-SAP · data</i><span>Simulated layers answer. '
                'Orders and approvals stay in the system of record.</span></div></div>', unsafe_allow_html=True)
    a, b = st.columns(2)
    a.button("Diagrams", icon=":material/account_tree:", on_click=c.go, args=("diag",), width="stretch")
    b.button("Alignment board", icon=":material/fact_check:", on_click=c.go, args=("board",), width="stretch")


# ---------------------------------------------------------------- flow player
def _flow(c):
    ss, fe, steps, cur = c.ss, c.fe, c.steps, c.cur
    phases = fe.PHASES
    seen = {s["phase"] for s in steps[: ss.idx + 1]}
    bars = "".join(f'<i class="{"on" if p == cur["phase"] else "done" if p in seen else ""}"></i>' for p in phases)
    labels = "".join(f'<span>{"<b>" + p + "</b>" if p == cur["phase"] else p}</span>' for p in phases)
    st.markdown(f'<div class="prog">{bars}</div><div class="plabels">{labels}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="small">Step {ss.idx + 1} of {len(steps)}{" · branch pending" if c.at_gate else ""}'
                f' · {c.SCN[ss.scn]}</div>', unsafe_allow_html=True)

    done = steps[: ss.idx + 1]
    col = CONTROL_COLOUR.get(cur["control"], "#5a6670")
    frm, to = fe.label(cur["frm"], c.vendor).replace("\n", " "), fe.label(cur["to"], c.vendor).replace("\n", " ")
    st.markdown(f'<div class="mcard{" deny" if cur["deny"] else ""}"><span class="tag" style="color:{col}">{cur["control"]}</span>'
                f'<span class="small">{frm} → {to}</span><h4>{cur["title"]}</h4><div class="d">{cur["detail"]}</div>'
                f'<div class="small" style="margin-top:8px">{fe.CONTROL_HELP[cur["control"]]}</div></div>', unsafe_allow_html=True)
    if cur["end"]:
        (st.error if cur["deny"] else st.success)(cur["end"])
    if c.at_gate:
        who = "category buyer" if cur["gate"] == "rfq" else "cost-centre owner"
        st.warning(f"Waiting for the {who}. Approve or reject below.")

    tok = sum(s["tokens"] for s in done)
    cost = sum(fe.step_cost(s) for s in done)
    mix = pd.Series([s["control"] for s in done]).value_counts()
    st.markdown(f'<div class="kpis"><div><b>{tok:,}</b>tokens</div><div><b>${cost:.3f}</b>cost</div>'
                f'<div><b>{int(mix.get("Human", 0))}</b>human</div><div><b>{int(mix.get("Deterministic", 0))}</b>rules</div></div>',
                unsafe_allow_html=True)

    with st.expander("Principal and policy"):
        st.markdown(f"**Acting principal:** {cur['principal'] or 'unchanged'}  \n"
                    f"**Policy decision:** {cur['policy'] or 'none at this step'}")
    if cur["data"]:
        with st.expander("Data passed at this step"):
            st.json(cur["data"])
    if cur["decisions"]:
        with st.expander("Decisions this step depends on"):
            dmap = {d["id"]: d for d in ss.board["decisions"]}
            for did in cur["decisions"]:
                d = dmap.get(did)
                if d:
                    st.markdown(f"- `{did}` {d['decision']} — **{d['status']}**")
    if any(s["title"].startswith("Score quotes") for s in done):
        with st.expander("Deterministic quote scoring", expanded=True):
            st.caption("Calculated in code; the model only explains the result.")
            st.dataframe(pd.DataFrame(fe.score_quotes()), hide_index=True, width="stretch")
    with st.expander("Flow graph"):
        st.graphviz_chart(fe.to_dot(steps, ss.idx, vendor=c.vendor, dark=c.dark))
    with st.expander(f"Execution trace ({len(done)})"):
        rows = "".join(
            f'<div class="row"><span class="n">{k + 1}</span><span><b>{s["title"]}</b><br><span class="small">{s["phase"]} · '
            f'<span style="color:{CONTROL_COLOUR.get(s["control"], "#5a6670")}">{s["control"]}</span>'
            f'{" · " + s["policy"] if s["policy"] else ""}</span></span></div>' for k, s in enumerate(done))
        st.markdown(rows, unsafe_allow_html=True)
    with st.expander("Scenario and speed"):
        c.scenario_row_mobile(run_label="Restart")
        st.select_slider("Seconds per step (Play)", options=[0.5, 1.0, 1.5, 2.0, 3.0], value=1.5, key="speed_m")

    # thumb-reach action bar
    with st.container(horizontal=True, key="actionbar"):
        if c.at_gate:
            if st.button("Reject", icon=":material/close:", width="stretch", key="m_rej"):
                ss.approvals = {**ss.approvals, cur["gate"]: "rejected"}
                ss.idx += 1
                st.rerun()
            if st.button("Approve", icon=":material/check:", type="primary", width="stretch", key="m_app"):
                ss.approvals = {**ss.approvals, cur["gate"]: "approved"}
                ss.idx += 1
                st.rerun()
        else:
            if st.button("Back", icon=":material/arrow_back:", width="stretch", disabled=ss.idx == 0, key="m_back"):
                ss.idx -= 1
                ss.playing = False
                st.rerun()
            if c.at_end:
                if st.button("Restart", icon=":material/replay:", type="primary", width="stretch", key="m_restart"):
                    ss.idx, ss.approvals, ss.playing = 0, {}, False
                    st.rerun()
            else:
                if st.button("Next", icon=":material/arrow_forward:", type="primary", width="stretch", key="m_next"):
                    ss.idx += 1
                    ss.playing = False
                    st.rerun()
                if st.button("Pause" if ss.playing else "Play", icon=":material/pause:" if ss.playing else ":material/play_arrow:",
                             width="stretch", key="m_play"):
                    ss.playing = not ss.playing
                    st.rerun()


# ---------------------------------------------------------------- diagrams
def _split_md(text):
    parts, cur, head = [], [], None
    for ln in text.splitlines():
        if ln.startswith("### "):
            if head or cur:
                parts.append((head, "\n".join(cur)))
            head, cur = ln[4:], []
        elif ln.startswith("## "):
            continue
        else:
            cur.append(ln)
    parts.append((head, "\n".join(cur)))
    return parts


def _diag(c):
    td, bd = c.td, c.bd
    choice = st.segmented_control("Diagram", ["Block", "Owners", "Instances", "Topology", "Deploy"], default="Block", key="m_diag",
                                  label_visibility="collapsed", width="stretch") or "Block"
    if choice == "Block":
        svg = bd.block_svg(vendor=c.vendor, dark=c.dark)
        fname = "block_architecture.svg"
    elif choice == "Owners":
        svg = allocation_diagram.allocation_svg(vendor=c.vendor, dark=c.dark)
        fname = "ownership.svg"
    elif choice == "Instances":
        svg = instances_diagram.instances_svg(vendor=c.vendor, dark=c.dark)
        fname = "instances.svg"
    elif choice == "Topology":
        svg = td.topology_svg(vendor=c.vendor, dark=c.dark)
        fname = "reference_topology.svg"
    else:
        svg = td.deployment_svg(vendor=c.vendor, dark=c.dark)
        fname = "deployment_model.svg"
    st.caption("Drag to pan, pinch to zoom, double-tap to fit. ⛶ is full screen, ↗ opens in a new tab.")
    viewer.show(svg, c.dark, 520, key="mv_" + choice)  # generated by this app only
    st.download_button("Download SVG", svg, fname, "image/svg+xml", width="stretch", icon=":material/download:")

    if choice == "Instances":
        if not c.vendor:
            st.info("Product names are hidden. Show them to see AWS, Portkey, Databricks and the rest.")
            st.button("Show product names", key="show_vendor_m", on_click=c.show_vendor, width="stretch")
        st.markdown('<div class="eyebrow" style="margin:10px 0 2px">Separate instance or shared, product by product</div>',
                    unsafe_allow_html=True)
        st.markdown(instances_diagram.product_cards_html(c.vendor), unsafe_allow_html=True)
    elif choice == "Block":
        st.markdown('<div class="eyebrow" style="margin:10px 0 4px">Open decisions on the diagram</div>', unsafe_allow_html=True)
        st.markdown("".join(f'<div class="row"><span class="n"><b>{k}</b></span><span>{v}</span></div>'
                            for k, v in bd.OPEN.items()), unsafe_allow_html=True)
    elif choice == "Topology":
        st.caption("Proposed design for evaluation; not an approved or tenant-verified architecture.")
        st.markdown('<div class="eyebrow" style="margin:10px 0 4px">Worked example (sample values)</div>', unsafe_allow_html=True)
        st.markdown('<div class="tl">' + "".join(
            f'<div class="s" data-n="{i + 1}"><b>{h}</b><span>{b}</span></div>' for i, (h, b) in enumerate(td.EXAMPLE)) + "</div>",
            unsafe_allow_html=True)
    elif choice == "Owners":
        st.caption("Dedicated = one per agent. Shared = one per account, each agent gets a slice. Existing = already there. "
                   "The Instances view lists the same split product by product.")
    else:
        opts = Path(__file__).with_name("DEPLOYMENT_OPTIONS.md")
        if opts.exists():
            text = opts.read_text(encoding="utf-8")
            for head, body in _split_md(text):
                if head:
                    with st.expander(head, expanded=head.startswith("Recommendation")):
                        st.markdown(body)
                elif body.strip():
                    st.caption(body.strip().strip("*"))


# ---------------------------------------------------------------- boards (cards, not grids)
def _board(c):
    ss = c.ss
    which = st.segmented_control("Board", ["Decisions", "Layers"], default="Decisions", key="m_board",
                                 label_visibility="collapsed", width="stretch") or "Decisions"
    items = ss.board["decisions"] if which == "Decisions" else ss.board["layers"]
    stat_opts = c.DEC_STATUS if which == "Decisions" else c.LAYER_STATUS
    cnt = pd.Series([i["status"] for i in items]).value_counts()
    st.markdown('<div class="kpis">' + "".join(f'<div><b>{int(cnt.get(s, 0))}</b>{s}</div>' for s in stat_opts) + "</div>",
                unsafe_allow_html=True)
    icon = {"Open": "⚪", "Proposed": "🔵", "Agreed": "🟢", "Deferred": "🟡",
            "Not discussed": "⚪", "Aligned": "🟢", "Needs validation": "🟡", "Gap": "🔴"}
    pre = "md" if which == "Decisions" else "ml"
    for n, it in enumerate(items):
        key = f"m_{pre}_{n}"
        title = (f"{it['id']} · {it['decision']}" if which == "Decisions" else f"{it['layer']} · {it['component']}")
        title = title if len(title) <= 64 else title[:61] + "…"
        with st.expander(f"{icon.get(it['status'], '⚪')} {title}"):
            if which == "Decisions":
                st.markdown(f"**{it['priority']}** · {it['decision']}")
                st.markdown(f"*Options:* {it['options']}")
                st.markdown(f"*Recommendation:* {it['recommendation']}")
            else:
                st.markdown(f"**{it['component']}**  \n{it['responsibility']}")
            it["status"] = st.selectbox("Status", stat_opts, index=stat_opts.index(it["status"]) if it["status"] in stat_opts else 0,
                                        key=f"{key}_s")
            if which == "Decisions":
                it["owner"] = st.text_input("Owner role", value=it.get("owner", ""), key=f"{key}_o")
            it["notes"] = st.text_area("Notes", value=it.get("notes", ""), key=f"{key}_n", height=90)
    st.divider()
    a, b = st.columns(2)
    if a.button("Save", type="primary", width="stretch", icon=":material/save:"):
        c.save_board(ss.board)
        st.success(f"Saved {ss.board['updated']}")
    if b.button("Reload", width="stretch", icon=":material/refresh:"):
        ss.board = c.load_board()
        for k in [k for k in ss.keys() if str(k).startswith(("m_md_", "m_ml_"))]:
            del ss[k]
        st.rerun()
    a, b = st.columns(2)
    a.download_button("JSON", json.dumps(ss.board, indent=2), "alignment_board.json", "application/json", width="stretch",
                      icon=":material/download:")
    b.download_button("Summary", c.board_markdown(ss.board), "alignment_summary.md", "text/markdown", width="stretch",
                      icon=":material/download:")
    st.caption(f"Last saved: {ss.board.get('updated') or 'never'}. On a hosted app, saved state is temporary and shared; "
               "download the JSON to keep it.")


# ---------------------------------------------------------------- more
def _more(c):
    ss = c.ss
    st.markdown('<div class="eyebrow" style="margin-bottom:4px">Display</div>', unsafe_allow_html=True)
    ss["m_labels"], ss["m_diagrams"] = ss.labels_val, ss.diagrams_val  # source of truth; no separate default
    st.selectbox("Labels", c.LABELS, key="m_labels", on_change=c.sync_labels, args=("m_labels",))
    st.selectbox("Diagrams", c.DIAGRAMS, key="m_diagrams", on_change=c.sync_diagrams, args=("m_diagrams",))
    st.markdown('<div class="eyebrow" style="margin:10px 0 4px">View</div>', unsafe_allow_html=True)
    st.button("Switch to desktop view", icon=":material/desktop_windows:", on_click=c.set_view, args=("desktop",), width="stretch")
    with st.expander("Architecture review"):
        review = Path(__file__).with_name("REVIEW.md")
        st.markdown(review.read_text(encoding="utf-8") if review.exists() else "REVIEW.md not found.")
    with st.expander("About this demo"):
        st.markdown("Simulation only: no cloud, API-management, ERP or data-platform system is called. Sample data. "
                    "Proposed design for evaluation, not an approved or tenant-verified architecture.")
        st.markdown("Tip: use your browser menu, **Add to Home Screen**, to open it full screen like an app.")
