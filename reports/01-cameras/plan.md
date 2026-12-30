# 01-cameras: plan
> Written late: the poses were solved before this file existed. The criteria are copied unchanged from `prompts/01-cameras.md`.

1. A pose for 13 frames (12 scored + 0801).
2. Median landmark reprojection error <= 4 px at 320 px width in at least 10 of 13.
3. Median `skyline_mae` <= 6 % of image height over scored frames that show sky.
4. Every camera above ground and outside every building.

Final poses: `pipeline/cams.json`. Picks: `pipeline/15_cameras.py`.
