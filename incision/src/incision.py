#!/usr/bin/env python3
"""Render 冰下有钟 II · 切口 / INCISION. Python 3.10+."""
import engine as e, score
from pathlib import Path
import argparse, csv, shutil, subprocess
import soundfile as sf
import numpy as np
from mutagen.flac import FLAC, Picture
from mutagen.id3 import ID3, APIC
from engine import SR,LENGTH,HERE
TITLE='冰下有钟 II · 切口（第三版 · 空拍）'
CREDIT=('Piano and action samples from Salamander Grand Piano V3 by Alexander Holm, CC BY 3.0. '
        'https://archive.org/details/SalamanderGrandPianoV3 | https://creativecommons.org/licenses/by/3.0/ | '
        'Repitched, processed, granulated, reversed and combined with synthesis.')
def data(dest,ev):
    e.parts(ev,dest)
    with (dest/'rests.csv').open('w',newline='') as fp:
        writer=csv.writer(fp)
        writer.writerow(['start_s','end_s','type'])
        for a,b in score.CUTS:
            writer.writerow([a,b,'silence' if a in score.SPLICES else 'release'])

def incisions(audio):
    # Millisecond half-cosine splices avoid a click. Both channels then
    # remain at exact zero through the prescribed interval.
    for a,b in score.SILENCES:
        i,j=round(a*SR),round(b*SR)
        n=round(score.SPLICES[a]*SR)
        w=.5+.5*np.cos(np.linspace(0,np.pi,n))
        audio[i-n:i]*=w[:,None]
        audio[i:j]=0

def master(y):
    # Slow fader rides. The most intense two arrivals retain peak headroom.
    rides=[(0,-2.75),(1.16,-2.75),(1.67,2.34),(5,.79),(9,1),(11.75,.17),
           (12.74,2.6),(17,.97),(19.9,2.2),(23,1.47),(24,-.93),(25,-.24),
           (28,1.07),(30.4,1),(31,2.79),(37,2.1),(45,1.71),(52,1.31),
           (55,1.96),(58,.17),(61,.35),(62.2,2.22),(67,1.4),(70,.31),
           (78,.12),(82,1.1),(87,.74),(88,3.16),(94,2.66),(101,2.01),
           (107,.84),(113,.73),(116.8,-1.1),(119.6,-2.25),(122,.18),(123.72,1.35),(124,.43),
           (126.36,-1.25),(127.1,.6),(128.1,4.68),(132,4.68),(134,2.3),(140,1.54),(144,.9),(147,.32),
           (148.34,-1.23),(152,-.53),(154,.45),(155,2.12),(162,1.65),
           (170,1.09),(177,.7),(182,.38),(184,.13),(185,1.52),(186,-1.36),
           (188,-.45),(193,-.18),(199,-.32),(203,-.25),(208,-.62),
           (213,-1.17),(213.918,-1.62),(214.64,.88),(215,1.25),(217,2.72),(221,3.12),(226,2.64),
           (228,3.82),(229.48,3.18),(230.47,1.78),(238,2.42),(242,2.62),(246,.95),(247,.64)]
    t,g=zip(*rides)
    incisions(y)
    for i in range(0,len(y),SR*4):
        x=y[i:i+SR*4]
        sec=(i+np.arange(len(x)))/SR
        x*=e.gain(np.interp(sec,t,g))[:,None]
    e.limiter(y)
    assert y.shape==(LENGTH*SR,2) and np.isfinite(y).all() and abs(y).max()<.94
    return y

def export(y,dest,mp3=False):
    cover=(HERE/'cover.jpg').read_bytes()
    path=dest/'Incision-III.flac'
    with sf.SoundFile(path,'w',samplerate=SR,channels=2,subtype='PCM_24') as stream:
        stream.title=TITLE
        stream.genre='Contemporary Classical'
        stream.album='冰下有钟 II · 切口 / INCISION'
        stream.comment=CREDIT
        stream.write(y)
    album=FLAC(path)
    art=Picture()
    art.type=3
    art.mime='image/jpeg'
    art.desc='Front cover'
    art.width=art.height=1254
    art.depth=24
    art.data=cover
    album.add_picture(art)
    album.save()
    if mp3:
        ff=shutil.which('ffmpeg')
        if not ff:
            import imageio_ffmpeg
            ff=imageio_ffmpeg.get_ffmpeg_exe()
        other=dest/'Incision-III.mp3'
        subprocess.run([ff,'-v','error','-y','-i',str(path),'-map','0:a:0','-map_metadata','0',
                        '-id3v2_version','3','-c:a','libmp3lame','-b:a','320k',str(other)],check=True)
        tags=ID3(other)
        tags.add(APIC(encoding=0,mime='image/jpeg',type=3,desc='Front cover',data=cover))
        tags.save(other,v2_version=3)
    print('Saved in',dest)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--score-only',action='store_true')
    cli.add_argument('--mp3',action='store_true',help='Also encode MP3 (requires ffmpeg or imageio-ffmpeg)')
    cli.add_argument('--out',type=Path,default=HERE/'render')
    args=cli.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    ev=score.compose()
    data(args.out,ev)
    print(len(ev),'events,',len(score.CUTS),'rests')
    if not args.score_only:
        missing=[s for s in e.needs(ev) if not (e.OGG/s).exists()]
        if missing: raise FileNotFoundError('Missing samples in ogg/: '+', '.join(missing))
        export(master(e.perform(ev,score.RELEASES,score.SILENCES)),args.out,args.mp3)
