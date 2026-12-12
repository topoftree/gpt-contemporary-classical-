from pathlib import Path
import argparse, csv, base64, zipfile

HERE=Path(__file__).resolve().parent
cli=argparse.ArgumentParser(description='Generate the self-contained interactive score for Incision.')
cli.add_argument('--input',type=Path,default=HERE,help='Directory with score.csv and rests.csv')
cli.add_argument('--mp3',type=Path,help='MP3 to embed (defaults to a new render or the published recording)')
cli.add_argument('--zip',type=Path,help='Optional ZIP containing the same page as index.html')
cli.add_argument('--out',type=Path,default=HERE/'render'/'Incision-III.html')
args=cli.parse_args()
if args.mp3 is None:
    latest=HERE/'render'/'Incision-III.mp3'
    args.mp3=latest if latest.exists() else HERE.parent/'Incision.mp3'
def data(path):
    return base64.b64encode(Path(path).read_bytes()).decode()
def rows(path):
    with open(args.input/path,encoding='utf-8-sig') as f:
        return list(csv.reader(f))[1:]
score=rows('score.csv')
holes=[(float(a),float(b),kind) for a,b,kind in rows('rests.csv')]
chapters=[
 ('裂口','钢琴砸出一簇紧挨的音。低音在琴箱里慢慢散开，琴槌在远处回落。'),
 ('空键','踏板和击弦机占据前景。短音越来越密，按键的动作和琴弦的声音逐渐错开。'),
 ('分裂的 A','同一个音从六条路滑开。相邻的频率在两耳间忽明忽暗。'),
 ('反向的钟','四层倒放的钟声从两侧向中间靠拢。02:04，正要敲响的那一刻，钟声和回声一起消失。'),
 ('空拍','静默持续 2.36 秒。一枚琴槌归位，接着是松开的踏板。钢琴终于弹出 D、降 E、A、降 A。'),
 ('十二个音','十二音序列轮流落在琴键、制音弦和模拟的硬物上。听它怎样越跑越快。'),
 ('黑块','低音在加速，高音却越来越慢。两边同时截断。再听那四声短击，间距逐渐拉开，余响一声比一声长。'),
 ('敲响','03:48，低钟终于正向敲响。最后一个和弦从中间向两侧打开，六根琴弦还在振动，声音就停了。')]
def clock(t):return '%02d:%02d'%(t//60,t%60)
s=''
for i,(name,desc) in enumerate(chapters):
    t=31*i
    def xx(sec):return round((sec-t)*32,1)
    def yy(p):return round(76+(62-p)*1.59,1)
    s+=f'<article data-start="{t}" data-stop="{t+31}"><h2><span class="num">{i+1:02d}</span>{name}<time>{clock(t)} — {clock(t+31)}</time></h2><button type="button" class="track" aria-label="{name}，轻点图谱跳听"><svg viewBox="0 0 992 152" preserveAspectRatio="none" aria-hidden="true">'
    for a,k,p,d,v,pan,end,*_ in score:
        a,p,d,v,end=map(float,[a,p,d,v,end])
        if a>=t+31 or a+d<=t:continue
        x,y,q,z=xx(a),yy(p),xx(a+d),yy(end)
        h=round(.45+v*.043,1)
        color='#f0390b' if k in ('ice','bell','reverse') else '#1a1816'
        if k in ('scrape','residue','bow','friction','cloud','breath'):
            mid=round((x+q)/2,1)
            s+=f'<path d="M{x} {y} Q{mid} {y-3*h:.1f} {q} {z} Q{mid} {z+3*h:.1f} {x} {y}Z" fill="#383531" opacity=".16"/><path d="M{x} {y} C{mid} {y} {mid} {z} {q} {z}" stroke="#484541" stroke-opacity=".62" stroke-width=".66" vector-effect="non-scaling-stroke" fill="none"/>'
        else:
            if k=='reverse':x,q=q,x
            if k in ('reverse','bell'):h*=2.15
            s+=f'<path d="M{x} {y-h*.56:.1f} L{q} {y} L{x} {y+h*.56:.1f}Z" fill="{color}" opacity=".86"/><path d="M{x} {y-h:.1f}v{2*h:.1f}" stroke="{color}" stroke-width="1.45" vector-effect="non-scaling-stroke"/>'
    s+=f'<defs><linearGradient id="tail{i}"><stop stop-color="var(--paper)" stop-opacity=".8"/><stop offset="1" stop-color="var(--paper)" stop-opacity="0"/></linearGradient></defs>'
    for a,b,kind in holes:
        if b<=t or a>=t+31:continue
        silent=kind=='silence'
        fill='var(--paper)' if silent else f'url(#tail{i})'
        s+=f'<rect x="{xx(a)}" width="{(b-a)*32:.2f}" y="0" height="152" fill="{fill}"/>'
        for sec in ([a,b] if silent else [a]):
            opacity='.48' if silent else '.24'
            s+=f'<path d="M{xx(sec)} 4v144" stroke="#5b5650" stroke-opacity="{opacity}" stroke-width=".75" vector-effect="non-scaling-stroke"/>'
    s+='</svg><i></i></button></article>'

assets={
    'ART':data(HERE/'cover.jpg'),
    'DISC':data(HERE/'pressing.webp'),
    'LIGHT':data(HERE/'reflection.webp'),
    'STYLE':(HERE/'listener.css').read_text(encoding='utf-8'),
    'SONG':data(HERE/'regular.woff2'),
    'SONG_BOLD':data(HERE/'bold.woff2'),
    'LICENSE':(HERE/'OFL.txt').read_text(encoding='utf-8'),
    'SCRIPT':(HERE/'listener.js').read_text(encoding='utf-8'),
    'SCORE':s,
    'NOTES':''.join(f'<li><strong>{name}</strong>　{desc}</li>' for name,desc in chapters),
    'SOUND':data(args.mp3)
}
html=(HERE/'deck.html').read_text(encoding='utf-8')
for key,value in assets.items():
    html=html.replace('@'+key+'@',value)
args.out.parent.mkdir(parents=True,exist_ok=True)
args.out.write_bytes(html.encode('utf-8'))
if args.zip:
    args.zip.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(args.zip,'w') as z:
        entry=zipfile.ZipInfo('index.html')
        entry.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(entry,html.encode('utf-8'))
print(args.out)
