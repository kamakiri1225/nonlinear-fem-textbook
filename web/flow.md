# 流体解析

このページでは、流れの理論を学び、計算結果が妥当かを自分で確かめる手順を紹介します。

流れのアニメーションを見て、速さや温度が正しいか判断に迷ったことはありませんか。

まず、手計算で流速を求められる平行平板流で誤差を確かめます。次に熱の移動を追い、最後に計算モデルによる違いを比較します。

## 格子ボルツマン法の演習

<div class="chapters">
<a href="../openlb/"><img src="../assets/openlb/parallel.svg" alt=""><strong>01　OpenLB のインストール</strong><span>格子ボルツマン法の利点と動作確認</span></a>
<a href="../lbm/"><img src="../assets/openlb/grid.svg" alt=""><strong>02　格子ボルツマン法の基礎</strong><span>分布関数から流速を計算する手順</span></a>
<a href="../channel/"><img src="../assets/openlb/startup.png" alt=""><strong>03　非圧縮流れの近似</strong><span>平行平板間の定常解と始動流の検証</span></a>
<a href="../thermalflow/"><img src="../assets/openlb/wall.png" alt=""><strong>04　熱流体解析と固体熱伝導の連成</strong><span>流体から壁へ移った熱量の計算</span></a>
<a href="../models/"><img src="../assets/openlb/eddy.png" alt=""><strong>05　衝突モデルと乱流モデル</strong><span>BGK・TRT と２種類の渦粘性モデル</span></a>
</div>

## 流れの可視化と設計事例

円柱の例では流速の分布を、タンクの例では混合による温度のばらつきを読み取ります。以下は OpenLB 演習とは別の計算です。

<div class="chapters">
<a href="#wake"><img src="../assets/results/wake.png" alt=""><strong>円柱まわりの流れ</strong><span>速度の分布と後流</span></a>
<a href="../part2/ch03_more/#openfoam-でくみ上げた液をタンクへ戻す仕組み"><img src="../part2/fig/ch03/tank_openfoam.gif" alt=""><strong>タンク内の混合</strong><span>OpenFOAM と 1D モデルの比較</span></a>
</div>

<a id="wake"></a>

## 円柱後方の渦

円柱に向かって流れる流体は、円柱の両側で加速します。下図では、円柱を通り過ぎた流れに注目してください。円柱の後ろには、流れが巻き込む領域ができます。

![レイノルズ数80の円柱まわりの流れ](assets/results/wake.png)

[Python の計算データ（NPZ）](assets/results/wake.npz)
