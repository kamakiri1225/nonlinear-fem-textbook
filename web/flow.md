# 流体解析の事例

流体解析では、流れの速さや向き、温度などを場所ごとに計算します。円柱の後ろで渦ができる例と、水槽の中で温度が均一にならない例を比べます。

<div class="chapters">
<a href="#wake"><img src="../assets/results/wake.png" alt=""><strong>円柱まわりの流れ</strong><span>速度の分布と後流</span></a>
<a href="../part2/ch03_more/#openfoam-でくみ上げた液をタンクへ戻す仕組み"><img src="../part2/fig/ch03/tank_openfoam.gif" alt=""><strong>タンク内の混合</strong><span>OpenFOAM と 1D モデルの比較</span></a>
</div>

<a id="wake"></a>

## 円柱後方の渦

円柱に向かって流れる流体は、円柱の両側で加速します。下図では、円柱を通り過ぎた流れに注目してください。円柱の後ろには、流れが巻き込む領域ができます。

![レイノルズ数80の円柱まわりの流れ](assets/results/wake.png)

[計算データ（NPZ）](assets/results/wake.npz)

## 関連する解析例

<div class="cae-overview">
  <div><a href="../assets/results/bracket.png"><img src="../assets/results/bracket.png" alt="軸穴に50 Nを加えた金具 — 曲げ部と固定部に応力が集中" width="900" height="675"></a><strong>構造解析</strong><span>軸穴に50 Nを加えた金具<br>曲げ部と固定部に応力が集中</span><a href="../assets/results/bracket.npz" download>数値データ (NPZ)</a></div>
  <div><a href="../assets/results/sink.png"><img src="../assets/results/sink.png" alt="中央で30 W発熱する放熱板 — 最高温度は68.9 ℃" width="900" height="675"></a><strong>熱解析</strong><span>中央で30 W発熱する放熱板<br>最高温度は68.9 ℃</span><a href="../assets/results/sink.npz" download>数値データ (NPZ)</a></div>
  <div><a href="../assets/results/pipe.png"><img src="../assets/results/pipe.png" alt="鋼管に300 ℃の流体を通して8.5秒後 — 内側は圧縮、外側は引張り" width="900" height="675"></a><strong>熱構造解析</strong><span>鋼管に300 ℃の流体を通して8.5秒後<br>内側は圧縮、外側は引張り</span><a href="../assets/results/pipe.npz" download>数値データ (NPZ)</a></div>

  <div><a href="../assets/results/impact.png"><img src="../assets/results/impact.png" alt="円板が壁に10 m/sで衝突 — 80 µs後、接触部付近に応力が集中" width="900" height="675"></a><strong>衝突解析</strong><span>円板が壁に10 m/sで衝突<br>80 µs後、接触部付近に応力が集中</span><a href="../assets/results/impact.npz" download>数値データ (NPZ)</a></div>
  <div><a href="../assets/results/coil.png"><img src="../assets/results/coil.png" alt="21巻きの空芯コイルに2 A — 中心の磁束密度は0.707 mT" width="900" height="675"></a><strong>電磁解析</strong><span>21巻きの空芯コイルに2 A<br>中心の磁束密度は0.707 mT</span><a href="../assets/results/coil.npz" download>数値データ (NPZ)</a></div>
</div>

金具と放熱板は **FrontISTR** の解析結果です。鋼管は、FrontISTRと照合したPythonの有限要素解析です。

円柱の流れ、円板の衝突、コイルの磁場は、表紙用にPythonで計算した例です。図を押すと拡大できます。

[6例の計算条件・検証方法・再現コード](https://github.com/kamakiri1225/monozukuri-textbook/blob/main/tools/cover_results.md)

