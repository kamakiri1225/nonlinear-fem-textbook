---
hide: [toc]
---

# {{NAME}}

## 数学と物理は、ものづくりにどうつながる？

<div style="overflow-x:auto" tabindex="0" aria-label="学習地図。幅が狭い画面では左右にスクロールできます"><a href="assets/learning-map.svg"><img src="assets/learning-map.svg" style="width:100%;min-width:660px;display:block;background:white;border-radius:8px" alt="微分・積分から材料力学、運動方程式、熱の収支へ。温度の予測と測定誤差の知識がデータ同化で合流します。"></a></div>

**下から上へ**、青は数学、緑は物理と計測、紫は解析手法、オレンジはものづくりの実例です。矢印は学んだ知識を次にどこで使うかを示します。

**金具の軽量化**では、使える材料の量を決め、荷重と固定位置をそろえます。有限要素法で変形を計算しながら、たわみを抑える材料の配置を探すのが[トポロジー最適化](part6/ch01.md)です。

**桶の加熱実験**では、水に入った熱量から逃げた熱量を引き、水の熱容量で割ると、平均水温の変化が分かります。

温度計の読みを使って予測を補うときは、右隣の「データ同化」に進みます。

<details markdown="1">
<summary>図から読みたい章を探す（全 6 経路）</summary>

[桶の加熱・冷却実験と OpenModelica の比較を見る](part2/ch03_more.md)

<div class="study-net" markdown="1">

**力のつり合いから、振動・軽量化・永久変形・実験との比較へ**

<div class="study-path" markdown="1">

[荷重とたわみ](part1/ch01.md)

<span>質量を考慮する</span>

[固有振動数](part3/ch01.md)

<span>停止後を調べる</span>

[軸を止めても工具が揺れるのはなぜ？](part3/ch08.md)

</div>

<div class="study-path" markdown="1">

[金具の変形](part1/ch10.md)

<span>残す材料を選ぶ</span>

[トポロジー最適化](part6/ch01.md)

<span>条件を決める</span>

[たわみを抑えながらどこを削れる？](part6/ch03.md)

</div>

<div class="study-path" markdown="1">

[応力とひずみ](part1/ch03.md)

<span>降伏と比べる</span>

[塑性変形](part4/ch01.md)

<span>力を抜く</span>

[力を抜いても変形が残るのはなぜ？](part4/ch02.md)

</div>

<div class="study-path" markdown="1">

[固有モード](part3/ch02.md)

<span>実物をたたく</span>

[打撃試験](part3/ch04.md)

<span>形を比べる</span>

[計算と実験の揺れ方はどれだけ似ている？](part7/ch09.md)

</div>

**熱の収支から求めた温度を、変形の計算とデータ同化に使う**

<div class="study-path" markdown="1">

[温度分布](part2/ch03.md)

<span>伸びを求める</span>

[熱膨張](part2/ch05.md)

<span>支え方を考える</span>

[主軸が温まると工具はどこへ動く？](part2/ch07.md)

</div>

<div class="study-path" markdown="1">

[温度の予測](part2/ch03.md)

<span>観測を加える</span>

[温度計の値と統合](part5/ch00.md)

<span>繰り返し補正</span>

[温度を測るたびに予測はどれだけ正確になる？](part5/ch02.md)

</div>

</div>

</details>

### 実験や解析で気づいたことから、次の問いへ

#### 桶の水温は、なぜ途中で計算値を追い越した？

![桶の底に貼ったシートヒーターと棒状温度計](part2/fig/ch03/cup_home.jpeg)

定格 15 W のヒーターで桶を温め、35 分間に水温を 15 回測りました。10 分後の計算値は実測より 1.10 ℃高く、35 分後は 0.83 ℃低くなりました。

**原因を調べたいとき**は、ヒーターを切った状態で熱がどう逃げるかにも注目します。

[加熱実験と自然冷却の記録を見る](part2/ch03_more.md)

**測っていない場所の温度を知りたいとき**は、棒の例に移ります。温度計が 1 本でも、熱の伝わり方を使えば、ほかの位置の温度を推定できます。

[棒の温度分布を推定する](part5/ch00.md)

#### 工作機械の X 軸に停止を指令したら、工具もすぐに止まる？

![送り軸のテーブル、軸継手とボールねじの位置](part3/fig/ch08/feed_parts.svg)

X 軸を 10 mm 動かすシミュレーションでは、指令が止まった後も工具が動きます。テーブルの位置を変えても、同じ周波数の振動を抑えればよいでしょうか。

[揺れ方の違いを学ぶ](part3/ch02.md) → [アニメーションで指令と工具の動きを比べる](part3/ch08.md)

初めての方は、[棚板の計算](part1/ch01.md)から始めてください。[13 週間の学習計画](plan.md)には、週末に作って測る課題があります。

## 計算で見える現象

<div class="cae-overview">
  <div><a href="assets/results/bracket.png"><img src="assets/results/bracket.png" alt="軸穴に50 Nを加えた金具 — 曲げ部と固定部に応力が集中" width="900" height="675"></a><strong>構造解析</strong><span>軸穴に50 Nを加えた金具<br>曲げ部と固定部に応力が集中</span><a href="assets/results/bracket.npz" download>数値データ (NPZ)</a></div>
  <div><a href="assets/results/sink.png"><img src="assets/results/sink.png" alt="中央で30 W発熱する放熱板 — 最高温度は68.9 ℃" width="900" height="675"></a><strong>熱解析</strong><span>中央で30 W発熱する放熱板<br>最高温度は68.9 ℃</span><a href="assets/results/sink.npz" download>数値データ (NPZ)</a></div>
  <div><a href="assets/results/pipe.png"><img src="assets/results/pipe.png" alt="鋼管に300 ℃の流体を通して8.5秒後 — 内側は圧縮、外側は引張り" width="900" height="675"></a><strong>熱構造解析</strong><span>鋼管に300 ℃の流体を通して8.5秒後<br>内側は圧縮、外側は引張り</span><a href="assets/results/pipe.npz" download>数値データ (NPZ)</a></div>
  <div><a href="assets/results/wake.png"><img src="assets/results/wake.png" alt="円柱まわりの流れ（Re = 80） — 側面で加速し、後方に渦が発生" width="900" height="675"></a><strong>流体解析</strong><span>円柱まわりの流れ（Re = 80）<br>側面で加速し、後方に渦が発生</span><a href="assets/results/wake.npz" download>数値データ (NPZ)</a></div>
  <div><a href="assets/results/impact.png"><img src="assets/results/impact.png" alt="円板が壁に10 m/sで衝突 — 80 µs後、接触部付近に応力が集中" width="900" height="675"></a><strong>衝突解析</strong><span>円板が壁に10 m/sで衝突<br>80 µs後、接触部付近に応力が集中</span><a href="assets/results/impact.npz" download>数値データ (NPZ)</a></div>
  <div><a href="assets/results/coil.png"><img src="assets/results/coil.png" alt="21巻きの空芯コイルに2 A — 中心の磁束密度は0.707 mT" width="900" height="675"></a><strong>電磁解析</strong><span>21巻きの空芯コイルに2 A<br>中心の磁束密度は0.707 mT</span><a href="assets/results/coil.npz" download>数値データ (NPZ)</a></div>
</div>

金具と放熱板は **FrontISTR** の解析結果です。鋼管は、FrontISTRと照合したPythonの有限要素解析です。

円柱の流れ、円板の衝突、コイルの磁場は、表紙用にPythonで計算した例です。図を押すと拡大できます。

[6例の計算条件・検証方法・再現コード]({{REPO}}/blob/main/tools/cover_results.md)

微分・積分と行列の基礎を使います。構造解析では、手計算や Python で求めた値を FrontISTR の結果と比べます。

!!! note "初稿です"
    まちがいを見つけたら、[Issue]({{REPO}}/issues) で教えてください。

{{章}}

図の変形と寸法の比は、説明のために強調しています。

## 自分で計算する

読むだけなら、何も入れなくて大丈夫です。プログラムと FrontISTR の入力、動かし方は [GitHub]({{REPO}}) にあります。

例題の材料の値は、説明のために決めたものです。設計にそのまま使わないでください。
