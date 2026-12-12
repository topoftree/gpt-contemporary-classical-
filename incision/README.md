# 冰下有钟 II · 切口（余音版） / INCISION

预置钢琴、击弦机与固定电子声部　·　4 分 08 秒

**[在线聆听与交互式图谱](https://topoftree.github.io/gpt-contemporary-classical-/incision/Incision.html)**

[离线版 ZIP](https://topoftree.github.io/gpt-contemporary-classical-/incision/Incision-offline.zip)　·　[下载单文件 HTML](https://github.com/topoftree/gpt-contemporary-classical-/raw/refs/heads/main/incision/Incision.html)　·　[下载 MP3](https://github.com/topoftree/gpt-contemporary-classical-/raw/refs/heads/main/incision/Incision.mp3)　·　[源码与复现说明](src/README.md)

<img src="src/cover.jpg" alt="冰下有钟 II · 切口，唱片封面" width="360">

轻点图谱的任意位置即可跳听。八行图谱各长 31 秒，浅色渐变标出 41 处停顿。想离线收听，可以解压 ZIP，用浏览器打开其中的 `index.html`。音频和封面均已内嵌。

在 02:04，四层倒放的钟声抵达顶点。接下来的 2.36 秒，高音先散去，低音还在振动，随后传来一枚琴槌归位的声音。直到 03:48，才听见唯一一次正向的低钟。曲尾保留了原来的突然截断。

## 源码

- [score.py](src/score.py) 编排八段音乐与停顿。
- [engine.py](src/engine.py) 和 [incision.py](src/incision.py) 合成声部、混音并输出录音。
- [play.py](src/play.py) 和 [listener.js](src/listener.js) 生成图谱并同步播放位置。

在仓库的 `incision/` 目录运行 `python3 src/play.py --mp3 Incision.mp3`，即可用随附的 MP3 重新生成 `src/render/Incision.html`。

钢琴与机械声取自 Alexander Holm 的 [Salamander Grand Piano V3](https://archive.org/details/SalamanderGrandPianoV3)，按 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) 使用。录音对采样做了变调、包络处理、颗粒化、倒放与频谱重构。

