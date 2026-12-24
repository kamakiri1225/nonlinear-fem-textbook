#!/bin/bash
# 2章の FrontISTR の計算をまとめて流す（1コア）。使い方: bash run_all_ch06.sh
FISTR=${FISTR:-$HOME/local/frontistr/bin/fistr1}
export OMP_NUM_THREADS=1
cd "$(dirname "$0")"
for d in 20261222_00[6-9]* 20261222_01[01]*; do
  ( cd "$d" && "$FISTR" > solver.log 2>&1; echo "$d 終了コード $?"
    # 「Completed」と出ても、連立方程式が解けていないことがある
    grep -A1 "HEC-MW-SOLVER-W" solver.log && echo "  ★ 解けていない。結果を使わない"; true )
done
