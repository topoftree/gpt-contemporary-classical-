"""Stereo mastering, lossless and portable editions, and waveform telemetry."""
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy import signal as sg, ndimage
from mutagen.flac import FLAC, Picture
from mutagen.id3 import ID3, TIT2, TALB, TCON, APIC, TRCK
from PIL import Image
import io, lameenc, json
S=44100
x=np.load("work/mix.npy")
N=x.shape[1]
def band(x,f,kind='high'):
    return sg.sosfilt(sg.butter(2,f,kind,fs=S,output='sos'),x).astype('f')
def bell(x,f,Q,dB):
    A=10**(dB/40)
    a=np.sin(2*np.pi*f/S)/(2*Q)
    g=-2*np.cos(2*np.pi*f/S)
    return sg.lfilter([1+a*A,g,1-a*A],[1+a/A,g,1-a/A],x).astype('f')
# Very little lateral motion below 100 Hz, more air between the little strikes.
side=band((x[0]-x[1])*.5,108)
x[0]+=.23*side
x[1]-=.23*side
del side
swells=[(0,1),(7.7,.94),(9,1.08),(12,.94),(26,.91),(31.82,.94),(32.07,1.48),
        (36,1.34),(54,1.31),(71,1.35),(74,1.21),(75.7,1),(79,.94),
        (87,.87),(95,.91),(101,1.06),(104,1.04),(121,1.03),(128,.98),
        (134,1.01),(148,1.07),(155,1.02),(160,1),(175,1.02),(192,1.02)]
def shape(points):
    y=np.empty(N,'f')
    for (a,v),(b,w) in zip(points,points[1:]):
        i,j=round(a*S),round(b*S)
        y[i:j]=np.linspace(v,w,j-i,endpoint=False,dtype='f')
    return y
gain=shape(swells)
kick=shape([(0,0),(31.9,0),(32,.2),(75.8,.2),(76,0),(192,0)])
for c in (0,1):
    y=x[c]-kick*band(x[c],102,'low')
    y=bell(y,295,.65,-1.25)
    y=bell(y,1650,.67,1.45)
    y=bell(y,6250,.58,2.27)
    x[c]=y*gain*1.59
del gain,kick,y
# Short linked lookahead; two-stage release, soft guard at the top.
pk=np.maximum(np.abs(x[0]),np.abs(x[1]))
g=.809/np.maximum(.809,ndimage.maximum_filter1d(pk,1765))
g=ndimage.uniform_filter1d(g,681)
g=np.minimum(g,.42+.58*ndimage.uniform_filter1d(ndimage.minimum_filter1d(g,5301,origin=2100),2081))
x*=g
print('limiter gain percentiles',np.percentile(g,[0,.5,1,5,50]),'peak',abs(x).max())
del pk,g
# A small set of true band-energy envelopes helps low-power players draw
# the same motions without a running audio analyser.
def meter(y,n):
    r=np.sqrt((y.reshape(2,n,-1)**2).mean(axis=(0,2)))
    return (255*np.clip(r/np.percentile(r,99.6),0,1)**.69).round().astype(int).tolist()
m={'wave':meter(x,960)}
for k,f,kind in [('low',115,'low'),('mid',[230,1200],'bandpass'),('air',2600,'high')]:
    m[k]=meter(band(x,f,kind),4800)
Path("work/meter.json").write_text(json.dumps(m,separators=(',',':')))
title='听骨开花 · Ossicle in Bloom'
pic=Image.open("out/Ossicle.png")
w,h=pic.size
img=io.BytesIO()
pic.save(img,format='JPEG',quality=94,subsampling=0)
sf.write("out/Ossicle.flac",x.T,S,subtype="PCM_24")
flac=FLAC("out/Ossicle.flac")
flac['title']=flac['album']=title
flac['tracknumber']='1'
flac['genre']='Experimental'
cover=Picture()
cover.type=3
cover.mime='image/jpeg'
cover.width=w
cover.height=h
cover.depth=24
cover.data=img.getvalue()
flac.add_picture(cover)
flac.save()
def portable(rate,dst):
    e=lameenc.Encoder()
    e.set_in_sample_rate(S)
    e.set_channels(2)
    e.set_bit_rate(rate)
    e.set_quality(2)
    with open(dst,'wb') as stream:
        for i in range(0,N,S*4):
            stream.write(e.encode(np.rint(32767*x[:,i:i+4*S].T).astype('<i2').tobytes()))
        stream.write(e.flush())
portable(256,'out/Ossicle.mp3')
tag=ID3()
for fr in [TIT2(encoding=3,text=title),TALB(encoding=3,text=title),TRCK(encoding=3,text="1"),TCON(encoding=3,text="Experimental"),APIC(encoding=3,mime='image/jpeg',type=3,data=img.getvalue())]:
    tag.add(fr)
tag.save('out/Ossicle.mp3')
print('editions complete')
