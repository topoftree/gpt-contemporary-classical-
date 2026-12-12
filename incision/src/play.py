from pathlib import Path
import argparse, csv, base64

HERE=Path(__file__).resolve().parent
cli=argparse.ArgumentParser(description='Generate the self-contained interactive score for Incision.')
cli.add_argument('--input',type=Path,default=HERE,help='Directory with score.csv and rests.csv')
cli.add_argument('--mp3',type=Path,default=HERE/'render'/'Incision.mp3')
cli.add_argument('--out',type=Path,default=HERE/'render'/'Incision.html')
args=cli.parse_args()
def data(path):
    return base64.b64encode(Path(path).read_bytes()).decode()
def rows(path):
    with open(args.input/path,encoding='utf-8-sig') as f:
        return list(csv.reader(f))[1:]
score=rows('score.csv')
holes=[(float(a),float(b)) for a,b in rows('rests.csv')]
chapters=[
 ('裂口','钢琴砸出一簇紧挨的音。低音在琴箱里慢慢散开，琴槌在远处回落。'),
 ('空键','踏板和击弦机占据前景。短音越来越密，按键的动作和琴弦的声音逐渐错开。'),
 ('分裂的 A','同一个音从六条路滑开。相邻的频率在两耳间忽明忽暗。'),
 ('反向的钟','倒放的余响从四周逼近。02:04，全曲正中，敲击的位置空了出来。'),
 ('空拍','四层钟声在空拍里渐弱，高音先散，低音留得最久。2.36 秒后，一枚琴槌归位。D、降 E、A、降 A，原曲的四个音终于聚到一起。'),
 ('十二个音','十二音序列轮流落在琴键、制音弦和模拟的硬物上。听它怎样越跑越快。'),
 ('黑块','低处的短击向前挤压，高处的亮点却越走越慢。两条线一同停下，余音还在。'),
 ('敲响','03:48，低钟终于正向敲响。最后一个和弦还在振动，录音就被切开了。')]
def clock(t):return '%02d:%02d'%(t//60,t%60)
s='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>冰下有钟 II · 切口（余音版） / INCISION</title><style>
*{box-sizing:border-box}html{background:#f1eadb;color:#151512;font:16px/1.65 system-ui,sans-serif}
body{max-width:930px;margin:auto;padding:clamp(14px,4vw,40px) clamp(15px,4vw,36px) 50px}
header{display:grid;grid-template-columns:minmax(0,38%) 1fr;align-items:end;gap:clamp(13px,4vw,42px)}
header img{width:100%;height:auto}h1,h2,p{margin:0}h1{font-size:clamp(26px,6vw,69px);line-height:1.03;font-weight:950;letter-spacing:-.04em}
em{display:block;font-size:clamp(31px,10.4vw,110px);font-style:normal;line-height:1.15}
header small{display:block;margin:0 0 1.1em;letter-spacing:.24em}
small,time,b{font:600 13px/1.45 monospace;letter-spacing:.04em}
.rule{height:clamp(7px,1.4vw,14px);margin-top:14px;background:#f33b0a}
nav{margin:16px 0 8px;position:sticky;top:0;background:#f1eadb;z-index:5;padding:9px 0 10px;border-bottom:1px solid}
audio{width:100%;height:46px;display:block;color-scheme:dark}
p{font-size:14px;color:#39352d;margin:10px 0 4px}
p.guide{font-weight:600}article{padding:21px 0 17px;border-bottom:1px solid #847d70}
h2{display:flex;gap:14px;align-items:baseline;font-size:21px;line-height:1.3}
time{margin-left:auto;font-weight:500;white-space:nowrap}
b{border:1px solid #141412;padding:1px 4px}
.current b{background:#f33b0a;border-color:#f33b0a;color:#fff}
.track{width:100%;position:relative;display:block;border:none;cursor:pointer;overflow:hidden;padding:0;background:#10100f;margin:13px 0;touch-action:manipulation}
svg{display:block;width:100%;height:clamp(107px,16vw,153px)}
.track:focus-visible{outline:3px solid #fa3a05}
.track i{display:none;position:absolute;top:0;bottom:0;width:2px;background:#ff4a09;box-shadow:0 0 5px #000}
.current .track i{display:block}footer{margin-top:18px;font-size:12px;color:#565043}a{color:inherit}
@media(max-width:420px){h2{font-size:18px;gap:8px}small,time,b{font-size:11px}header small{margin-bottom:.5em}}
</style></head><body>
<header><img alt="冰下有钟 II · 切口，唱片封面" width="1254" height="1254" src="data:image/jpeg;base64,@ART@">
<div><small>余音版　/　04′08″</small><h1>冰下有钟 II<em>切口</em></h1><div class="rule"></div></div></header>
<nav><audio controls preload="metadata" src="data:audio/mpeg;base64,@SOUND@"></audio></nav>
<p class="guide">轻点图谱可跳听。每行 31 秒，浅色竖带标出停顿，亮度随余音渐退。末尾的白缝是截断。</p>
<p>越高的点代表越高的音区。白点是琴键和机械敲击，灰色长线是滑音与颗粒，橙色是钟体和金属共振。</p>
'''
for i,(name,desc) in enumerate(chapters):
    t=31*i
    def xx(sec):return round((sec-t)*32,1)
    def yy(p):return round(76+(62-p)*1.59,1)
    s+=f'<article data-start="{t}" data-stop="{t+31}"><h2><b>{i+1:02d}</b>{name}<time>{clock(t)} — {clock(t+31)}</time></h2><button class="track" aria-label="从{name}开始播放"><svg viewBox="0 0 992 152" preserveAspectRatio="none" aria-hidden="true">'
    for p in range(24,101,12):s+=f'<path d="M0 {yy(p)}h992" stroke="#2a2a27"/>'
    for j in range(1,31):s+=f'<path d="M{j*32} 0v152" stroke="#242420"/>'
    for a,k,p,d,v,pan,end,*_ in score:
        a,p,d,v,end=map(float,[a,p,d,v,end])
        if a>=t+31 or a+d<=t:continue
        x,y,q,z=xx(a),yy(p),xx(a+d),yy(end)
        h=round(.45+v*.043,1)
        color='#ff5724' if k in ('ice','bell','reverse') else '#f5efdc'
        if k in ('scrape','residue','bow','friction','cloud','breath'):
            mid=round((x+q)/2,1)
            s+=f'<path d="M{x} {y} Q{mid} {y-3*h:.1f} {q} {z} Q{mid} {z+3*h:.1f} {x} {y}Z" fill="#c9c9bc" opacity=".39"/><path d="M{x} {y} C{mid} {y} {mid} {z} {q} {z}" stroke="#cecec2" fill="none"/>'
        else:
            if k=='reverse':x,q=q,x
            if k in ('reverse','bell'):h*=2.15
            s+=f'<path d="M{x} {y-h*.56:.1f} L{q} {y} L{x} {y+h*.56:.1f}Z" fill="{color}" opacity=".71"/><path d="M{x} {y-h:.1f}v{2*h:.1f}" stroke="{color}" stroke-width="1.7" vector-effect="non-scaling-stroke"/>'
    s+=f'<defs><linearGradient id="tail{i}"><stop stop-color="#f1eadb" stop-opacity=".9"/><stop offset="1" stop-color="#f1eadb" stop-opacity=".15"/></linearGradient></defs>'
    for a,b in holes:
        if b>t and a<t+31:
            fill='#f1eadb' if b==248 else f'url(#tail{i})'
            s+=f'<rect x="{xx(a)}" width="{(b-a)*32:.2f}" y="0" height="152" fill="{fill}"/>'
    s+=f'</svg><i></i></button><p>{desc}</p></article>'
s+='''<footer>1,627 个声音事件，41 处停顿，1 处终止截断。钢琴和机械声取自 Alexander Holm 的 <a href="https://archive.org/details/SalamanderGrandPianoV3">Salamander Grand Piano V3</a>，按 <a href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a> 使用，经过变调、颗粒处理、倒放与频谱重构。</footer>'''
js=(HERE/'listener.js').read_text(encoding='utf-8')
s+='<script>'+js+'</script></body></html>'
args.out.parent.mkdir(parents=True,exist_ok=True)
html=s.replace('@ART@',data(HERE/'cover.jpg')).replace('@SOUND@',data(args.mp3))
args.out.write_bytes(html.encode('utf-8'))
print(args.out)
