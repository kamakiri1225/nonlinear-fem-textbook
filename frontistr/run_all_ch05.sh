#!/bin/bash
# 5章の FrontISTR の計算をまとめて流す（1コア）。使い方: bash run_all_ch05.sh
# 044 だけは、移動硬化を直した FrontISTR で流す（kinematic_fix.patch）。場所を FISTR_KIN に入れる。なければ飛ばす
FISTR=${FISTR:-$HOME/local/frontistr/bin/fistr1}
export OMP_NUM_THREADS=1
cd "$(dirname "$0")"
for d in 20261222_03[5-9]* 20261222_04[0-4]*; do
  F="$FISTR"; case "$d" in *_044_*) F="$FISTR_KIN"; [ -x "$F" ] || { echo "$d 飛ばす"; continue; };; esac
  ( cd "$d"; rm -f model.res.*; "$F" > solver.log 2>&1; echo "$d 終了コード $?"
    # 「ZERO RHS norm」は、全部の変位を決めた計算で、解くものがないという知らせ
    grep -A1 "HEC-MW-SOLVER-W" solver.log | grep -v "SOLVER-W\|ZERO RHS\|^--" && echo "  ★ 解けていない。結果を使わない"
    grep -i "completed" solver.log | tail -1; grep -i "fail" solver.log | tail -1 )
done
