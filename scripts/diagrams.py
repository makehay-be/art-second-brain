#!/usr/bin/env python3
"""diagrams — generates the two non-ArchiMate diagrams of the README.

    diagrams.py   writes docs/img/integration-levels.svg and docs/img/config-precedence.svg

The ArchiMate views (module-graph, skill-runtime) come from the archimate-kit
plugin; see the `_provenance` key in their JSON spec. Never edit an SVG by hand.
"""
from __future__ import annotations

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "docs" / "img"
FONT = "font-family='-apple-system, Segoe UI, Helvetica, Arial, sans-serif'"
INK, MUTED, LINE = "#2b2b2b", "#6b6b6b", "#9a9a9a"
LEVEL_FILL = ["#f3f3f1", "#e6f4f7", "#c9eef5", "#b5ffff", "#d8f0c8"]  # 0 manual … 4 server


def text(x, y, s, size=13, weight="normal", fill=INK, anchor="start"):
    return f"<text x='{x}' y='{y}' {FONT} font-size='{size}' font-weight='{weight}' fill='{fill}' text-anchor='{anchor}'>{escape(s)}</text>"


def box(x, y, w, h, fill, stroke=LINE, dash=False, rx=6):
    d = " stroke-dasharray='5 4'" if dash else ""
    return f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{rx}' fill='{fill}' stroke='{stroke}'{d}/>"


def arrow_defs():
    return ("<defs><marker id='a' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='8' markerHeight='8' orient='auto'>"
            f"<path d='M0,0 L10,5 L0,10 z' fill='{MUTED}'/></marker></defs>")


def svg(w, h, body, title):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'>"
            f"<title>{escape(title)}</title>{arrow_defs()}"
            f"<rect width='{w}' height='{h}' rx='10' fill='#fbfbfa' stroke='#e2e2e2'/>"
            + text(24, 34, title, 17, "600") + "".join(body) + "</svg>\n")


def integration_levels() -> str:
    levels = ["0 · manual", "1 · file-drop", "2 · connector, read", "3 · connector, write", "4 · server push"]
    rows = [
        ("Meetings", ["paste minutes", "drop transcript or PDF", "meeting-notes MCP", "—", "webhook on new recording"]),
        ("Azure DevOps", ["paste items", "CSV query export", "MCP server, read-only", "guarded write + audit", "—"]),
        ("Confluence", ["paste page text", "HTML or PDF export", "read script or MCP", "preview, apply, revert", "—"]),
        ("Calendar", ["type meetings", ".ics drop", "calendar read", "focus-block writer", "—"]),
    ]
    x0, y0, lw, cw, ch, gap = 24, 64, 150, 190, 52, 8
    body = []
    for i, lv in enumerate(levels):
        x = x0 + lw + i * (cw + gap)
        body.append(box(x, y0, cw, 34, LEVEL_FILL[i]))
        body.append(text(x + cw / 2, y0 + 22, lv, 13, "600", anchor="middle"))
    for r, (name, cells) in enumerate(rows):
        y = y0 + 46 + r * (ch + gap)
        body.append(text(x0, y + ch / 2 + 5, name, 14, "600"))
        for i, c in enumerate(cells):
            x = x0 + lw + i * (cw + gap)
            empty = c == "—"
            body.append(box(x, y, cw, ch, "#ffffff" if empty else LEVEL_FILL[i], dash=empty))
            body.append(text(x + cw / 2, y + ch / 2 + 5, "not applicable" if empty else c, 12,
                             fill=MUTED if empty else INK, anchor="middle"))
    yb = y0 + 46 + len(rows) * (ch + gap) + 18
    xr, xl = x0 + lw + 4 * (cw + gap) + cw - 10, x0 + lw + 10
    body.append(f"<line x1='{xr}' y1='{yb}' x2='{xl}' y2='{yb}' stroke='{MUTED}' stroke-width='1.5' marker-end='url(#a)'/>")
    body.append(text((xl + xr) / 2, yb + 22, "← a skill steps down one level, with a one-line notice, when the configured level is not reachable",
                     12, fill=MUTED, anchor="middle"))
    body.append(text((xl + xr) / 2, yb + 42, "Level 0 always works: no integration ever needs a connector. Level 4 needs the server module.",
                     12, fill=MUTED, anchor="middle"))
    w = x0 + lw + 5 * (cw + gap) + 16
    return svg(w, yb + 62, body, "Integration levels: the same ladder for every integration")


def config_precedence() -> str:
    layers = [
        ("Vault CLAUDE.md", "your own instructions for Claude in this vault", "#fff7c2"),
        ("Kit-Config.md", "roles, modules, levels, folder names, field and value names", "#b5ffff"),
        ("Conventions.md", "frontmatter fields, value lists, naming, flow from inbox to home", "#c9eef5"),
        ("Plugin defaults", "templates, hubs and rules shipped with the plugins", "#f3f3f1"),
    ]
    x0, y0, w, h, gap = 24, 70, 440, 58, 14
    body = []
    for i, (name, desc, fill) in enumerate(layers):
        y = y0 + i * (h + gap)
        body.append(box(x0, y, w, h, fill))
        body.append(text(x0 + 16, y + 24, name, 14, "600"))
        body.append(text(x0 + 16, y + 44, desc, 12, fill=MUTED))
        if i:
            body.append(f"<line x1='{x0 + w / 2}' y1='{y}' x2='{x0 + w / 2}' y2='{y - gap + 2}' stroke='{MUTED}' "
                        "stroke-width='1.5' marker-end='url(#a)'/>")
    body.append(text(x0 + w + 14, y0 + 2 * (h + gap) - gap / 2 + 4, "↑ wins over", 12, fill=MUTED))
    # field mapping example
    mx, my = x0 + w + 110, y0
    body.append(text(mx, my + 14, "Field and value mapping in Kit-Config.md", 14, "600"))
    pairs = [("role", "rol"), ("shared", "gedeeld"), ("architect", "architect"), ("active", "active")]
    body.append(text(mx, my + 44, "logical name (skills)", 12, fill=MUTED))
    body.append(text(mx + 250, my + 44, "name in your vault", 12, fill=MUTED))
    for i, (a, b) in enumerate(pairs):
        y = my + 58 + i * 42
        body.append(box(mx, y, 160, 30, "#ffffff"))
        body.append(text(mx + 80, y + 20, a, 13, anchor="middle"))
        body.append(f"<line x1='{mx + 164}' y1='{y + 15}' x2='{mx + 246}' y2='{y + 15}' stroke='{MUTED}' "
                    "stroke-width='1.5' marker-end='url(#a)'/>")
        body.append(box(mx + 250, y, 160, 30, "#b5ffff"))
        body.append(text(mx + 330, y + 20, b, 13, anchor="middle"))
    body.append(text(mx, my + 58 + 4 * 42 + 12, "An existing vault keeps its own names; nothing is renamed.", 12, fill=MUTED))
    return svg(mx + 430, y0 + 4 * (h + gap) + 20, body, "Which configuration wins")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "integration-levels.svg").write_text(integration_levels(), encoding="utf-8")
    (OUT / "config-precedence.svg").write_text(config_precedence(), encoding="utf-8")
    print("diagrams: integration-levels.svg, config-precedence.svg written")


if __name__ == "__main__":
    main()
