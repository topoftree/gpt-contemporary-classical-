# 冰下有钟 II · 切口 / INCISION

预置钢琴、击弦机与固定电子声部　·　4 分 08 秒

[下载交互式图形乐谱](https://github.com/topoftree/gpt-contemporary-classical-/raw/refs/heads/main/Incision.html)　·　[下载 MP3](https://github.com/topoftree/gpt-contemporary-classical-/raw/refs/heads/main/Incision.mp3)　·　[浏览源码与复现说明](src/README.md)

<img src="src/cover.jpg" alt="冰下有钟 II · 切口，唱片封面" width="360">

下载 `Incision.html` 后用浏览器打开，即可离线播放。音频和封面已嵌入文件。图谱的八行各长 31 秒，点击任意位置可以跳听。竖向的白缝标出 42 处静默。

在 02:04，倒放的钟声逼近顶点，音乐与房间的回声一同消失。2.36 秒后，一枚琴槌归位。直到 03:48，才听见唯一一次正向的低钟。

## 源码

- [score.py](src/score.py) 编排八段音乐与静默窗口。
- [engine.py](src/engine.py) 和 [incision.py](src/incision.py) 合成声部、混音并输出录音。
- [play.py](src/play.py) 和 [listener.js](src/listener.js) 生成图谱并同步播放位置。

钢琴与机械声取自 Alexander Holm 的 [Salamander Grand Piano V3](https://archive.org/details/SalamanderGrandPianoV3)，按 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) 使用。录音对采样做了变调、包络处理、颗粒化、倒放与频谱重构。
