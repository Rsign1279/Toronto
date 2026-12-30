# 01-cameras: recover the viewpoints
Packages: landmark picks, pose solver, overlay sheets.
Pass criteria
1. A pose for 13 frames (12 scored + 0801).
2. Median landmark reprojection error <= 4 px at 320 px width in at least 10 of 13.
3. Skyline height profile error (score.py `skyline_mae`) <= 6 % of image height, median over scored frames that show sky.
4. Every camera is above ground and outside every building.
