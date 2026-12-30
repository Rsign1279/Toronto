# Toronto

Photoreal reconstruction of downtown Toronto, matched against reference footage.

## Status
**The queue stopped at stage 00-foundation: BLOCKED** after the four test rounds the rules allow (`reports/00-foundation/verdict.json`).
In round 4, five of six criteria passed. Criterion 5 failed on one far-field building out of 235,076, floating 4.25 m at the shoreline.

- That defect was fixed after the verdict. `tools/check_seating.py` finds no building more than 3 m off the ground mesh. This is a self-check: no independent tester has confirmed it, so the verdict still stands.
- Stages 01-04 were never tested and have no verdict. Camera, facade, vegetation and lighting work was done while stage 00 was still being tested, which is out of the intended order. The images in `renders/` are therefore untested previews, not passed finals.
- The original stage files never reached GitHub. `CLAUDE.md`, `prompts/`, `queue/`, `reference/FRAMES.md`, `.claude/agents/` and `tools/score.py`, including every threshold, were rewritten from the master prompt and are not the originals.

Self-check scores for `renders/preview/` (medians, not a tester verdict): skyline 0.023, colour 5.95, blurred SSIM 0.619, edges 0.673. All are inside the stage 04 numeric limits. The blind-viewer criterion was never run, and in the author's view several images still look computer-generated. Weakest: 0920 (SSIM 0.29) and 0130 (SSIM 0.38, edges 0.34).

Known weaknesses: generic (not surveyed) facades, flat roofs on houses, streaky balcony towers in low sun (0154), a dark 0510, and weak ripples on the lake.
Not modelled: close-ups 0236 0306 0412 0550 0630 0821, and 0811 (a cross-dissolve).

## Rebuild
1. Python 3 with `bpy numpy scipy opencv-python pyproj pyogrio shapely mapbox_earcut OpenEXR`. About 12 GB of RAM; no GPU needed.
2. Download the City of Toronto Open Data sets named in `ATTRIBUTION.md` into `data/raw/src/`. This step is not scripted.
3. Put the comparison frames in `reference/frames/` (kept local, never committed).
4. `tools/build.sh` builds the city from the raw data, using the camera solve in `data/solve*.json` (from `pipeline/15_cameras.py`, `15d_0130.py` and `16b_edges.py`). The solved poses are committed; a rebuild from otherwise empty `data/` has not been tried.
5. `PYTHONPATH=pipeline python pipeline/20_render.py pipeline/cams.json OUT 1280 16`, then `tools/look.sh OUT SHEETS`.

## Layout
| Path | Purpose |
|------|---------|
| PROMPT.md | Original master prompt |
| CLAUDE.md | Rules, fidelity tiers, data sources |
| prompts/ | One prompt per stage |
| queue/ | Stage order |
| .claude/agents/ | Builder and pressure-tester subagents |
| pipeline/ | Terrain, buildings, cameras, scene, render, grade |
| renders/ | Preview images |
| reference/ | Frame notes; the frames stay local |
| tools/score.py | Render-vs-frame metrics |

The reference frames come from a third party's video and are for comparison only.
They are not covered by any licence on this repo.
