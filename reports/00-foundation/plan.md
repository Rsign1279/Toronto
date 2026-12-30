# 00-foundation: plan
> Written late: the geometry was built before this file existed. The criteria are copied unchanged from `prompts/00-foundation.md`.

1. CN Tower within 5 m of 43.64257 N 79.38706 W and 553.3 m +-1 m tall.
2. At least 8 of 10 named towers within 25 m and 5 % in height of published values.
3. Union, Yonge/Bloor and Casa Loma terrain within 5 m of published elevations or nearby raw survey points.
4. At least 99 % of 200 random surveyed footprints in the detailed box covered by mesh.
5. No NaN; no building floating or sunk more than 3 m at its centre.
6. Clay renders recognisable and correctly oriented.

Packages: `01_terrain`, `02_buildings` + `03*`, `04_far`, `05_ground`. Clay renders: `renders/raw/clay/`.
