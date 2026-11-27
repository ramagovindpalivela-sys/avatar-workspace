# Avatar Workspace

A lightweight task-tracking workspace with a Python terminal companion and a small Three.js viewport. Python uses only its standard library; the browser loads Three.js from a CDN.

## Requirements

- Python 3.8+
- A modern browser with WebGL support
- Internet access to load Three.js from the CDN

## Run the Avatar Guide

From the repository root:

```bash
python scripts/avatar_guide.py
```

The guide finds the first unchecked task under a `##` heading, asks whether you completed it, and marks it done if you answer `yes`.

## Open the 3D workspace

From the repository root:

```bash
python -m http.server 8000
```

Visit <http://localhost:8000>.

## Roadmap layout

Add tasks as standard Markdown checklist items beneath level-two headings:

```markdown
## Phase 1: Today

- [ ] A small actionable task
- [x] A completed task
```
