"""Make a single offline two-disc player. Use only the Python standard library."""
from pathlib import Path
import json,csv,base64,zipfile,re,argparse
D=Path(__file__).resolve().parent
ROOT=D.parent
R=D/'assets'
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--a',type=Path,default=ROOT/'incision'/'Incision.html')
parser.add_argument('--b',type=Path,default=R/'Residual.mp3')
parser.add_argument('--output',type=Path,default=D/'Records-Residual.html')
parser.add_argument('--zip',type=Path,default=D/'Records-offline.zip')
args=parser.parse_args()
first=args.a.read_text(encoding='utf8')
def data(p):return base64.b64encode(p.read_bytes()).decode('ascii')
def part(tail,head):
    return first.split(tail,1)[1].split(head,1)[0]
def face(slot,record,art):
    return f'''<span class="slide side-{slot}" aria-hidden="true">
      <span class="record">
        <img class="pressing" alt="" draggable="false" src="data:image/webp;base64,{record}">
        <img class="light" alt="" draggable="false" src="data:image/webp;base64,{light}">
      </span>
      <span class="sleeve"><img draggable="false" alt="" width="1254" height="1254" src="data:image/jpeg;base64,{art}"></span>
    </span>'''
def stamp(t):return f'{t//60:02d}:{t%60:02d}'
sections=json.loads((R/'sections.json').read_text())
starts=[x[0] for x in sections]+[276]
rows=''
for i,(a,title,note) in enumerate(sections):
    b=starts[i+1]
    rows+=f'''<article data-start="{a}" data-stop="{b}"><h2><span class="num">{i+1:02d}</span>{title}<time>{stamp(a)} — {stamp(b)}</time></h2>
      <button type="button" class="track" aria-label="{title}，轻点频谱跳听"><canvas aria-hidden="true"></canvas><i></i></button></article>'''
marks=[]
with (R/'events.csv').open() as f:
    for e in csv.DictReader(f):
        if e['part'] in ('grain','difference'):
            marks.append([float(e[k]) for k in ('time','duration','midi','gliss','rms_db')]+[int(e['part']=='grain')])
light=re.findall(r'data:image/webp;base64,([^"]+)',first)[1]
discA=face('a',part('data:image/webp;base64,','"'),part('data:image/jpeg;base64,','"'))
discB=face('b',data(D/'pressing-b.webp'),data(R/'cover.jpg'))
oldcss=part('<style>','</style>')
slots={
 'STYLE':oldcss+'\n'+(D/'sides.css').read_text(),
 'LICENSE':part('id="font-license">','</script>')+'\n'+(D/'OFL.txt').read_text(),
 'SLIDES':discA+discB,
 'SCORE_A':part('<main','</main>').split('>',1)[1],
 'NOTES_A':part('<ol>','</ol>'),
 'NOTES_B':''.join(f'<li><strong>{name}</strong>　{desc}</li>' for a,name,desc in sections),
 'SCORE_B':rows,
 'SPECTRUM':data(R/'spectrum.bin'),'MARKS':json.dumps(marks,separators=(',',':')),
 'SCRIPT':(D/'spectrum.js').read_text()+'\n'+(D/'player.js').read_text(),
 'AUDIO_A':part('data:audio/mpeg;base64,','"'),'AUDIO_B':data(args.b)
}
def sub(m):
    key=m[1]
    if key.startswith('GROTESK'):return data(D/(key.lower()+'.woff2'))
    return slots[key]
html=re.sub(r'@([A-Z_]+)@',sub,(D/'template.html').read_text())
html=re.sub(r'@(GROTESK[A-Z_]*)@',sub,html)
assert not re.search('@[A-Z_]+@',html)
raw=html.encode()
args.output.parent.mkdir(parents=True,exist_ok=True)
args.output.write_bytes(raw)
with zipfile.ZipFile(args.zip,'w') as z:
    f=zipfile.ZipInfo('index.html'); f.compress_type=zipfile.ZIP_DEFLATED
    z.writestr(f,raw)
print(args.output, len(raw), 'bytes',len(marks),'residual events')
