# 双唱片 · 切口 / 残差

**[打开双唱片播放器](https://topoftree.github.io/gpt-contemporary-classical-/duo/Records-Residual.html)**

下载 [Records-Residual.html](https://github.com/topoftree/gpt-contemporary-classical-/raw/refs/heads/main/duo/Records-Residual.html) 后用浏览器打开。单文件已嵌入两张唱片的音乐、封面、字体和图谱，可离线播放。

左右滑动封面或点按 A、B 切换唱片。点按封面播放或暂停，轻触图谱跳听。切换时两张唱片各自保留播放位置。

- A 面《切口》使用仓库内的 [单曲页面](../incision/Incision.html)，时长 04:08。
- B 面《残差》使用荧光黄黑封面和频谱点云，时长 04:36。打开页面时默认选中这一面。

## 文件与重建

页面结构见 [template.html](template.html)，视觉样式见 [sides.css](sides.css)。[player.js](player.js) 负责播放、动画和换片，[spectrum.js](spectrum.js) 根据 B 面频谱与事件表绘制图谱。B 面的数据和媒体位于 [assets](assets/)。

在本目录执行以下命令即可重建 HTML、离线 ZIP 并校验资源。只需要 Python 3 标准库。

```sh
python3 build.py
python3 check.py
```

钢琴采样取自 Alexander Holm 的 [Salamander Grand Piano V3](https://archive.org/details/SalamanderGrandPianoV3)，按 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) 使用，经滤波、变调、颗粒处理与频谱重构。字形子集使用 [Noto Sans CJK SC](OFL.txt) 和 [Noto Serif CJK SC](../incision/src/OFL.txt)。
