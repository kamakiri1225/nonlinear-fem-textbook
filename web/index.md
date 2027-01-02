---
hide: [toc]
---

# {{NAME}}

**座学で現象を予測し、実践で予測と実測を比べ、実務で設計に生かす。** 分野の図を選ぶと、その分野の講座や事例を一覧で確認できます。

**[全ページ一覧（通し番号順）](contents.md)**

[初めての方へ｜棚板のたわみ](part1/ch01.md)　·　[学習計画](plan.md)

<style>
.road{margin:1rem 0;display:grid;justify-items:center}
.road section{width:100%;border:1px solid var(--accent);border-left-width:5px;border-radius:6px;padding:.45rem;background:var(--md-code-bg-color)}
.road section div{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.3rem;margin-top:.35rem}
.md-typeset .road section div a{background:var(--md-default-bg-color);border:1px solid var(--accent);border-radius:4px;text-align:center;padding:.32rem .05rem;font-size:.74rem;color:var(--md-default-fg-color);font-weight:bold}
.road a:hover,.road a:focus-visible{text-decoration:underline}
.road small{padding:.2rem 0;font-weight:bold}
@media(max-width:620px){.md-typeset .road section div a{font-size:.65rem}.road section{padding:.35rem}.road section div{gap:.22rem}}
.subjects{grid-template-columns:repeat(3,minmax(0,1fr));gap:.65rem}
.md-typeset .subjects a{border-top:3px solid var(--accent);background:var(--md-code-bg-color)}
.md-typeset .subjects img{aspect-ratio:16/10;object-fit:contain;background:white}
.subjects strong,.subjects span{padding-inline:.48rem}
.subjects span{font-size:.68rem}
.subjects a:hover strong,.subjects a:focus-visible strong{text-decoration:underline}
@media(max-width:620px){.subjects{grid-template-columns:repeat(2,minmax(0,1fr));gap:.45rem}.subjects strong{font-size:.74rem}}
</style>

## 学習地図

<div class="road" aria-label="学ぶ順序">
<section style="--accent:#8262bd"><a href="#study"><b>① 座学　理論と解析</b></a><div>
<a href="part1/#fem">有限要素法</a>
<a href="part1/">構造解析</a>
<a href="part2/">熱解析</a>
<a href="part3/">振動解析</a>
<a href="flow/">流体解析</a>
<a href="part6/">トポロジー最適化</a>
</div></section>
<small>↓　予測した量を測る</small>
<section style="--accent:#159780"><a href="#lab"><b>② 実践　実験とシミュレーション</b></a><div>
<a href="part8/">ミニ四駆</a>
<a href="practice/">実験による妥当性確認</a>
<a href="iot/">IoTデバイス</a>
</div></section>
<small>↓　実測で確かめたモデルを設計に使う</small>
<section style="--accent:#d67b28"><a href="#work"><b>③ 実務　機械設計への応用</b></a><div>
<a href="machine/">工作機械</a>
<a href="part5/">データ同化</a>
<a href="part4/">非線形解析</a>
</div></section>
</div>

**学習例**　[熱伝導の理論](part2/ch03.md) → [桶の温度測定](practice.md) → [工作機械の熱変位](part2/ch07.md)

<a id="study"></a>

## １　座学｜基礎理論と数値解析

材料に力を加えると変形し、熱を加えると温度が変わります。まずは形と材料、支え方、外から加わる力や熱を決め、変形量や温度分布を計算します。

<div class="chapters subjects" style="--accent:#8262bd">
<a href="part1/#fem"><img src="part1/fig/ch05/04_自然座標と実際の要素.png" alt="" loading="lazy"><strong>有限要素法</strong><span>要素分割と剛性行列 →</span></a>
<a href="part1/"><img src="assets/results/bracket.png" alt="" loading="lazy"><strong>構造解析</strong><span>荷重・応力・たわみ →</span></a>
<a href="part2/"><img src="assets/results/sink.png" alt="" loading="lazy"><strong>熱解析</strong><span>熱の移動と温度分布 →</span></a>
<a href="part3/"><img src="part3/fig/ch02/P1_3階の模型のモード.gif" alt="" loading="lazy"><strong>振動解析</strong><span>固有振動数と共振 →</span></a>
<a href="flow/"><img src="assets/results/wake.png" alt="" loading="lazy"><strong>流体解析</strong><span>OpenLB 演習・円柱後流・タンク混合 →</span></a>
<a href="part6/"><img src="part6/fig/ch01/08_体積率と形.png" alt="" loading="lazy"><strong>トポロジー最適化</strong><span>材料配置と軽量化 →</span></a>
</div>

**数学の基礎**　線形代数（連立方程式）・微分積分（変化率と積み重ね）・確率統計（測定値のばらつき）

**計算の検証**　単純な形で理論解と照合し、[メッシュを細かくしたときの変化](part1/ch08.md)を調べます。

<a id="lab"></a>

## ２　実践｜計測とモデルの妥当性確認

ミニ四駆の講座では走行をモデル化します。実験による妥当性確認では、予測と実測の差を調べます。自分で計測器を組み立てる方は、IoTデバイスから始めてください。

<div class="chapters subjects" style="--accent:#159780">
<a href="part8/"><img src="part8/fig/ch00/場面ごとの力と部品.webp" alt="" loading="lazy"><strong>ミニ四駆</strong><span>駆動系と走行の1D CAE →</span></a>
<a href="practice/"><img src="part2/fig/ch03/cup_home.jpeg" alt="" loading="lazy"><strong>実験による妥当性確認</strong><span>桶の温度測定と解析値の比較 →</span></a>
<a href="iot/"><img src="assets/iot/19.png" alt="" loading="lazy"><strong>IoTデバイス</strong><span>デジタル温度計と熱電対の配線・計測 →</span></a>
</div>

<a id="work"></a>

## ３　実務｜機械設計とデータ同化

工作機械では、振動や発熱が加工精度に影響します。運転条件に応じて対策を選びます。測定できる場所が限られるときは、データ同化で解析結果と観測値を組み合わせます。

<div class="chapters subjects" style="--accent:#d67b28">
<a href="machine/"><img src="part3/fig/ch08/feed_parts.svg" alt="" loading="lazy"><strong>工作機械</strong><span>動剛性・送り軸・熱変位 →</span></a>
<a href="part5/"><img src="part5/fig/ch01/02_棒をOIで直す.png" alt="" loading="lazy"><strong>データ同化</strong><span>棒の温度分布の推定 →</span></a>
<a href="part4/"><img src="part4/fig/ch01/P1_塑性域_FrontISTR.png" alt="" loading="lazy"><strong>非線形解析</strong><span>塑性変形と残留応力 →</span></a>
</div>

**発展学習**　[計算力学技術者（振動１級）](part7/index.md)　｜　[解析結果と数値データ](results.md)

<a id="自分で計算する"></a>

## 計算環境と実行手順

読むだけなら、何も入れなくて大丈夫です。プログラムと FrontISTR の入力、動かし方は [GitHub]({{REPO}}) にあります。

例題の材料の値は、説明のために決めたものです。設計にそのまま使わないでください。
