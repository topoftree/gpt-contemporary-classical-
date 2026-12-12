# 冰下有钟 II · 切口（余音版） / INCISION

为预置钢琴、击弦机与固定电子声部而作。八个连续段落，各 31 秒，总长 4 分 08 秒。钢琴与机械部件来自采样，预置效果和金属共振均由代码模拟。

第一版开头的四次触键发生在 0、3、13、31 个时间单位上。这里让 31 成为每段的长度，四个落点会变成琴槌、噪声和短促的切口。在 02:04，四层倒放的钟声抵达顶点。接下来的 2.36 秒里没有新的敲击，钟的高频先散去，低音和房间里的回声逐渐消退，随后一枚琴槌归位。约 02:08，钢琴才第一次把 D5、E♭5、A4、A♭5 按原来的节奏完整奏出。唯一一次正向的低钟敲击在 03:48。终止处突然截断是乐谱的一部分。

## 渲染

在本说明所在的目录运行以下命令，使用 Python 3.10 或更高版本。建议至少有 1 GB 可用内存。

```sh
python -m pip install -r requirements.txt
python incision.py
```

原谱所需的 181 个 Ogg 采样均在 `ogg/` 中。依赖装好后，合成过程可以离线运行。默认输出到 render 目录，包含带封面的 48 kHz、24 位双声道 FLAC 和两份 CSV。用 --out 指定其他目录。运行 python incision.py --score-only 可单独生成事件表。运行 python incision.py --mp3 可同时生成 320 kbps MP3，需要系统已有 FFmpeg，或另行安装 imageio-ffmpeg。库版本和平台差异可能造成极轻微的采样差异。

## 生成交互式图形乐谱

在 `src` 目录运行 `python play.py`，会用同目录的两份 CSV、`cover.jpg`、`listener.js` 和 `render/Incision.mp3` 生成 `render/Incision.html`。这一步只需要 Python 标准库。

修改乐谱后，可以连同新音轨一起生成图谱。

```sh
python -m pip install imageio-ffmpeg  # 系统已有 FFmpeg 时可跳过
python incision.py --mp3
python play.py --input render
```

## 读谱

- score.py 中的 one 至 eight 是八段，CUTS 依次列出 41 处停顿和曲尾的截断。两版的音符和停顿时长相同。
- score.csv 记载 1,627 个事件。时间和时值以秒为单位，音高以 MIDI 音符编号表示，69 对应 440 Hz。小数表示微分音。pan 从 −1 到 1 依次为左至右。end_midi 表示滑音终点。对机械敲击，音高列用来选取键位，colour 表示变速的半音数。
- rests.csv 记录各停顿的起止时间。图谱里的浅色渐变表示余音，末尾实色白缝表示截断。
- engine.py 里的 articulate 控制各声部收声的速度。琴弦从采样当前位置继续衰减，弓擦和颗粒声先收住。backwards 延续倒放钟声的各个振动模式，维持相位和拍频，高频衰减得更快。room_loss 在停顿期间加快旧回声的衰减，新发出的音仍有完整的空间感。只有 04:07.018 处保留原版的整体截断。
- engine.py 从真实钢琴频谱提取局部峰值，重建会逐渐分裂的延音。cloud 逐粒读取并移动琴弦录音。bolt 通过非谐振幅调制模拟硬物和琴弦的接触。action、pedal 使用单独录制的机械声。reverse 或 bell 对应倒放和正放的合成钟体。随机种子固定。
- 修改音高或力度可能用到额外的钢琴采样。若遇缺少文件的提示，可从以下来源的 Ogg Vorbis 版本补充对应文件。程序不会自动联网。
- cover.jpg 为内嵌封面，cover-prompt.txt 保存最终提示词。

## 采样署名

Alexander Holm, *Salamander Grand Piano V3*, Yamaha C5. The included Ogg files are an unmodified selection from the Ogg Vorbis distribution. The recording uses transposition, re-enveloping, filtering, amplitude modulation, granular processing, partial resynthesis, reversal and original synthesis.

- Source: https://archive.org/details/SalamanderGrandPianoV3
- Sample license: Creative Commons Attribution 3.0 Unported, https://creativecommons.org/licenses/by/3.0/
