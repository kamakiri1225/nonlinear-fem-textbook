---
hide: [toc]
---

# {{NAME}}

<a id="数学と物理はものづくりにどうつながる"></a>

## CAEの基礎理論と応用分野

**図の枠を押すと、対応する章や節が開きます。** 青い数学の枠からは、計算に使う具体例へ進めます。

<style>
.cae-map{position:relative;min-width:660px;background:white;border-radius:8px}
.cae-map img{display:block;width:100%;height:auto}
.cae-map a{position:absolute;width:22.098%;height:13.285%;border-radius:6px}
.cae-map a:is(:hover,:focus-visible,:active){outline:3px solid #174db0;outline-offset:2px;background:#376fd21a}
</style>
<div style="overflow-x:auto;padding:5px" tabindex="0" aria-label="学習地図。スマホでは左右にスクロールできます">
<div class="cae-map">
<img src="assets/learning-map.svg" width="896" height="557" alt="数学から物理と計測、解析手法、ものづくりの実例へ、下から上にたどる学習地図">
<a href="part6/ch01/" aria-label="金具の軽量化（トポロジー最適化）" title="金具の軽量化（トポロジー最適化）" style="left:1.33929%;top:5.74506%"></a>
<a href="part3/ch08/" aria-label="工作機械の振動（停止後の残留振動）" title="工作機械の振動（停止後の残留振動）" style="left:26.33929%;top:5.74506%"></a>
<a href="part2/ch03_more/" aria-label="桶の加熱・冷却（水温の時間変化）" title="桶の加熱・冷却（水温の時間変化）" style="left:51.33929%;top:5.74506%"></a>
<a href="part5/ch00/#10-なぜ-1-点の観測で棒全体を直せるのか" aria-label="棒の温度推定（温度計１本で推定）" title="棒の温度推定（温度計１本で推定）" style="left:76.33929%;top:5.74506%"></a>
<a href="part1/ch05/" aria-label="有限要素法（荷重から変形を計算）" title="有限要素法（荷重から変形を計算）" style="left:1.33929%;top:29.98205%"></a>
<a href="part3/ch02/" aria-label="振動解析（固有振動数を求める）" title="振動解析（固有振動数を求める）" style="left:26.33929%;top:29.98205%"></a>
<a href="part2/ch03/" aria-label="非定常熱解析（温度の変化を追う）" title="非定常熱解析（温度の変化を追う）" style="left:51.33929%;top:29.98205%"></a>
<a href="part5/ch00/" aria-label="データ同化（予測を観測で補う）" title="データ同化（予測を観測で補う）" style="left:76.33929%;top:29.98205%"></a>
<a href="part1/ch03/" aria-label="材料力学（力と変形）" title="材料力学（力と変形）" style="left:1.33929%;top:54.39856%"></a>
<a href="part3/ch01/#11-なぜ行ったり来たりするか" aria-label="運動方程式（力と加速度）" title="運動方程式（力と加速度）" style="left:26.33929%;top:54.39856%"></a>
<a href="part2/ch03/#31-熱をためる力" aria-label="熱の収支（入る熱と逃げる熱）" title="熱の収支（入る熱と逃げる熱）" style="left:51.33929%;top:54.39856%"></a>
<a href="part5/ch00/#3-真値と誤差を分けて考える" aria-label="測定誤差（測定値のばらつき）" title="測定誤差（測定値のばらつき）" style="left:76.33929%;top:54.39856%"></a>
<a href="part1/ch05/#54-ばねをつないで剛性行列を作る" aria-label="線形代数（連立方程式）" title="線形代数（連立方程式）" style="left:1.33929%;top:78.81508%"></a>
<a href="part3/ch01/#13-時間を追って解く" aria-label="微分・積分（変化率と積み重ね）" title="微分・積分（変化率と積み重ね）" style="left:38.83929%;top:78.81508%"></a>
<a href="part5/ch04/#2-4-本の計算で手計算する" aria-label="確率・統計（平均と分散）" title="確率・統計（平均と分散）" style="left:76.33929%;top:78.81508%"></a>
</div>
</div>

[図だけを拡大する](assets/learning-map.svg)

**下から上へ**、青は数学、緑は物理と計測、紫は解析手法、オレンジはものづくりの実例です。矢印は学んだ知識を次にどこで使うかを示します。

**金具の軽量化**では、使える材料の量を決め、荷重と固定位置をそろえます。有限要素法で変形を計算しながら、たわみを抑える材料の配置を探すのが[トポロジー最適化](part6/ch01.md)です。

金具の枠からは、片持ちはりで材料の残し方を学ぶ章に進みます。[L 形金具の変形を計算する演習](part1/ch10.md)もあります。

**桶の加熱実験**では、水に入った熱量から逃げた熱量を引き、水の熱容量で割ると、平均水温の変化が分かります。

温度計の読みを使って予測を補うときは、右隣の「データ同化」に進みます。

<details markdown="1">
<summary>図から読みたい章を探す（全 6 経路）</summary>

[桶の加熱・冷却実験と OpenModelica の比較を見る](part2/ch03_more.md)

<div class="study-net" markdown="1">

**構造力学の応用**

<div class="study-path" markdown="1">

[荷重とたわみ](part1/ch01.md)

<span>質量を考慮する</span>

[固有振動数](part3/ch01.md)

<span>停止後を調べる</span>

[工具の残留振動](part3/ch08.md)

</div>

<div class="study-path" markdown="1">

[金具の変形](part1/ch10.md)

<span>残す材料を選ぶ</span>

[トポロジー最適化](part6/ch01.md)

<span>条件を決める</span>

[剛性と材料配置](part6/ch03.md)

</div>

<div class="study-path" markdown="1">

[応力とひずみ](part1/ch03.md)

<span>降伏と比べる</span>

[塑性変形](part4/ch01.md)

<span>力を抜く</span>

[除荷後の残留変形](part4/ch02.md)

</div>

<div class="study-path" markdown="1">

[固有モード](part3/ch02.md)

<span>実物をたたく</span>

[打撃試験](part3/ch04.md)

<span>形を比べる</span>

[MACによる相関評価](part7/ch09.md)

</div>

**熱伝導解析とデータ同化の応用**

<div class="study-path" markdown="1">

[温度分布](part2/ch03.md)

<span>伸びを求める</span>

[熱膨張](part2/ch05.md)

<span>支え方を考える</span>

[主軸の熱変位](part2/ch07.md)

</div>

<div class="study-path" markdown="1">

[温度の予測](part2/ch03.md)

<span>観測を加える</span>

[温度計の値と統合](part5/ch00.md)

<span>繰り返し補正</span>

[カルマンフィルタの推定精度](part5/ch02.md)

</div>

</div>

</details>

<a id="実験や解析で気づいたことから次の問いへ"></a>

### 実験と解析の比較事例

<a id="桶の水温はなぜ途中で計算値を追い越した"></a>

#### 水槽加熱実験の温度予測誤差

![桶の底に貼ったシートヒーターと棒状温度計](part2/fig/ch03/cup_home.jpeg)

定格 15 W のヒーターで桶を温め、35 分間に水温を 15 回測りました。10 分後の計算値は実測より 1.10 ℃高く、35 分後は 0.83 ℃低くなりました。

**原因を調べたいとき**は、ヒーターを切った状態で熱がどう逃げるかにも注目します。

[加熱実験と自然冷却の記録を見る](part2/ch03_more.md)

**測っていない場所の温度を知りたいとき**は、棒の例に移ります。温度計が 1 本でも、熱の伝わり方を使えば、ほかの位置の温度を推定できます。

[棒の温度分布を推定する](part5/ch00.md)

<a id="工作機械の-x-軸に停止を指令したら工具もすぐに止まる"></a>

#### 工作機械の送り軸停止後の残留振動

![送り軸のテーブル、軸継手とボールねじの位置](part3/fig/ch08/feed_parts.svg)

X 軸を 10 mm 動かすシミュレーションでは、指令が止まった後も工具が動きます。テーブルの位置を変えても、同じ周波数の振動を抑えればよいでしょうか。

[揺れ方の違いを学ぶ](part3/ch02.md) → [アニメーションで指令と工具の動きを比べる](part3/ch08.md)

初めての方は、[棚板の計算](part1/ch01.md)から始めてください。[13 週間の学習計画](plan.md)には、週末に作って測る課題があります。

<a id="計算で見える現象"></a>

## 解析事例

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

<a id="自分で計算する"></a>

## 計算環境と実行手順

読むだけなら、何も入れなくて大丈夫です。プログラムと FrontISTR の入力、動かし方は [GitHub]({{REPO}}) にあります。

例題の材料の値は、説明のために決めたものです。設計にそのまま使わないでください。
