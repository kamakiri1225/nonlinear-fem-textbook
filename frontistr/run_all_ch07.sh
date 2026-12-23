#!/bin/bash
# 7章の FrontISTR の計算をまとめて流す（1コア）。使い方: bash run_all_ch07.sh
FISTR=${FISTR:-$HOME/local/frontistr/bin/fistr1}
export OMP_NUM_THREADS=1
cd "$(dirname "$0")"
for d in ${CASES:-20261222_049* 20261222_05[0-4]*}; do
  [ -d "$d" ] || continue
  ( cd "$d"; rm -f model.res.*; timeout 900 "$FISTR" > solver.log 2>&1 < /dev/null; echo "$d 終了コード $?"
    grep -A1 "HEC-MW-SOLVER-W" solver.log | grep -v "SOLVER-W\|ZERO RHS\|^--" | sort | uniq -c
    grep -i "completed" solver.log | tail -1; grep -i "fail" solver.log | tail -1 )
done
