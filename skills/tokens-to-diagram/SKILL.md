---
name: tokens-to-diagram
description: Turn a design system's tokens (a CSS variables file or JSON) into clean technical diagrams such as flows, state machines, loops and architecture diagrams, as SVG with a Pillow PNG fallback. Use when someone asks for a diagram that should match their brand or design system, or wants diagrams that look consistent across docs, posts and specs. Includes a layout rule set, a self-critique pass at full size and a runnable example script.
---

# Tokens to diagram

A diagram that uses the product's own colors, type and radii looks like part of the product. This skill reads the tokens, lays the diagram out on a grid, and checks the result before it goes anywhere.

## When to use it

- The user has a design system (CSS custom properties, a tokens JSON file, or a style guide) and wants a flow, state machine, loop, sequence-lite or architecture diagram that matches it.
- A doc, article or spec needs several diagrams that look like one family.

Skip it for charts of data, photos or illustrations. Use a charting library for those.

## Steps

### 1. Read the tokens
- Find the tokens file. CSS variables (`--color-bg: #101319;`) and JSON (plain values or `$value` entries) both work.
- Resolve references such as `var(--color-surface)` and `{color.surface}`.
- Map them to roles: background, surface, border, text, muted text, accent, warning, success, danger, sans font, mono font, corner radius. The example script does this by name matching and falls back to neutral values when a role is missing. Say which roles fell back.
- If the tokens file looks out of date (for example, colors in the docs differ from the ones in the stylesheet), tell the user and use the stylesheet unless told otherwise.

### 2. Plan the diagram before drawing
- Write the nodes and edges as a small spec: id, label, one line of detail, kind (default, accent, human, ok, bad), grid column and row.
- One idea per diagram. If the title needs "and", split it.
- Keep it to about 12 nodes. Past that, group nodes or make a second diagram.
- Put the happy path left to right on row 0. Put exceptions, approvals and failures on row 1. Route loops back along a lane above or below the grid.

### 3. Lay it out
Follow `references/layout-rules.md`. The short version:
- Everything snaps to a grid. Equal node sizes, equal gaps.
- Edges are horizontal or vertical segments with at most one bend. Arrowheads touch the node edge.
- Edge labels sit beside the line, never on a node, and each has room: gap width is at least label width plus 16 px.
- Callouts are numbered markers on a node corner, with the notes listed under the diagram in the same order.
- Color carries meaning from the tokens only: accent for the main actors, warning for human involvement, success and danger for end states. Never decorate.

### 4. Render
Preferred: write SVG, so it stays sharp and can be edited. Fallback: draw the same primitives with Pillow when no SVG rasterizer is installed. The example script does both from one scene description:

```
python scripts/render_diagram.py --tokens examples/tokens.css --out out/ --name agent-loop
python scripts/render_diagram.py --tokens my-tokens.json --spec my-diagram.json --out out/ --strict
```

The spec format is the `DEFAULT_SPEC` block at the top of the script: a title, a subtitle, `nodes`, `edges` (optionally `label`, `style: "dashed"`, `route: "top" or "bottom"`) and `notes`.

### 5. Self-critique at full size
Open the PNG at its real size, not a thumbnail, and check each item:
1. Text overlap: no label touches another label, a marker or a node border.
2. Line crossings: no edge passes through a node. Crossing another edge is allowed once, never on a label.
3. Reading order: a stranger can start at the top left and follow the arrows.
4. Spacing: equal gaps, nothing crowded against the canvas edge.
5. Contrast: text is readable against its fill (muted text still passes 4.5:1 where possible).
6. Meaning: every color maps to a role in the tokens, and the title says what the diagram shows.
7. Honesty: the diagram shows how the thing works, not how it ought to work. Mark proposed parts as proposed.

The script runs checks 1, 2 and part of 4 automatically and prints "self-critique: N issue(s)". Passing that does not replace looking at the image. Fix what you see, render again, and look again. Ship only after a clean pass.

## Output
- The SVG and PNG paths.
- Which token roles were read and which fell back.
- What the self-critique pass found and what was changed because of it.

## Limits
The built-in layout is grid based and suits flows, state machines and loops with up to about a dozen nodes. For dense graphs, sequence diagrams with many lanes, or anything needing automatic routing, generate Mermaid or Graphviz and restyle the output with the same tokens.
