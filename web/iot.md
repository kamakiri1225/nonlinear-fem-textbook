# IoTデバイス

M5Stack の AtomS3 Lite で温度を読み、USBでパソコンに送ります。使うセンサーに合わせて、配線とプログラムを選んでください。

<div class="chapters">
<a href="../ds18b20/"><img src="../assets/iot/5.png" alt="抵抗とセンサーの配線"><strong>デジタル温度計の製作</strong><span>DS18B20 と抵抗１本で温度を読む →</span></a>
<a href="../max31856/"><img src="../assets/iot/19.png" alt="熱電対と変換基板"><strong>MAX31856の構築</strong><span>熱電対の温度をグラフに表示し、CSVに保存する →</span></a>
</div>

![DS18B20と熱電対で異なる信号経路](assets/iot/2.png)

DS18B20 は温度をデジタル信号で出力します。熱電対が出力するのは微小な電圧です。MAX31856 が端子付近の温度を使って補正し、熱電対の種類に応じて測温部の温度を求めます。

[実験による妥当性確認へ](practice.md)
