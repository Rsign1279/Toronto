# 04-final: light, haze, finals
Pass criteria (tools/score.py, 12 scored frames, medians)
1. skyline_mae <= 0.06 (sky frames)
2. lab_dE (mean colour distance on an 8x8 grid) <= 15
3. ssim_blur (SSIM after 4 px blur) >= 0.55
4. edge_corr (gradient-map correlation after 3 px blur) >= 0.35
5. A blind viewer judges at least 9 of 12 renders "same place, same viewpoint", and finds the set photoreal rather than game-like.
