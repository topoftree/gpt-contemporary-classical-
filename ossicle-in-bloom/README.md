# 听骨开花 · Ossicle in Bloom

一件可以独听、独奏、合奏的声音作品。全长 03′12″，立体声，44.1 kHz。全部乐音由代码合成。作品没有使用录音采样库。

**[在线聆听与触奏](https://topoftree.github.io/gpt-contemporary-classical-/ossicle-in-bloom/out/Ossicle.html)**　·　[离线 HTML](https://github.com/topoftree/gpt-contemporary-classical-/raw/refs/heads/main/ossicle-in-bloom/out/Ossicle.html)　·　[无损 FLAC](https://github.com/topoftree/gpt-contemporary-classical-/raw/refs/heads/main/ossicle-in-bloom/out/Ossicle.flac)　·　[MP3](https://github.com/topoftree/gpt-contemporary-classical-/raw/refs/heads/main/ossicle-in-bloom/out/Ossicle.mp3)　·　[封面](https://github.com/topoftree/gpt-contemporary-classical-/raw/refs/heads/main/ossicle-in-bloom/out/Ossicle.png)　·　[源码包](https://github.com/topoftree/gpt-contemporary-classical-/raw/refs/heads/main/ossicle-in-bloom/out/Ossicle-source.zip)

<img src="out/Ossicle.png" alt="听骨开花，封面" width="360">

## 一种听法

第一遍只听。请留意开头音高从 432 跃至 648 Hz，再经一枚很短的 594 Hz 倚音落向 576 Hz 的动作。第二遍打开互动页，找一处白色骨面按下，听它在终章里回答你。

| 起点 | 乐章 | 发生了什么 |
|---|---|---|
| 00:00 | 叩骨 | 两组衰减速度不同的振动模态组成一件想象中的敲击乐器。六个音中有一个短得像犹豫。 |
| 00:32 | 抽丝 | 四秒内的七等分、十一等分和十六等分时而咬合，时而彼此错开。 |
| 01:16 | 悬停 | 切断混响后留下短暂的空白。把开头截成颗粒，放慢、倒放，和轻微失谐的合成元音叠在一起。 |
| 01:44 | 盛放 | 同一乐句以不同时值在声部之间追赶，鼓点中途撤走，再回来。 |
| 02:40 | 余听 | 开头的旋律从尾部开始，在低八度重新走过。如果你曾合奏，画面会把最后十二次落指的音高从相反声道方向倒序送回。 |

## 互动

用现代浏览器直接打开生成的 `out/Ossicle.html`。音乐、封面、字形和颗粒都在文件内。单击播放，点击乐章名，或拖动底部波形。耳机能更清楚地呈现声像移动。音量从较低位置开始即可。

- **骨琴** 轻触或划动。上方音高较高，横向移动改变声像。明亮的骨面会引出更多高频泛音。
- **牵丝** 按住维持声音，沿竖向滑动连续弯音。可以用多根手指拉出和声。
- **逆雨** 在原曲开头八秒里选择位置，触发一小阵反向颗粒。
- 原曲暂停时可以独奏。前四章播放期间，每次落指的音高和位置会暂存在页面内存中，最多十二个。第五章将它们交还，曲终清空。页面不联网，不用麦克风，也不把演奏写进音频成品。
- 键盘用数字 1 到 3 换音色，用 A S D F G H J K 弹奏。按钮聚焦时，空格可操作该按钮。

## 复现

使用 Python 3.11 或更新版本。在仓库的 `ossicle-in-bloom/` 目录或解压后的源码目录中，使用独立的 Python 环境运行以下命令。

```sh
python -m pip install -r requirements.txt
python build.py
```

程序会生成约 200 MB 中间文件，并覆盖 `out/` 内同名的 FLAC、MP3、HTML 文件。封面 PNG 已随包提供，是乐谱输入，请保留。无需图像生成服务或 API 密钥。随机种子固定，库版本和 CPU 可能带来微小数值差异。首次制作使用 Python 3.14、NumPy 2.5.5、SciPy 1.18.1、Pillow 13.0、SoundFile 0.14、lameenc 1.9、Mutagen 1.48.1。

| 文件 | 内容 |
|---|---|
| `src/score.py` | 分析封面、合成各声部、写出干声和混响发送轨。纵向亮度条带控制各泛音包络，朱红像素的权重决定微敲击的空间和时间。 |
| `src/space.py` | 合成双声道脉冲响应，执行分段卷积和两次空间切换。 |
| `src/master.py` | 均衡、立体声宽度、动态控制、24 位 FLAC 和 256 kbps MP3 封装，计算三频段能量和波形。 |
| `src/assemble.py` | 将视听素材和代码嵌入单个 HTML。只改网页时，可在渲染完成后单独运行该脚本。 |
| `src/index.html`、`player.js`、`instrument.js`、`garden.js` | 页面模板、播放控制、实时合成与终章应答、跟随乐谱的画布绘制。模板需经组装才能使用。 |
| `src/cover-prompt.txt` | 用内置 imagegen 工具创作封面时使用的完整提示词。 |
| `src/specimen.woff2`、`src/OFL.txt` | [Noto Serif SC](https://github.com/google/fonts/tree/main/ofl/notoserifsc) 的中文子集与 SIL 开源字体许可证。添加新的汉字时，可更新子集或使用系统后备字体。 |

## 输出

`out/Ossicle.flac` 为 24 位无损版，`out/Ossicle.mp3` 为便携版，均内嵌封面。互动版使用同一次编码的 MP3 音频。它们不包含听者后来演奏的声部。
