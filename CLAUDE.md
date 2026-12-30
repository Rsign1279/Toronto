# Toronto reconstruction: rules
> Reconstructed by Claude. The owner's original CLAUDE.md, prompts, queue, agents and score.py never reached GitHub.
> The criteria here were written before any render was made. If the originals turn up, they win.

- Geometry comes from open survey data, never traced or textured from the reference video.
- Frame: EPSG:2952 metres, origin 43.6453 N 79.3806 W, z = metres above 75 m MSL (Lake Ontario). See `pipeline/geo.py`.
- Reference frames are third-party, comparison only. Never commit them or bake their pixels into assets.
- Never lower a threshold to pass. Only a fresh pressure-tester writes `verdict.json`.
- Every dataset goes in ATTRIBUTION.md with its licence.

## Fidelity tiers
- A: hand-modelled hero (The One; CN Tower materials). B: city multipatch model + facade shader. C: extruded footprint (outside the detailed box).

## Data (City of Toronto Open Data)
3D Massing 2025, Centreline, Railway, Water Bodies, Green Spaces, Treed Area, Street Trees.
