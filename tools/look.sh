#!/bin/sh
# autograde + grade + sheets + score for one render folder
P=${PY:-python3}; $P pipeline/17_cams.py; [ "$3" = keep ] || $P pipeline/25_autograde.py $1; $P pipeline/17_cams.py; $P pipeline/30_grade.py pipeline/cams.json $1 $1
$P tools/sheet.py $1 $2/s1.png 0905,0920,0318,0218; $P tools/sheet.py $1 $2/s2.png 0120,0731,0940,0530; $P tools/sheet.py $1 $2/s3.png 0154,0130,0540,0510,0801; $P tools/score.py $1 $1/score.json | head -7
