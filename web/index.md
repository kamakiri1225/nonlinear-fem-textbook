---
hide: [toc]
---

# {{NAME}}

棚板のたわみから始めて、熱、振動、非線形、データ同化、トポロジー最適化まで、順番に進む教科書です。プログラムを Python で自分で作り、オープンソースの構造解析ソフト FrontISTR で答え合わせをします。

<div class="cae-overview">
  <div><img src="assets/cae/stress.svg" alt="引張りを受ける穴あき板の応力分布" width="320" height="170"><strong>構造解析</strong><span>穴のどこに応力が集中する？</span></div>
  <div><img src="assets/cae/heat.svg" alt="放熱フィンの温度分布" width="320" height="170"><strong>熱解析</strong><span>放熱フィンのどこが熱い？</span></div>
  <div><img src="assets/cae/warp.svg" alt="貼り合わせた板の加熱前後の形" width="320" height="170"><strong>熱構造解析</strong><span>熱で板はどれだけ反る？</span></div>
  <div><img src="assets/cae/flow.svg" alt="翼を回り込む空気の流線" width="320" height="170"><strong>流体解析</strong><span>翼の周りで流れが速いのは？</span></div>
  <div><img src="assets/cae/impact.svg" alt="壁に衝突して折り畳まれる薄肉の筒" width="320" height="170"><strong>衝突解析</strong><span>衝撃で筒はどうつぶれる？</span></div>
  <div><img src="assets/cae/magnet.svg" alt="コイルの内外を通る磁力線" width="320" height="170"><strong>電磁解析</strong><span>コイルの磁場はどこが強い？</span></div>
</div>

図は、CAEで調べられる現象の例を示す模式図です。この教科書では、まず棚板を例に、荷重と支え方からたわみを求めます。

**必要な知識**は、大学 1 年の微分・積分と行列です。どの章も、現象の図、式、手計算、Python、FrontISTR との比較の順に進みます。

はじめて学ぶ人は、**[学習計画](plan.md)** から始めてください。1 日 1 時間、13 週間で進む順番と、毎日の英文があります。

目的が決まっている人は、下の表から始められます。

| 知りたいこと | 読む順番 |
|---|---|
| 部品が壊れるかどうか | 第1部 |
| 温度と、熱による変形 | 第1部 → 第2部 |
| 揺れ、共振、びびり、サーボ | 第1部 → 第3部 |
| 塑性、接触、ゴム、座屈 | 第1部 → 第4部 |
| 測ったデータで計算を直す | 第1部 → 第2部 → 第5部 |
| 軽くて硬い形を、計算で決める | 第1部 → 第6部 |

!!! note "初稿です"
    まちがいを見つけたら、[Issue]({{REPO}}/issues) で教えてください。

{{章}}

図の変形と寸法の比は、説明のために強調しています。

## 自分で計算する

読むだけなら、何も入れなくて大丈夫です。プログラムと FrontISTR の入力、動かし方は [GitHub]({{REPO}}) にあります。

例題の材料の値は、説明のために決めたものです。設計にそのまま使わないでください。
