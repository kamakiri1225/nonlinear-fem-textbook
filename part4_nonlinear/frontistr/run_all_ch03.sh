#!/bin/bash
# 6章の FrontISTR の計算をまとめて流す（1コア）。使い方: bash run_all_ch03.sh
FISTR=${FISTR:-$HOME/local/frontistr/bin/fistr1}
export OMP_NUM_THREADS=1
cd "$(dirname "$0")"
for d in ${CASES:-20261222_04[5-8]*}; do
  [ -d "$d" ] || continue
  ( cd "$d"; rm -f model.res.*; timeout 900 "$FISTR" > solver.log 2>&1 < /dev/null; echo "$d 終了コード $?"
    grep -A1 "HEC-MW-SOLVER-W" solver.log | grep -v "SOLVER-W\|ZERO RHS\|^--" | sort | uniq -c
    grep -i "completed" solver.log | tail -1; grep -i "fail" solver.log | tail -1 )
done
# 3.8節：接線方向のペナルティを変えて、摩擦の計算をくり返す（none は書かない＝既定値）
[ -n "$NOSWEEP" ] || for p in none 1e3 1e4 1e5 1e6; do
  T=$PWD/../results/ch03/tpen/$p; mkdir -p "$T"; cp 20261222_048_contact_friction/{hecmw_ctrl.dat,model.msh,model.cnt} "$T"/
  ( cd "$T"; if [ $p = none ]; then v="CP1, 0.3"; else v="CP1, 0.3, $p"; fi; sed -i "s/^CP1, 0.3.*/$v/" model.cnt
    timeout 900 "$FISTR" > solver.log 2>&1 < /dev/null; echo "接線ペナルティ $p：完了 $(grep -ci completed solver.log)" )
done
