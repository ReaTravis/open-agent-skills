# Layout rules

## Grid
- Node size is fixed per diagram (the example uses 150 by 64 px).
- Horizontal gap is at least the longest edge label plus 16 px. Vertical gap is at least 80 px when a label sits on a vertical edge.
- Outer margin is at least 48 px. Leave room above the grid for a title and subtitle, and room above or below for loop-back lanes.

## Edges
- Only horizontal and vertical segments, at most one bend, except loop-back edges, which use a three-segment lane.
- Leave a node from the side that faces its target. Enter on the opposite side.
- Two edges between the same pair of nodes need different routes. Do not stack them.
- Dashed lines mean a path that needs a person or is optional. Say so in the subtitle or a note.
- Arrowheads are filled triangles, about 9 px, flush with the node border.

## Labels
- Edge labels: 12 px mono, above horizontal segments, to the right of vertical ones.
- Node label: 15 px, one line. Detail line: 11 px mono, one line, muted color.
- If text is wider than the node minus 16 px, shorten the text first and widen the node last.

## Callouts
- Numbered circles, 20 px across, at the top right corner of the node they describe.
- Notes below the diagram in numerical order, one sentence each, same numbers.
- No more than five callouts per diagram.

## Color
- Background, surface and border from the tokens.
- Accent for the main actors, warning color for human steps and approval paths, success and danger for end states.
- If two roles resolve to nearly the same color, change one of the roles in the spec rather than adding a new color.

## Fonts
- Use the sans and mono families named in the tokens. The SVG lists fallbacks. The PNG path asks the system for the family and falls back to a common sans and mono font, so say so if the PNG font differs from the SVG.
