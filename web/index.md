---
hide: [toc]
---

# {{NAME}}

棚板のたわみから始めて、熱、振動、非線形、データ同化、トポロジー最適化まで、順番に進む教科書です。プログラムを Python で自分で作り、オープンソースの構造解析ソフト FrontISTR で答え合わせをします。

<div class="cae-overview">
  <div><a href="assets/results/bracket.png"><img src="assets/results/bracket.png" alt="軸穴に50 Nを加えた金具 — 曲げ部と固定部に応力が集中" width="900" height="675"></a><strong>構造解析</strong><span>軸穴に50 Nを加えた金具<br>曲げ部と固定部に応力が集中</span><a href="assets/results/bracket.npz" download>数値データ (NPZ)</a></div>
  <div><a href="assets/results/sink.png"><img src="assets/results/sink.png" alt="中央で30 W発熱する放熱板 — 最高温度は68.9 ℃" width="900" height="675"></a><strong>熱解析</strong><span>中央で30 W発熱する放熱板<br>最高温度は68.9 ℃</span><a href="assets/results/sink.npz" download>数値データ (NPZ)</a></div>
  <div><a href="assets/results/pipe.png"><img src="assets/results/pipe.png" alt="鋼管に300 ℃の流体を通して8.5秒後 — 内側は圧縮、外側は引張り" width="900" height="675"></a><strong>熱構造解析</strong><span>鋼管に300 ℃の流体を通して8.5秒後<br>内側は圧縮、外側は引張り</span><a href="assets/results/pipe.npz" download>数値データ (NPZ)</a></div>
  <div><a href="assets/results/wake.png"><img src="assets/results/wake.png" alt="円柱まわりの流れ（Re = 80） — 側面で加速し、後方に渦が発生" width="900" height="675"></a><strong>流体解析</strong><span>円柱まわりの流れ（Re = 80）<br>側面で加速し、後方に渦が発生</span><a href="assets/results/wake.npz" download>数値データ (NPZ)</a></div>
  <div><a href="assets/results/impact.png"><img src="assets/results/impact.png" alt="円板が壁に10 m/sで衝突 — 80 µs後、接触部付近に応力が集中" width="900" height="675"></a><strong>衝突解析</strong><span>円板が壁に10 m/sで衝突<br>80 µs後、接触部付近に応力が集中</span><a href="assets/results/impact.npz" download>数値データ (NPZ)</a></div>
  <div><a href="assets/results/coil.png"><img src="assets/results/coil.png" alt="21巻きの空芯コイルに2 A — 中心の磁束密度は0.707 mT" width="900" height="675"></a><strong>電磁解析</strong><span>21巻きの空芯コイルに2 A<br>中心の磁束密度は0.707 mT</span><a href="assets/results/coil.npz" download>数値データ (NPZ)</a></div>
</div>

金具と放熱板は **FrontISTR** の解析結果です。鋼管は、FrontISTRと照合したPythonの有限要素解析です。円柱の流れ、円板の衝突、コイルの磁場は、表紙用にPythonで計算した例です。図を押すと拡大できます。

[6例の計算条件・検証方法・再現コード]({{REPO}}/blob/main/tools/cover_results.md)

**必要な知識**は、大学 1 年の微分・積分と行列です。どの章も、現象の図、式、手計算、Python、FrontISTR との比較の順に進みます。

はじめて学ぶ人は、**[学習計画](plan.md)** から始めてください。1 日 1 時間、13 週間で進む順番と、毎日の英文があります。

目的が決まっている人は、下の表から始められます。

| 知りたいこと | 読む順番 |
|---|---|
| 部品が壊れるかどうか | 第1部 |
| 温度と、熱による変形 | 第1部 → 第2部 |
| 装置の昇温を、実験と計算で調べる（桶の水、クーラントタンク） | [第2部 第3章の補足](part2/ch03_more.md) |
| 揺れ、共振、びびり、サーボ | 第1部 → 第3部 |
| 塑性、接触、ゴム、座屈 | 第1部 → 第4部 |
| 測ったデータで計算を直す | 第1部 → 第2部 → 第5部 |
| 軽くて硬い形を、計算で決める | 第1部 → 第6部 |
| 計算力学技術者（振動 1 級）の勉強 | 第3部 → 第7部 |

!!! note "初稿です"
    まちがいを見つけたら、[Issue]({{REPO}}/issues) で教えてください。

{{章}}

図の変形と寸法の比は、説明のために強調しています。

## 自分で計算する

読むだけなら、何も入れなくて大丈夫です。プログラムと FrontISTR の入力、動かし方は [GitHub]({{REPO}}) にあります。

例題の材料の値は、説明のために決めたものです。設計にそのまま使わないでください。
