# 冰下有钟 II · 切口（第三版 · 空拍） / INCISION

预置钢琴、击弦机与固定电子声部　·　4 分 08 秒

**[在线聆听与交互式图谱](https://topoftree.github.io/gpt-contemporary-classical-/incision/Incision.html)**

[离线版 ZIP](https://topoftree.github.io/gpt-contemporary-classical-/incision/Incision-offline.zip)　·　[下载单文件 HTML](https://github.com/topoftree/gpt-contemporary-classical-/raw/refs/heads/main/incision/Incision.html)　·　[下载 MP3](https://github.com/topoftree/gpt-contemporary-classical-/raw/refs/heads/main/incision/Incision.mp3)　·　[源码与复现说明](src/README.md)

<img src="src/cover.jpg" alt="冰下有钟 II · 切口，唱片封面" width="360">

轻触封套，黑胶唱片会向右滑出并旋转。再次轻触唱片或时间即可暂停，重新点按会从原位置继续。点击八行图谱中的任意位置可以跳听。离线收听时，解压 ZIP 并用浏览器打开 `index.html`。

全曲保留 39 处余音和 3 处数字静默。02:04，四层倒放钟声正要汇合时，声音突然消失。2.36 秒后，传来琴槌归位的声音。直到 03:48，才听见唯一一次正向敲响的低钟。

## 源码

- [score.py](src/score.py) 编排八段音乐与停顿。
- [engine.py](src/engine.py) 和 [incision.py](src/incision.py) 合成声部、混音并输出录音。
- [play.py](src/play.py) 和 [listener.js](src/listener.js) 生成图谱并同步播放位置。

在仓库的 `incision/` 目录运行 `python3 src/play.py --mp3 Incision.mp3 --out src/render/Incision.html`，即可用随附的 MP3 重新生成 `src/render/Incision.html`。

钢琴与机械声取自 Alexander Holm 的 [Salamander Grand Piano V3](https://archive.org/details/SalamanderGrandPianoV3)，按 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) 使用。录音对采样做了变调、包络处理、颗粒化、倒放与频谱重构。

