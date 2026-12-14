# Wiki schema

## Page format
```markdown
---
id: <file name without .md>
title: <short title>
sources: [<ARTIFACT-ID>@<rev>, path/to/file]
updated: YYYY-MM-DD
status: current | stale
---

# <short title>

The content, in plain sentences. Decisions, facts, and where to read more.

## Links
- [other-page](other-page.md): why it is related
```

## Limits
- 60 lines per page, frontmatter included.
- index.md: 150 lines or fewer, one line per page.
- One topic per page. Split a page that covers two.

## Naming
Lowercase words joined by hyphens. Name the topic, not the artifact: `saved-views-storage`, not `design-notes`.
