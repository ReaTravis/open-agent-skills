#!/usr/bin/env python3
"""Render a technical diagram (flow, state machine, loop) from design tokens.

Reads a CSS variables file or a JSON token file, lays nodes out on a grid,
routes orthogonal edges, runs a self-critique pass, and writes an SVG plus a
PNG drawn with Pillow. The PNG path needs only Pillow, so it works without an
SVG rasterizer.

    python render_diagram.py --tokens ../examples/tokens.css --out out/

Optional: --spec my-diagram.json to render your own nodes and edges.
Exit code 1 with --strict when the critique pass finds problems.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- example spec

DEFAULT_SPEC = {
    "title": "Agent work loop",
    "subtitle": "One pass of plan, act, observe, check. A person can answer from the approval step.",
    "nodes": [
        {"id": "plan", "col": 0, "row": 0, "label": "Plan", "sub": "pick the next step"},
        {"id": "act", "col": 1, "row": 0, "label": "Act", "sub": "call a tool", "kind": "accent"},
        {"id": "observe", "col": 2, "row": 0, "label": "Observe", "sub": "read the result"},
        {"id": "check", "col": 3, "row": 0, "label": "Check", "sub": "goal met?", "kind": "accent"},
        {"id": "done", "col": 4, "row": 0, "label": "Done", "sub": "show evidence", "kind": "ok"},
        {"id": "ask", "col": 2, "row": 1, "label": "Ask a person", "sub": "approval needed", "kind": "human"},
        {"id": "failed", "col": 3, "row": 1, "label": "Stopped", "sub": "budget used", "kind": "bad"},
    ],
    "edges": [
        {"from": "plan", "to": "act"},
        {"from": "act", "to": "observe"},
        {"from": "observe", "to": "check"},
        {"from": "check", "to": "done", "label": "yes"},
        {"from": "check", "to": "plan", "label": "not yet", "route": "top"},
        {"from": "act", "to": "ask", "label": "needs approval", "style": "dashed"},
        {"from": "ask", "to": "observe", "label": "approved", "style": "dashed"},
        {"from": "check", "to": "failed", "label": "limit"},
    ],
    "notes": [
        {"node": "ask", "text": "Say who must answer, what they are approving, and what happens if nobody does."},
        {"node": "check", "text": "Record when the last check ran and when the next one is due."},
        {"node": "failed", "text": "Keep partial output and list what was already changed."},
    ],
}

# ---------------------------------------------------------------- token reading


def parse_css(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for m in re.finditer(r"--([\w-]+)\s*:\s*([^;]+);", text):
        out[m.group(1).lower()] = m.group(2).strip()
    return out


def flatten_json(obj, prefix: str = "") -> dict[str, str]:
    out: dict[str, str] = {}
    if isinstance(obj, dict):
        leaf = obj.get("$value", obj.get("value"))
        if leaf is not None and not isinstance(leaf, (dict, list)):
            out[prefix.lower()] = str(leaf)
            return out
        for key, val in obj.items():
            if key.startswith("$"):
                continue
            name = f"{prefix}-{key}" if prefix else key
            out.update(flatten_json(val, name))
    elif isinstance(obj, (str, int, float)):
        out[prefix.lower().replace(".", "-").replace("_", "-")] = str(obj)
    return out


def load_tokens(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    raw = parse_css(text) if path.suffix.lower() == ".css" else flatten_json(json.loads(text))
    resolved = {}
    for key, val in raw.items():
        for _ in range(6):
            m = re.fullmatch(r"var\(--([\w-]+)\)", val) or re.fullmatch(r"\{([\w.-]+)\}", val)
            if not m:
                break
            ref = m.group(1).lower().replace(".", "-")
            if ref not in raw:
                break
            val = raw[ref]
        resolved[key] = val
    return resolved


def as_color(value: str) -> str | None:
    value = value.strip()
    m = re.fullmatch(r"#([0-9a-fA-F]{3,8})", value)
    if m:
        h = m.group(1)
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h[:3])
        if len(h) in (6, 8):
            return "#" + h[:6].lower()
    m = re.fullmatch(r"rgba?\(\s*(\d+)[ ,]+(\d+)[ ,]+(\d+)", value)
    if m:
        return "#%02x%02x%02x" % tuple(int(g) for g in m.groups())
    return None


ROLE_KEYS = {
    "bg": ["bg", "background", "canvas"],
    "surface": ["surface", "surface-1", "panel", "card"],
    "border": ["border", "line", "stroke", "outline"],
    "text": ["text", "fg", "foreground", "ink", "text-primary"],
    "muted": ["muted", "text-muted", "text-secondary", "fg-muted"],
    "accent": ["accent", "primary", "brand"],
    "warn": ["warn", "warning", "highlight", "orange"],
    "ok": ["success", "ok", "positive", "green"],
    "bad": ["danger", "error", "critical", "red"],
}
FALLBACK = {
    "bg": "#101319", "surface": "#181c24", "border": "#3a4150", "text": "#e8ebf0",
    "muted": "#9aa3b2", "accent": "#6aa6e0", "warn": "#e8a23a", "ok": "#5fb98a", "bad": "#e06a6a",
}


def pick(tokens: dict[str, str], names: list[str], check) -> str | None:
    for name in names:
        for key, val in tokens.items():
            if (key == name or key.endswith("-" + name)) and check(val):
                return val
    return None


def build_theme(tokens: dict[str, str]) -> dict[str, str]:
    theme = {}
    for role, names in ROLE_KEYS.items():
        val = pick(tokens, names, lambda v: as_color(v) is not None)
        theme[role] = as_color(val) if val else FALLBACK[role]
    sans = pick(tokens, ["font-sans", "font-body", "font-text", "font-family"], lambda v: bool(v))
    mono = pick(tokens, ["font-mono", "font-code", "mono"], lambda v: bool(v))
    theme["sans"] = first_family(sans) or "Helvetica"
    theme["mono"] = first_family(mono) or "Courier New"
    radius = pick(tokens, ["radius", "radius-md", "radius-sm"], lambda v: re.fullmatch(r"\d+(\.\d+)?px", v) is not None)
    theme["radius"] = radius.replace("px", "") if radius else "8"
    return theme


def first_family(value: str | None) -> str | None:
    if not value:
        return None
    return value.split(",")[0].strip().strip("'\"") or None


# ---------------------------------------------------------------- fonts

_FONT_CACHE: dict = {}
_FALLBACK_FILES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    "C:/Windows/Fonts/arial.ttf",
]
_FALLBACK_MONO = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/System/Library/Fonts/Menlo.ttc",
    "C:/Windows/Fonts/consola.ttf",
]


def font(family: str, size: float, bold: bool = False, mono: bool = False) -> ImageFont.ImageFont:
    key = (family, round(size * 4), bold, mono)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    candidates: list[str] = []
    if shutil.which("fc-match"):
        spec = family + (":bold" if bold else "")
        try:
            out = subprocess.run(["fc-match", "-f", "%{file}", spec], capture_output=True, text=True, timeout=5)
            if out.stdout.strip():
                candidates.append(out.stdout.strip())
        except (OSError, subprocess.SubprocessError):
            pass
    candidates += _FALLBACK_MONO if mono else _FALLBACK_FILES
    loaded = None
    for cand in candidates:
        try:
            loaded = ImageFont.truetype(cand, int(round(size)))
            break
        except OSError:
            continue
    if loaded is None:
        loaded = ImageFont.load_default(size=int(round(size)))
    _FONT_CACHE[key] = loaded
    return loaded


# ---------------------------------------------------------------- scene


class Scene:
    def __init__(self, width: int, height: int, theme: dict[str, str]):
        self.w, self.h, self.t = width, height, theme
        self.items: list[tuple] = []

    def rect(self, x, y, w, h, fill, stroke, sw=1.5, r=8):
        self.items.append(("rect", x, y, w, h, fill, stroke, sw, r))

    def text(self, x, y, s, size, fill, anchor="start", mono=False, bold=False):
        self.items.append(("text", x, y, s, size, fill, anchor, mono, bold))

    def line(self, pts, stroke, sw=2, dash=False):
        self.items.append(("line", pts, stroke, sw, dash))

    def arrow(self, tip, direction, fill, size=9):
        self.items.append(("arrow", tip, direction, fill, size))

    def circle(self, cx, cy, r, fill, stroke):
        self.items.append(("circle", cx, cy, r, fill, stroke))

    def text_width(self, s, size, mono=False, bold=False) -> float:
        fam = self.t["mono"] if mono else self.t["sans"]
        return font(fam, size, bold, mono).getlength(s)

    # ---- SVG
    def to_svg(self) -> str:
        sans = f"'{self.t['sans']}', system-ui, sans-serif"
        mono = f"'{self.t['mono']}', ui-monospace, monospace"
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">',
               f'<rect width="{self.w}" height="{self.h}" fill="{self.t["bg"]}"/>']
        for it in self.items:
            kind = it[0]
            if kind == "rect":
                _, x, y, w, h, fill, stroke, sw, r = it
                out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
            elif kind == "text":
                _, x, y, s, size, fill, anchor, is_mono, bold = it
                a = {"start": "start", "middle": "middle", "end": "end"}[anchor]
                s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                out.append(f'<text x="{x}" y="{y}" font-family="{mono if is_mono else sans}" font-size="{size}" '
                           f'font-weight="{700 if bold else 400}" fill="{fill}" text-anchor="{a}">{s}</text>')
            elif kind == "line":
                _, pts, stroke, sw, dash = it
                d = " ".join(f"{x},{y}" for x, y in pts)
                da = ' stroke-dasharray="6 5"' if dash else ""
                out.append(f'<polyline points="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}"{da} stroke-linejoin="round"/>')
            elif kind == "arrow":
                _, tip, d, fill, size = it
                out.append(f'<polygon points="{" ".join(f"{x},{y}" for x, y in arrow_pts(tip, d, size))}" fill="{fill}"/>')
            elif kind == "circle":
                _, cx, cy, r, fill, stroke = it
                out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
        out.append("</svg>")
        return "\n".join(out)

    # ---- PNG (Pillow)
    def to_png(self, path: Path, scale: int = 2) -> None:
        img = Image.new("RGB", (self.w * scale, self.h * scale), self.t["bg"])
        dr = ImageDraw.Draw(img)
        for it in self.items:
            kind = it[0]
            if kind == "rect":
                _, x, y, w, h, fill, stroke, sw, r = it
                dr.rounded_rectangle([x * scale, y * scale, (x + w) * scale, (y + h) * scale], radius=r * scale,
                                     fill=fill, outline=stroke, width=max(1, int(sw * scale)))
            elif kind == "text":
                _, x, y, s, size, fill, anchor, is_mono, bold = it
                f = font(self.t["mono"] if is_mono else self.t["sans"], size * scale, bold, is_mono)
                dr.text((x * scale, y * scale), s, font=f, fill=fill, anchor={"start": "ls", "middle": "ms", "end": "rs"}[anchor])
            elif kind == "line":
                _, pts, stroke, sw, dash = it
                draw_polyline(dr, [(x * scale, y * scale) for x, y in pts], stroke, max(1, int(sw * scale)), dash, scale)
            elif kind == "arrow":
                _, tip, d, fill, size = it
                dr.polygon([(x * scale, y * scale) for x, y in arrow_pts(tip, d, size)], fill=fill)
            elif kind == "circle":
                _, cx, cy, r, fill, stroke = it
                dr.ellipse([(cx - r) * scale, (cy - r) * scale, (cx + r) * scale, (cy + r) * scale], fill=fill,
                           outline=stroke, width=max(1, int(1.5 * scale)))
        img.save(path)


def arrow_pts(tip, d, size):
    x, y = tip
    dx, dy = d
    bx, by = x - dx * size, y - dy * size
    px, py = -dy * size * 0.55, dx * size * 0.55
    return [(x, y), (bx + px, by + py), (bx - px, by - py)]


def draw_polyline(dr, pts, color, width, dash, scale):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if not dash:
            dr.line([(x0, y0), (x1, y1)], fill=color, width=width)
            continue
        length = abs(x1 - x0) + abs(y1 - y0)
        if length == 0:
            continue
        ux, uy = (x1 - x0) / length, (y1 - y0) / length
        pos, on = 0.0, True
        while pos < length:
            seg = min((6 if on else 5) * scale, length - pos)
            if on:
                dr.line([(x0 + ux * pos, y0 + uy * pos), (x0 + ux * (pos + seg), y0 + uy * (pos + seg))], fill=color, width=width)
            pos += seg
            on = not on
    for (x, y) in pts[1:-1]:
        dr.ellipse([x - width / 2, y - width / 2, x + width / 2, y + width / 2], fill=color)


# ---------------------------------------------------------------- layout

NODE_W, NODE_H, GAP_X, GAP_Y, MARGIN = 150, 64, 110, 90, 48
LABEL_SIZE, SUB_SIZE, EDGE_SIZE, NOTE_SIZE = 15, 11, 12, 13


def layout(spec: dict, theme: dict) -> tuple[Scene, list[str]]:
    nodes = {n["id"]: n for n in spec["nodes"]}
    cols = max(n["col"] for n in nodes.values()) + 1
    rows = max(n["row"] for n in nodes.values()) + 1
    top_edges = [e for e in spec["edges"] if e.get("route") == "top"]
    bottom_edges = [e for e in spec["edges"] if e.get("route") == "bottom"]
    head = 62
    top_lane = 26 + 18 * len(top_edges) if top_edges else 0
    bottom_lane = 26 + 18 * len(bottom_edges) if bottom_edges else 0
    ox, oy = MARGIN, MARGIN + head + top_lane
    grid_w = cols * NODE_W + (cols - 1) * GAP_X
    grid_h = rows * NODE_H + (rows - 1) * GAP_Y
    notes = spec.get("notes", [])
    note_h = (26 + 22 * len(notes)) if notes else 0
    width = 2 * MARGIN + grid_w
    height = oy + grid_h + bottom_lane + note_h + MARGIN
    sc = Scene(width, height, theme)

    geom = {}
    for nid, n in nodes.items():
        geom[nid] = (ox + n["col"] * (NODE_W + GAP_X), oy + n["row"] * (NODE_H + GAP_Y), NODE_W, NODE_H)

    # header
    sc.text(MARGIN, MARGIN + 18, spec["title"], 22, theme["text"], bold=True)
    sc.text(MARGIN, MARGIN + 42, spec.get("subtitle", ""), 13, theme["muted"])

    kind_color = {"default": theme["border"], "accent": theme["accent"], "human": theme["warn"],
                  "ok": theme["ok"], "bad": theme["bad"]}
    radius = float(theme["radius"])
    issues: list[str] = []
    text_boxes: list[tuple[str, tuple[float, float, float, float]]] = []

    def tb(tag, x, y, s, size, anchor="start", mono=False, bold=False):
        wd = sc.text_width(s, size, mono, bold)
        x0 = x - wd / 2 if anchor == "middle" else (x - wd if anchor == "end" else x)
        text_boxes.append((tag, (x0 - 2, y - size * 0.82, x0 + wd + 2, y + size * 0.25)))

    # edges first so nodes sit on top
    segs_by_edge: dict[int, list] = {}
    lane_i = {"top": 0, "bottom": 0}
    for i, e in enumerate(spec["edges"]):
        ax, ay, aw, ah = geom[e["from"]]
        bx, by, bw, bh = geom[e["to"]]
        a, b = nodes[e["from"]], nodes[e["to"]]
        route = e.get("route")
        if route in ("top", "bottom"):
            lane_i[route] += 1
            if route == "top":
                ly = oy - 18 * lane_i[route] - 8
                pts = [(ax + aw / 2, ay), (ax + aw / 2, ly), (bx + bw / 2, ly), (bx + bw / 2, by)]
                d = (0, 1)
            else:
                ly = oy + grid_h + 18 * lane_i[route] + 8
                pts = [(ax + aw / 2, ay + ah), (ax + aw / 2, ly), (bx + bw / 2, ly), (bx + bw / 2, by + bh)]
                d = (0, -1)
        elif a["row"] == b["row"]:
            if b["col"] > a["col"]:
                pts = [(ax + aw, ay + ah / 2), (bx, by + bh / 2)]; d = (1, 0)
            else:
                pts = [(ax, ay + ah / 2), (bx + bw, by + bh / 2)]; d = (-1, 0)
        elif a["col"] == b["col"]:
            if b["row"] > a["row"]:
                pts = [(ax + aw / 2, ay + ah), (bx + bw / 2, by)]; d = (0, 1)
            else:
                pts = [(ax + aw / 2, ay), (bx + bw / 2, by + bh)]; d = (0, -1)
        else:
            sy = ay + ah if b["row"] > a["row"] else ay
            if b["col"] > a["col"]:
                pts = [(ax + aw / 2, sy), (ax + aw / 2, by + bh / 2), (bx, by + bh / 2)]; d = (1, 0)
            else:
                pts = [(ax + aw / 2, sy), (ax + aw / 2, by + bh / 2), (bx + bw, by + bh / 2)]; d = (-1, 0)
        color = theme["warn"] if "human" in (a.get("kind"), b.get("kind")) else theme["muted"]
        sc.line(pts, color, 2, e.get("style") == "dashed")
        sc.arrow(pts[-1], d, color)
        segs_by_edge[i] = list(zip(pts, pts[1:]))
        if e.get("label"):
            best = max(segs_by_edge[i], key=lambda s: abs(s[1][0] - s[0][0]) + abs(s[1][1] - s[0][1]))
            (x0, y0), (x1, y1) = best
            if abs(x1 - x0) >= abs(y1 - y0):
                tx, ty, anc = (x0 + x1) / 2, y0 - 8, "middle"
            else:
                tx, ty, anc = x0 + 9, (y0 + y1) / 2 + 4, "start"
            sc.text(tx, ty, e["label"], EDGE_SIZE, theme["text"], anc, mono=True)
            tb(f"edge:{i}", tx, ty, e["label"], EDGE_SIZE, anc, mono=True)

    # nodes
    for nid, n in nodes.items():
        x, y, w, h = geom[nid]
        col = kind_color.get(n.get("kind", "default"), theme["border"])
        sc.rect(x, y, w, h, theme["surface"], col, 2, radius)
        sub = n.get("sub")
        ly = y + (h / 2 - 3 if sub else h / 2 + 5)
        sc.text(x + w / 2, ly, n["label"], LABEL_SIZE, theme["text"], "middle", bold=True)
        if sub:
            sc.text(x + w / 2, y + h / 2 + 15, sub, SUB_SIZE, theme["muted"], "middle", mono=True)
        for s, size, mono, bold, y_ in ((n["label"], LABEL_SIZE, False, True, ly), (sub or "", SUB_SIZE, True, False, 0)):
            if s and sc.text_width(s, size, mono, bold) > w - 16:
                issues.append(f"text '{s}' is wider than node '{nid}'")

    # callout markers and notes
    marker_boxes = []
    ny = oy + grid_h + bottom_lane + 34
    for k, note in enumerate(notes, 1):
        x, y, w, h = geom[note["node"]]
        cx, cy = x + w - 4, y - 2
        sc.circle(cx, cy, 10, theme["bg"], theme["accent"])
        sc.text(cx, cy + 4, str(k), 11, theme["accent"], "middle", mono=True, bold=True)
        marker_boxes.append((f"marker:{k}", (cx - 10, cy - 10, cx + 10, cy + 10)))
        line_y = ny + 22 * (k - 1)
        sc.circle(MARGIN + 10, line_y - 4, 10, theme["bg"], theme["accent"])
        sc.text(MARGIN + 10, line_y, str(k), 11, theme["accent"], "middle", mono=True, bold=True)
        sc.text(MARGIN + 30, line_y, note["text"], NOTE_SIZE, theme["text"])
        tb(f"note:{k}", MARGIN + 30, line_y, note["text"], NOTE_SIZE)
        if MARGIN + 30 + sc.text_width(note["text"], NOTE_SIZE) > width - MARGIN:
            issues.append(f"note {k} runs past the right margin")

    # ---- self-critique pass
    node_rects = {nid: (g[0], g[1], g[0] + g[2], g[1] + g[3]) for nid, g in geom.items()}

    def overlap(a, b):
        return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]

    labels = text_boxes + marker_boxes
    for i in range(len(labels)):
        for j in range(i + 1, len(labels)):
            if overlap(labels[i][1], labels[j][1]):
                issues.append(f"{labels[i][0]} overlaps {labels[j][0]}")
    for tag, box in labels:
        for nid, r in node_rects.items():
            if not tag.startswith("marker") and overlap(box, r):
                issues.append(f"{tag} overlaps node '{nid}'")
        if box[0] < 0 or box[2] > width or box[1] < 0 or box[3] > height:
            issues.append(f"{tag} falls outside the canvas")
    for i, e in enumerate(spec["edges"]):
        for (x0, y0), (x1, y1) in segs_by_edge[i]:
            seg = (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
            for nid, r in node_rects.items():
                if nid in (e["from"], e["to"]):
                    continue
                if overlap(seg, r):
                    issues.append(f"edge {e['from']}->{e['to']} passes through node '{nid}'")
            for tag, box in text_boxes:
                if tag != f"edge:{i}" and overlap(seg, box):
                    issues.append(f"edge {e['from']}->{e['to']} crosses text {tag}")
    return sc, issues


# ---------------------------------------------------------------- main


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tokens", required=True, help="CSS variables file (.css) or JSON tokens (.json)")
    ap.add_argument("--spec", help="JSON file with title, nodes, edges, notes. Defaults to the built-in example.")
    ap.add_argument("--out", default="out", help="output folder")
    ap.add_argument("--name", default="diagram", help="base file name")
    ap.add_argument("--scale", type=int, default=2, help="PNG scale factor")
    ap.add_argument("--strict", action="store_true", help="exit 1 if the critique pass finds issues")
    args = ap.parse_args()

    tokens = load_tokens(Path(args.tokens))
    theme = build_theme(tokens)
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8")) if args.spec else DEFAULT_SPEC
    scene, issues = layout(spec, theme)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{args.name}.svg").write_text(scene.to_svg(), encoding="utf-8")
    scene.to_png(out / f"{args.name}.png", args.scale)

    print(f"tokens: {len(tokens)} read; theme: bg {theme['bg']}, accent {theme['accent']}, "
          f"fonts {theme['sans']} / {theme['mono']}")
    print(f"wrote {out / (args.name + '.svg')} and {out / (args.name + '.png')} ({scene.w}x{scene.h} at {args.scale}x)")
    print(f"self-critique: {len(issues)} issue(s)")
    for line in issues:
        print("  -", line)
    return 1 if (issues and args.strict) else 0


if __name__ == "__main__":
    sys.exit(main())
