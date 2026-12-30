# Toronto

Photoreal reconstruction of downtown Toronto, matched against reference footage.

## Run
1. Replace `reference/frames/*.png` with full-resolution screenshots (same names).
2. Install Claude Code, Blender, Python 3 with `numpy pillow opencv-python pyproj`.
3. Either paste `PROMPT.md` into Claude Code (model Opus 5.6), or run `./queue/run_queue.sh`
   in a container or VM.

## Layout
| Path | Purpose |
|------|---------|
| PROMPT.md | Orchestrator prompt |
| CLAUDE.md | Rules, fidelity tiers, data sources |
| prompts/ | One prompt per stage |
| queue/ | Order and runner |
| .claude/agents/ | Builder and pressure-tester subagents |
| reference/ | 33 frames + contact sheet |
| tools/score.py | Render-vs-frame metrics |

The reference frames come from a third party's video and are for comparison only.
They are not covered by any licence on this repo.
