"""Who owns what: dedicated per agent vs shared platform (with per-agent slice) vs existing systems.

Data comes from scopes.py so the diagrams and this view cannot drift apart.
Proposed design for evaluation; not an approved or tenant-verified architecture.
"""
from html import escape
from textwrap import wrap

import scopes

W = 1740
LX = {"agent": 30, "shared": 590, "existing": 1330}
LW = {"agent": 530, "shared": 700, "existing": 380}


def allocation_svg(vendor=False, dark=False):
    D = scopes.DARK if dark else scopes.LIGHT
    bg, ink, mut, card, red = (("#0d1117", "#e8edf2", "#b0bac4", "#161b22", "#ff8a80") if dark
                               else ("#f1f4f7", "#14202e", "#46505a", "#ffffff", "#b3261e"))
    o = []

    def text(x, y, s, size=13, weight=400, fill=ink, anchor="start"):
        o.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
                 f'text-anchor="{anchor}">{escape(s, quote=False)}</text>')

    text(30, 44, "Who owns what · dedicated to the agent, shared platform, existing systems", 28, 700)
    text(30, 72, "Dedicated = one per agent, built and deployed with it. Shared = built once per account; each agent only gets a "
                 "configured slice. Existing = already there; the agent only calls it.", 15, 400, mut)
    text(30, 98, "PROPOSED DESIGN FOR EVALUATION · NOT AN APPROVED OR TENANT-VERIFIED ARCHITECTURE", 14, 700, red)

    ytop = 125
    ends = {}
    for sc in ("agent", "shared", "existing"):
        fill, stroke, accent, sw, dash = D[sc]
        x, w = LX[sc], LW[sc]
        n = {"agent": len(scopes.DEDICATED), "shared": len(scopes.SHARED), "existing": len(scopes.EXISTING)}[sc]
        o.append(f'<rect x="{x}" y="{ytop}" width="{w}" height="46" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="{max(sw, 2)}"/>')
        text(x + 14, ytop + 20, f"{scopes.LABEL[sc]} · {n} components", 15, 700, accent)
        text(x + 14, ytop + 37, scopes.RULE[sc], 11.5, 400, mut)
        y = ytop + 58
        if sc == "agent":
            for name, vend, what in scopes.DEDICATED:
                lines = wrap(what, 78)
                h = 40 + 15 * len(lines)
                o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
                text(x + 12, y + 22, vend if vendor else name, 14.5, 700)
                for i, ln in enumerate(lines):
                    text(x + 12, y + 40 + 15 * i, ln, 12, 400, mut)
                y += h + 10
        elif sc == "shared":
            for name, vend, slc, role in scopes.SHARED:
                sl = wrap("This agent gets: " + slc, 92)
                h = 52 + 15 * len(sl)
                o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
                text(x + 12, y + 22, vend if vendor else name, 14.5, 700)
                text(x + w - 12, y + 22, "same for every agent: " + role, 11.5, 400, mut, "end")
                o.append(f'<rect x="{x + 8}" y="{y + 32}" width="{w - 16}" height="{h - 40}" rx="5" fill="{card}" fill-opacity="0.78"/>')
                for i, ln in enumerate(sl):
                    text(x + 16, y + 49 + 15 * i, ln, 12.2, 600 if i == 0 else 500, accent)
                y += h + 10
        else:
            for name, vend in scopes.EXISTING:
                o.append(f'<rect x="{x}" y="{y}" width="{w}" height="40" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
                text(x + 12, y + 25, vend if vendor else name, 14, 600)
                y += 50
        ends[sc] = y

    ybot = max(ends.values()) + 6
    o.append(f'<rect x="30" y="{ybot}" width="1680" height="86" rx="10" fill="{card}" stroke="{mut}" stroke-width="1.2"/>')
    text(48, ybot + 28, "What adding a second agent costs", 15, 700)
    text(48, ybot + 52, f"New: the {len(scopes.DEDICATED)} dedicated components (own runtime, graph, tools, memory, role, identity, policy set, evaluation set).  "
                        f"Configured, not built: a slice in each of the {len(scopes.SHARED)} shared services.  "
                        f"Unchanged: the {len(scopes.EXISTING)} existing systems.", 13, 400, mut)
    text(48, ybot + 72, "Open decision: memory and the policy set are treated as dedicated here; both could instead be a shared service with an agent-scoped namespace; confirm before build.",
         12, 400, mut)
    h = ybot + 86 + 24
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" style="width:100%;height:auto" role="img" '
            f'aria-label="Ownership of components: dedicated, shared, existing" font-family="Segoe UI, Helvetica, Arial, sans-serif">'
            f'<title>Who owns what</title><rect width="{W}" height="{h}" fill="{bg}"/>')
    return head + "".join(o) + "</svg>"
