# 冰下有钟 II · 切口（第三版 · 空拍） / INCISION III

预置钢琴、击弦机与固定电子声部。八个连续段落，各长 31 秒，全曲 4 分 08 秒。

## 听三次截断

在第一个截断到来前，先听 23 次乐器停下后留下的声音。第 24 次，四层倒放钟声从两侧收向中央，所有声音在即将汇合时消失。

| 开始 | 结束 | 时长 | 听点 |
| --- | --- | --- | --- |
| 02:04.000 | 02:06.360 | 2.360 秒 | 原本该落下的一击被留空。听琴槌回落、踏板松开，然后是 D、降 E、A、降 A。 |
| 03:33.918 | 03:34.640 | 0.722 秒 | 快慢两条线同时截断。四次短击按 0、3、13、31 的节奏依次展开，余响越来越长。 |
| 04:07.018 | 04:08.000 | 0.982 秒 | 03:48 才听到唯一一次正向敲响的低钟。最后六个琴音从中央散向两侧，在振动中停止。 |

39 处普通停顿保留乐器的衰减和空间反射。3 处截断用 2.5 至 4 毫秒的半余弦窗消除接缝爆音，随后左右声道均归零。每次重新起音都从清空的混响和滤波器状态开始。检查精确的数字静默请使用 FLAC，MP3 有损编码在截断边缘可能留下很微弱的信号。

## 离线渲染

在本说明所在的目录运行。推荐 Python 3.10 或更高版本。安装依赖后可离线制作，所需的 181 个 Ogg 采样均已附带。

```sh
python -m pip install -r requirements.txt
python -m pip install imageio-ffmpeg  # 已有带 libmp3lame 的 FFmpeg 时可省略
python incision.py --mp3
python play.py --input render
```

在 `render/` 中得到带封面的 48 kHz、24 位立体声 FLAC、320 kbps MP3、两份 CSV 和自带音频的 `Incision-III.html`。只需无损母带时执行 `python incision.py` 即可。不同的依赖版本和平台可能造成细微采样差异。

## 读谱

- `score.py` 的 one 到 eight 编排八段音乐。CUTS 列出 42 处停顿，SPLICES 标记其中三次总截断以及各自的消爆音窗长。
- `score.csv` 列出 1,627 个事件，时间以秒计。MIDI 音高 69 对应 440 Hz，小数表示微分音。pan 从 −1 到 1 对应左至右，end_midi 表示滑音终点。事件的谱面时值可以越过截断点。
- `rests.csv` 的 release 表示自然收声，silence 表示截断。浅灰竖线标出余音起点，两条竖线间的空白标出静默。点击图谱下方的三个时间标记可从对应截断的前 8 秒听起。
- `engine.py` 合成乐器、安排声像、模拟两层空间。倒放钟声的振动模式、琴弦颗粒和击弦机械声由固定种子控制。`incision.py` 处理总音量、截断、峰值控制和文件输出。
- `play.py` 将 `deck.html`、`listener.css`、`listener.js`、两份 CSV、音轨、图片和字体打包成单个 HTML 文件。生成网页只需 Python 标准库。
- `regular.woff2` 和 `bold.woff2` 为 Noto Serif CJK SC 的字形子集，许可见 [OFL.txt](OFL.txt)。字体和许可均已嵌入离线页面。
- `pressing.webp` 包含唱片刻纹和纸标，随播放以每分钟 33⅓ 转旋转。`reflection.webp` 是独立的反光层，跟随盘面倾角变化。系统启用减少动态效果时，页面直接切换静态位置。
- 在本目录运行 `python3 play.py --mp3 ../Incision.mp3 --out ../Incision.html --zip ../Incision-offline.zip`，可用仓库附带的录音重建网页和离线包。
- `cover.jpg` 为沿用的封面，`cover-prompt.txt` 保存封面提示词。

## 采样署名

Alexander Holm, *Salamander Grand Piano V3*, Yamaha C5. The included Ogg files are an unmodified selection from the Ogg Vorbis distribution. The recording uses transposition, re-enveloping, filtering, amplitude modulation, granular processing, partial resynthesis, reversal and original synthesis.

- Source: https://archive.org/details/SalamanderGrandPianoV3
- Sample license: Creative Commons Attribution 3.0 Unported, https://creativecommons.org/licenses/by/3.0/
