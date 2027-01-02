# OpenLB のインストールと格子ボルツマン法の特徴

このページでは、Windows 上で OpenLB を動かし、平行な板の間の流速を求める手順を紹介します。

「流体解析のソフトを入れたけれど、どれを実行すれば計算できたと分かるのか」。初めての方は、画面に表示される文字だけでは判断しにくいかもしれません。

まず格子ボルツマン法が得意な計算を図で説明します。その後、配布ファイルの展開から、計算結果を自分で確かめるところまで進みます。

## １　格子ボルツマン法の利点と適用範囲

![左右の領域内で並行して計算し、境界を横切る分布を隣に渡す模式図](assets/openlb/parallel.svg)

流れの中に小さなマス目を置きます。各点には、右へ進む量や左へ進む量など、向きごとの流体の分布があります。

1. **衝突**　各点が自分の持つ分布から、次に各方向へ送る量を計算します。別の点の計算が終わるのを待たずに進められます。
2. **並進**　各点が隣へ分布を渡します。図で色の違う領域を別々の計算機が担当すると、境界をまたぐ分布を交換します。

この繰り返しが格子ボルツマン法（LBM）です。規則的な計算を多数の点で同時に進められるため、GPU や複数の CPU を利用しやすい手法です。

時間を１刻みずつ進めるので、流れの立ち上がりも追えます。

格子上で壁を指定できる点も利点です。ただし、曲面を階段状に近似すると壁の位置に誤差が生じます。

細かい格子ほどメモリも必要です。標準的な弱圧縮性 LBM で非圧縮流れを近似する場合は、流速を格子上の音速より十分小さくします。

## ２　Ubuntu の準備

OpenLB は C++ のライブラリです。ここでは Ubuntu 24.04、g++ 13.3、CPU 直列で計算します。すでに Ubuntu を使える方は、Ubuntu のコマンドから始められます。

Windows で初めて WSL を使う場合は、管理者権限で PowerShell を開いて次を実行します。

[Microsoft の WSL 導入手順](https://learn.microsoft.com/ja-jp/windows/wsl/install)に従い、再起動後に Ubuntu のユーザー名とパスワードを設定します。

```powershell
wsl --install -d Ubuntu-24.04
```

以降は **Ubuntu の端末** で実行します。次の最初の２行でコンパイラと作図環境を準備し、最後に g++ が12以上であることを確認します。

```bash
sudo apt update
sudo apt install build-essential unzip python3-numpy python3-matplotlib python3-pil fonts-noto-cjk
g++ --version
```

## ３　OpenLB 本体と教材の配置

[OpenLB の配布ページ](https://www.openlb.net/download/)の「1.9 – 0」から olb-1.9r0.tgz を、[この講座の教材](assets/openlb/book.zip)から book.zip を取得します。

Ubuntu で次を実行すると作業用フォルダーが開きます。ダウンロードした２ファイルをそこへコピーします。Linux の場合はファイル管理画面で同じ場所に置いてください。

```bash
mkdir -p ~/lbm-study
cd ~/lbm-study
explorer.exe .
```

同じ端末で次を実行します。教材の Makefile は、３階層上にある OpenLB 本体を参照します。展開先を変えずに進めてください。

```bash
tar xzf olb-1.9r0.tgz
cd olb-1.9r0
unzip ../book.zip -d examples
```

```text
olb-1.9r0/
├── config.mk             コンパイル設定
├── src/                  OpenLB 本体
└── examples/book/
    ├── lab/lab.cpp       流速と温度の計算
    ├── eddy/eddy.cpp     渦の減衰の計算
    ├── plot.py           グラフ
    └── animate.py        アニメーション
```

**作図だけを試す場合**　展開直後に `(cd examples/book && python3 animate.py)` を実行します。手順４と５は再計算する方向けです。

## ４　ビルドと動作確認

コンパイラの最適化を教材と同じ O2 に合わせ、ライブラリと教材を順番にビルドします。ZIP には比較用の計算済みデータが入っています。新しい計算結果と混同しないように、初回だけ reference フォルダーへ移します。

```bash
sed -i 's/-O3/-O2/' config.mk
make -j4 core
make -j4 dependencies
cd examples/book
mkdir -p reference/lab reference/eddy
mv lab/*.csv reference/lab/
mv eddy/*.csv reference/eddy/
(cd lab && make && ./lab)
head -3 lab/bgk.csv
wc -l lab/bgk.csv
```

計算に成功すると、bgk.csv は見出しを含めて2161行になります。最初の２点は下壁から0.5、1.5離れた位置です。末尾の桁は計算環境によって変わります。

```text
step,y,u
100,0.5,0.000893681094798
100,1.5,0.00238248665778
```

配布物 olb-1.9r0.tgz では起動時に 1.8r1 と表示されました。版を確認するときは展開元のファイル名と CITATION.cff も確認してください。

## ５　計算結果の可視化

同じ examples/book で、３次元の渦を計算し、グラフと GIF を出力します。

```bash
(cd eddy && make && ./eddy)
python3 animate.py
```

![rise.gif の出力例。壁近くの流速は小さく、中央の流速が上がっていく](assets/openlb/rise.gif)

矢印の長さが右向きの流速です。時間がたつと中央の矢印が長くなり、先端が破線の定常解に近づきます。ここまでで、計算から作図までを確認できました。

|出力|内容|
|---|---|
|lab/bgk.csv、trt.csv、control.csv|流速分布と衝突モデルの比較|
|lab/heat.csv、wall.csv|流体と固体の温度|
|eddy/eddy0.csv ～ eddy2.csv|渦の運動エネルギー|
|rise.gif、transfer.gif|流れの立ち上がりと熱の移動|

[次の講座　分布関数から流速を求める方法](lbm.md)
