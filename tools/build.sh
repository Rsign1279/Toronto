#!/bin/sh
# rebuild the metric city from the raw survey downloads
set -e; P=${PY:-python3}; export PYTHONPATH=pipeline
$P pipeline/01_terrain.py
$P pipeline/04_far.py & F=$!
$P pipeline/02_buildings.py; $P pipeline/03_simplify.py; $P pipeline/03b_fill_gaps.py; $P pipeline/03e_exact.py; $P pipeline/03d_corrections.py; $P pipeline/03c_units.py; wait $F
$P pipeline/05_ground.py; $P pipeline/05b_seat.py; $P pipeline/17_cams.py; $P -W ignore pipeline/10_scene.py
