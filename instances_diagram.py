"""Separate instance vs shared, product by product. Data comes from scopes.PRODUCTS (single source of truth).

Proposed design for evaluation; not an approved or tenant-verified architecture. Vendor-behaviour statements must be
verified against current vendor documentation. Generic names by default; vendor=True shows product names.
"""
from html import escape
from textwrap import wrap

import scopes

W = 1740
X = {"prod": 30, "model": 400, "env": 640, "agent": 940, "note": 1330}
CW = {"prod": 350, "model": 220, "env": 280, "agent": 370, "note": 380}
SCOPE_OF = {"separate": "agent", "slice": "shared", "existing": "existing"}


def _names(p, vendor):
    fam, model, generic, product, env, agent, note = p
    return (product, generic) if vendor else (generic, "")


def instances_svg(vendor=False, dark=False):
    D = scopes.DARK if dark else scopes.LIGHT
    bg, ink, mut, card, red, line = (("#0d1117", "#e8edf2", "#b0bac4", "#161b22", "#ff8a80", "#3a444e") if dark
                                     else ("#f1f4f7", "#14202e", "#46505a", "#ffffff", "#b3261e", "#c9d0d6"))
    o = []

    def text(x, y, s, size=13, weight=400, fill=ink, anchor="start"):
        o.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
                 f'text-anchor="{anchor}">{escape(s, quote=False)}</text>')

    text(30, 44, "Separate instance or shared? · product by product", 28, 700)
    text(30, 72, "For one agent, per environment. Separate = this agent gets its own copy. Shared + own slice = one instance per "
                 "environment, each agent gets its own configured slice. Existing = already there; the agent consumes it.",
         15, 400, mut)
    text(30, 98, "PROPOSED DESIGN FOR EVALUATION · VERIFY PRODUCT BEHAVIOUR AGAINST VENDOR DOCUMENTATION · "
                 "NOT AN APPROVED ARCHITECTURE", 14, 700, red)

    # summary strip
    cnt = scopes.product_counts()
    x = 30
    for m in ("separate", "slice", "existing"):
        fill, stroke, accent, sw, dash = D[SCOPE_OF[m]]
        o.append(f'<rect x="{x}" y="118" width="540" height="58" rx="10" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="{max(sw, 2)}"/>')
        text(x + 16, 146, f"{cnt[m]}  {scopes.MODEL_LABEL[m]}", 20, 700, accent)
        text(x + 16, 166, scopes.MODEL_RULE[m], 12.5, 400, mut)
        x += 570

    # column headers
    y = 196
    for key, title in (("prod", "Product"), ("model", "Instance model"), ("env", "Per environment"),
                       ("agent", "Dedicated to each agent"), ("note", "Why / note")):
        text(X[key], y, title.upper(), 11.5, 700, mut)
    y += 10
    o.append(f'<line x1="30" y1="{y}" x2="{W - 30}" y2="{y}" stroke="{line}" stroke-width="1.5"/>')
    y += 8

    fam_seen = None
    for p in scopes.PRODUCTS:
        fam, model, generic, product, env, agent, note = p
        if fam != fam_seen:
            fam_seen = fam
            y += 6
            text(30, y + 18, scopes.FAMILY_LABEL[fam][0 if vendor else 1].upper(), 13, 700, mut)
            y += 28
        name, sub = _names(p, vendor)
        nl, el, al, tl = wrap(name, 34), wrap(env, 30), wrap(agent, 40), wrap(note, 42)
        h = max(len(nl) + (1 if sub else 0), len(el), len(al), len(tl), 2) * 16 + 14
        fill, stroke, accent, sw, dash = D[SCOPE_OF[model]]
        o.append(f'<rect x="30" y="{y}" width="{W - 60}" height="{h}" rx="8" fill="{card}" stroke="{line}" stroke-width="1"/>')
        for i, ln in enumerate(nl):
            text(X["prod"] + 10, y + 21 + 16 * i, ln, 14.5, 700)
        if sub:
            text(X["prod"] + 10, y + 21 + 16 * len(nl), sub, 12, 400, mut)
        cy = y + 9
        da = f' stroke-dasharray="{dash}"' if dash else ""
        o.append(f'<rect x="{X["model"]}" y="{cy}" width="{CW["model"]}" height="30" rx="15" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="{sw}"{da}/>')
        if model == "slice":  # the blue pill = this agent's own slice inside a shared instance
            o.append(f'<rect x="{X["model"] + CW["model"] - 56}" y="{cy + 6}" width="44" height="18" rx="9" '
                     f'fill="{D["agent"][0]}" stroke="{D["agent"][1]}" stroke-width="1.8"/>')
            text(X["model"] + CW["model"] - 34, cy + 19, "slice", 11, 700, D["agent"][2], "middle")
            text(X["model"] + 12, cy + 20, "SHARED", 12.5, 700, accent)
        else:
            text(X["model"] + 12, cy + 20, scopes.MODEL_LABEL[model], 12.5, 700, accent)
        for i, ln in enumerate(el):
            text(X["env"], y + 21 + 16 * i, ln, 12.5, 400, ink)
        for i, ln in enumerate(al):
            text(X["agent"], y + 21 + 16 * i, ln, 12.5, 600, accent)
        for i, ln in enumerate(tl):
            text(X["note"], y + 21 + 16 * i, ln, 12, 400, mut)
        y += h + 6

    y += 10
    o.append(f'<rect x="30" y="{y}" width="{W - 60}" height="66" rx="10" fill="{card}" stroke="{mut}" stroke-width="1.2"/>')
    text(48, y + 26, "How to read it", 15, 700)
    text(48, y + 50, "A second agent costs: new copies of the SEPARATE products; one new slice (key, budget, consumer app, policy set, "
                     "project) in each SHARED product; nothing in the EXISTING systems except the credentials the agent needs. "
                     "Open choices are on the Decision board (D12, D13).", 12.5, 400, mut)
    h = y + 66 + 24
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" style="width:100%;height:auto" role="img" '
            f'aria-label="Separate instance or shared, by product" font-family="Segoe UI, Helvetica, Arial, sans-serif">'
            f'<title>Separate instance or shared, by product</title><rect width="{W}" height="{h}" fill="{bg}"/>')
    return head + "".join(o) + "</svg>"


def product_cards_html(vendor=False):
    """Compact cards for phones. Same data as the SVG."""
    sty = {"separate": ("#d6e4ff", "#1747b5", 2.5), "slice": ("#d3f0e0", "#0b6e45", 1.5), "existing": ("#e9ecef", "#5d6872", 1.5)}
    out, fam_seen = [], None
    for p in scopes.PRODUCTS:
        fam, model, generic, product, env, agent, note = p
        if fam != fam_seen:
            fam_seen = fam
            out.append(f'<div class="eyebrow" style="margin:12px 0 4px">'
                       f'{escape(scopes.FAMILY_LABEL[fam][0 if vendor else 1])}</div>')
        name, sub = _names(p, vendor)
        fill, stroke, w = sty[model]
        label = "SHARED + OWN SLICE" if model == "slice" else scopes.MODEL_LABEL[model]
        out.append(
            f'<div class="mcard" style="border:{w}px solid {stroke};background:{fill}"><b style="font-size:15px">{escape(name)}</b>'
            f'{"<div class=small>" + escape(sub) + "</div>" if sub else ""}'
            f'<div style="margin:6px 0"><span class="tag" style="color:{stroke}">{label}</span></div>'
            f'<div class="small"><b>Per environment:</b> {escape(env)}</div>'
            f'<div class="small"><b>Dedicated to each agent:</b> {escape(agent)}</div>'
            f'<div class="small" style="margin-top:4px">{escape(note)}</div></div>')
    return "".join(out)
