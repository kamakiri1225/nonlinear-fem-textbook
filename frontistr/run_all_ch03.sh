#!/bin/bash
# 3章の FrontISTR の計算をまとめて流す（1コア）。使い方: bash run_all_ch03.sh
FISTR=${FISTR:-$HOME/local/frontistr/bin/fistr1}
export OMP_NUM_THREADS=1
cd "$(dirname "$0")"
for d in 20261222_01[2-7]*; do
  ( cd "$d"
    # 周波数応答は、固有値の計算（013）の記録と結果を読む
    case "$d" in *_014_*) cp ../20261222_013_eigen_3d/0.log eigen_0.log;; esac
    "$FISTR" > solver.log 2>&1; echo "$d 終了コード $?"
    grep -A1 "HEC-MW-SOLVER-W" solver.log && echo "  ★ 解けていない。結果を使わない"; true )
done
