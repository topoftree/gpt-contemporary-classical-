"""Instrument definitions for 冰下有钟 II · 切口 / INCISION.
Original code. Salamander Grand Piano V3 samples by Alexander Holm, CC BY 3.0.
https://archive.org/details/SalamanderGrandPianoV3
https://creativecommons.org/licenses/by/3.0/
Keys and mechanical noises are re-pitched, reversed, split or granulated.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import sys, math, hashlib, tarfile, urllib.request, random, csv
from functools import lru_cache
from pathlib import Path
from collections import Counter
import numpy as np
import soundfile as sf
from scipy import signal, fft, ndimage

SR = 48000
PI = np.pi
LENGTH = 248
HERE = Path(__file__).resolve().parent
OGG = HERE/'ogg'
def gain(db): return 10**(db/20)
def hz(p): return 440*2**((p-69)/12)
def ramp(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)
def rms(x): return np.sqrt(np.mean(x*x)+1e-18)
def noise(n): return rng.standard_normal(n,dtype=np.float32)
def filtered(x,f,mode='lowpass',order=2):
    return signal.sosfilt(signal.butter(order,f,btype=mode,fs=SR,output='sos'),x,axis=0).astype('f')
def curve(n,knots):
    return np.interp(np.linspace(0,1,n),np.linspace(0,1,len(knots)),knots).astype('f')
def drift(n,rate):
    m=max(4,int(n/SR*rate)+1)
    return curve(n,noise(m))
def norm(x,db): return x*(gain(db)/rms(x))
def times(d): return np.arange(round(SR*d),dtype='f')/SR

# Each entry is (attack in seconds, voice, fractional MIDI key, duration,
# intensity, stage position, destination pitch, colour, send multiplier).
events=[]
def add(t,kind,p,d,v,pan=0,end=None,col=0,send=1):
    assert 0<=t<LENGTH and d>0 and v>0 and 15<=p<=113, (t,kind,p,d,v)
    events.append((t,kind,p,d,v,pan,p if end is None else end,col,send))
def P(t,p,v=55,d=1,pan=0,send=1): add(t,'key',p,d,v,pan,send=send)
def M(t,p,v=55,d=.12,pan=0): add(t,'mute',p,d,v,pan)
def B(t,p,v=55,d=6,pan=.15): add(t,'bell',p,d,v,pan)
def G(t,p,v=47,d=1.9,pan=-.44): add(t,'ice',p,d,v,pan)
def W(t,p,v=55,pan=.4): add(t,'wood',p,.35,v,pan)
def A(t,p,d,v=45,pan=.2,end=None,col=.4,send=1):
    add(t,'bow',p,d,v,pan,end,col,send)
def R(arrival,p,d,v=44,pan=-.2):
    add(arrival-d,'breath',p,d,v,pan)
def F(t,p,d,v=40,pan=.35,end=None):
    add(t,'friction',p,d,v,pan,end)

def piano_name(k,layer):
    return ['C','D#','F#','A'][(k%12)//3]+str(k//12-1)+'v'+str(layer)+'.ogg'
@lru_cache(28)
def sample(name,seconds):
    a,s=sf.read(OGG/name,frames=seconds*SR,dtype='float32',always_2d=True)
    assert s==SR
    first=np.max(abs(a[:10080]),axis=1)
    skip=max(0,np.argmax(first>first.max()*.04)-230)
    return np.ascontiguousarray(a[skip:])
def key_layer(p,v,kind,rng):
    muted=kind=='mute'
    key=max(21,min(108,round(p/3)*3))
    layer=int(np.clip(round((v-12)*.164+1+rng.uniform(-.54,.54)+(2 if muted else 0)),1,16))
    return key,layer
def piano(p,d,v,kind):
    muted=kind=='mute'
    back=kind=='breath'
    key,layer=key_layer(p,v,kind,rng)
    ratio=2**((p-key+rng.normal()*.008)/12)
    rel=.19 if muted else (.21 if d<.26 else .48)+max(0,60-p)*.004
    length=d+rel if not back else d
    raw=sample(piano_name(key,layer),max(2,math.ceil(length*ratio+.18)))
    n=min(round(SR*length),int((len(raw)-4)/ratio))
    pos=np.arange(n)*ratio
    i=pos.astype('i')+1
    f=(pos%1).astype('f')[:,None]
    # Hermite interpolation, retaining the original pair of microphones.
    a,b,c,e=raw[i-1],raw[i],raw[i+1],raw[i+2]
    x=b+.5*f*(c-a+f*(2*a-5*b+4*c-e+f*(3*(b-c)+e-a)))
    del a,b,c,e
    t=np.arange(n,dtype='f')/SR
    level=-23.5+20*math.log10((v/60)**1.52)-max(0,p-72)*.12
    ref=rms(x[:min(n,9120)])
    balance=np.sqrt(np.mean(x[:9120]**2,axis=0)+1e-10)
    x*=np.clip((ref/balance)**.72,.74,1.45)
    x=.61*x+.39*x.mean(axis=1,keepdims=True)
    x*=gain(level)*(.088/ref)**.78/.088
    if back:
        x=filtered(x,3200)
        x=x[::-1].copy()
        x*=(ramp(t/length)**1.45*ramp((t[-1]-t)/.044))[:,None]
        x*=1.9
    else:
        tail=np.maximum(t-d,0)/rel
        env=np.exp(-5.1*tail)*ramp((t[-1]-t)/.026)
        if muted:
            env*=np.exp(-t/(d*.80+.012))
            x=filtered(x,165,'highpass')
            # Small brass bolt at the bridge
            x[:9120]+=modal(p+6.6,.19,v-8,'wood')[:n,None] * .56
        x*=env[:,None]
    return x

# Resonating bodies. Each row gives frequency ratios, relative amplitudes,
# and relative ring times. Two close, unequal modes split the longer tones.
modes={
 'bell':([.5,1,1.196,1.509,2.003,2.513,2.68,2.997,3.527,4.16,5.40,6.68,8.81],
         [.64,1,.36,.23,.48,.15,.23,.15,.20,.14,.09,.06,.045],
         [.91,1,.64,.48,.81,.39,.40,.64,.29,.36,.27,.18,.11]),
 'ice':([1,2.006,2.735,3.971,5.385,7.93,10.81],
        [1,.29,.17,.09,.15,.067,.03],[1,.52,.43,.35,.29,.19,.16]),
 'wood':([1,1.473,2.99,4.12,5.81,7.61,10.08],
         [1,.28,.5,.33,.18,.11,.07],[1,.68,.49,.36,.31,.29,.16])
}
def modal(p,d,v,kind,partials=None):
    t=times(d)
    n=len(t)
    freq=hz(p)
    x=np.zeros(n,'f')
    bell=kind=='bell'
    wood=kind=='wood'
    for j,(r,vol,decay) in enumerate(zip(*modes[kind])):
        if freq*r>16500 or freq*r<24: continue
        u=t[:round(decay*n)]
        a=vol*rng.uniform(.87,1.13)*(min(1,v/74)**(.10*j))
        phase0=rng.uniform(0,6.28)
        phase=(2*PI*freq*r)*u+phase0
        m=np.sin(phase)
        if partials is not None:
            partials.append((freq*r,phase0,a,decay))
        if j<=5 and not wood:
            beat=rng.uniform(.32,1.31)*(1+.13*j)
            m+=.53*np.sin(phase+2*PI*beat*u+1.3)
            if partials is not None:
                partials.append((freq*r+beat,phase0+1.3,.53*a,decay))
        x[:len(u)]+=a*m*np.exp(-(6.9/(d*decay))*u)
    x*=ramp(t/(.006 if bell else .0012))
    z=noise(min(n,5400))
    z=filtered(z,[220,4000 if bell else 9000],'bandpass')
    x[:len(z)]+=z*(.6 if wood else .29)*np.exp(-t[:len(z)]*(285 if wood else 105))
    x*=ramp((t[-1]-t)/.013)
    base={'wood':-29.2,'bell':-25.8,'ice':-29.7}[kind]
    level=base+28*math.log10(v/60)-max(0,p-68)*.125
    scale=gain(level)/rms(x[:min(n,6600 if not wood else 2550)])
    if partials is not None:
        partials[:]=[(f,ph,a*scale,decay) for f,ph,a,decay in partials]
    return x*scale

def bowed(p,end,d,v,col):
    # Breathy, mobile bow contact. col=0 is almost a sine; col=1 brings
    # out high, slightly inharmonic modes and a noisy sul ponticello attack.
    t=times(d)
    n=len(t)
    u=t/d
    spread=rng.uniform(.32,.72)
    glide=ramp((u-.08)/.85)
    pitch=p+(end-p)*glide+.029*drift(n,2.5)+.006*drift(n,23)
    pitch+=(.018+.074*col)*np.sin(t*rng.uniform(25,34)+drift(n,3)*.27)*np.sin(PI*u)
    phase=2*PI/SR*np.cumsum(440*2**((pitch-69)/12),dtype='d')
    x=np.zeros(n,'f')
    amp=ramp(u/spread)**.56*ramp((1-u)/(1-spread))**.68
    amp*=1+.073*drift(n,4)+.024*drift(n,21)
    for k in range(1,min(22,int(10500/hz(max(p,end))))+1):
        # The moving notch colours a held note without pulsing its level.
        ratio=k*(1+.000054*col*(k*k-1))
        ang=ratio*phase+rng.uniform(0,6.28)
        bw=.19+.038*k
        z=drift(n,4+k)*bw
        m=np.sin(ang+z).astype('f')
        m+=.48*np.sin(ang+1.6+t*rng.uniform(1.4,4.7)*k**.56+drift(n,3)*bw).astype('f')
        weight=(1 if k==1 else (.06+col**1.35)*k**(-1.13+.39*col))
        if k>1:
            m*=.64+.22*drift(n,1.7)+.14*np.sin(u*(2+k)+k)
            m*=1+1.6*math.exp(-((k*hz(p)-1250)/500)**2)
        x+=weight*m
    grain=filtered(noise(n),[480,5300],'bandpass')
    x+=grain*(.027+.09*col)
    x*=amp
    return norm(x,-31.5+28*math.log10(v/60)-max(0,p-70)*.13)
def friction(p,end,d,v):
    # A slowly scraped edge, noisy bands tracing the glissando.
    t=times(d)
    n=len(t)
    u=t/d
    phase=(2*PI/SR)*np.cumsum(440*2**((p+(end-p)*ramp(u)-69)/12),dtype='d')
    x=np.zeros(n,'f')
    for j,r in enumerate((1,1.43,2.02,2.77,4.7,6.32,7.72,11.15)):
        if r*hz(max(p,end))>13000: continue
        for a in (0,PI*.5):
            x+=np.sin(phase*r+a).astype('f')*drift(n,19+r*12)*r**(-.64)
    x+=.29*filtered(noise(n),[230,5700],'bandpass')
    x*=ramp(u/.74)*ramp((1-u)/.26)*np.maximum(0,1+.26*drift(n,8)+.16*drift(n,46))
    return norm(x,-36+28*math.log10(v/60))

def response(rt,far,side):
    # Early reflections follow an asymmetric shoebox. The late field has
    # separate decay times for four bands, with increasing echo density.
    t=times(rt*1.22)
    n=len(t)
    lag=.064 if far else .032
    fade=ramp((t-lag)/(.14 if far else .048))
    density=np.minimum(1,.009+(np.maximum(0,t-lag)*6)**2.3)
    white=noise(n)*(rng.random(n)<density)/np.sqrt(density)
    y=np.zeros(n,'f')
    last=0
    for cutoff,factor,strength in [(470,1.09,.91),(2350,1,.97),(6200,.74,.79),(13800,.41,.6)]:
        band=filtered(white,cutoff,order=3)
        y+=(band-last)*strength*np.exp(-6.91*t/(factor*rt))
        last=band
    y*=fade
    y/=np.linalg.norm(y)
    if not far:
        early=np.zeros(n,'f')
        for j,ms in enumerate([16,19,24,29,33,36,41,44,48,52,59,67,71,80,92,104]):
            start=round((ms+rng.uniform(-1.7,1.7))*SR/1000)
            early[start]=(1 if (j+side*3)%5<3 else -1)*np.exp(-.105*j)
        early=filtered(early,7700)
        y+=early*(.65/np.linalg.norm(early))
    return y/np.linalg.norm(y)

def room_loss(rests):
    # Extra absorption while the players release. A cumulative loss in dB
    # lets old reflections keep fading while new notes enter at full level.
    knots=[0.]
    loss=[0.]
    for a,b in rests:
        knots.extend((a*SR,b*SR))
        loss.extend((loss[-1],loss[-1]+4+min(3,1.3*(b-a))))
    return np.interp(np.arange(LENGTH*SR),knots,loss).astype('f')

def convolve(x,ir,loss):
    # uniform streaming overlap-add with bounded scratch memory
    step=2**18
    size=fft.next_fast_len(step+len(ir)-1)
    spec=fft.rfft(ir,size)
    wet=np.zeros(len(x),'f')
    for i in range(0,len(x),step):
        # Each echo from s to t loses exactly loss[t] - loss[s] dB.
        # Subtract a local reference for numerical precision.
        src=x[i:i+step]
        m=min(len(wet)-i,len(src)+len(ir)-1)
        attenuation=gain(loss[i]-loss[i:i+m])
        val=fft.irfft(fft.rfft(src/attenuation[:len(src)],size)*spec,size)
        wet[i:i+m]+=val[:m]*attenuation
    return wet

def space(dry,room,depth,rests,silences):
    # Use the same two impulse responses throughout, but start all convolution
    # and filter histories from zero on the far side of each digital silence.
    global rng
    rng=np.random.default_rng(29570)
    print('Rendering acoustic spaces',flush=True)
    loss=room_loss(rests)
    ir=[(response(1.31,False,ch),response(6.11,True,ch)) for ch in range(2)]
    start=0
    for a,b in [*silences,(LENGTH,LENGTH)]:
        stop=round(a*SR)
        if stop>start:
            sl=slice(start,stop)
            near=filtered(room[sl],113,'highpass')
            far=filtered(depth[sl],177,'highpass')
            for ch,(early,late) in enumerate(ir):
                ambience=convolve(.76*near[:,ch]+.24*near[:,1-ch],early,loss[sl])
                ambience+=convolve(far,late,loss[sl])
                dry[sl,ch]+=ambience*.88
            dry[sl]=filtered(dry[sl],26,'highpass')
        start=round(b*SR)
        dry[stop:start]=0
    return dry

def parts(ev,folder):
    with (folder/'score.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['time_s','voice','pitch_midi','length_s','intensity','pan','end_midi','colour','room_send'])
        for row in ev:
            w.writerow([round(float(x),6) if not isinstance(x,str) else x for x in row])

def limiter(audio):
    # Stereo-linked peak control on a two-millisecond grid. A max-hold
    # anticipates transients and lets the two channels release together.
    bs=SR//500
    pk=np.max(np.abs(audio.reshape(-1,bs*2)),axis=1)
    over=np.maximum(0.,20*np.log10(np.maximum(pk,1.e-7))+1.6)
    hold=ndimage.maximum_filter1d(over,13,mode='nearest')
    for k in range(1,len(hold)):
        hold[k]=max(hold[k],.981*hold[k-1])
    hold=ndimage.gaussian_filter1d(hold,1.18,mode='nearest',truncate=3.)
    print('Maximum attenuation',round(float(np.max(hold)),2),'dB',flush=True)
    for i in range(0,len(audio),SR*10):
        block=audio[i:i+SR*10]
        h=np.interp((i+np.arange(len(block)))/bs,np.arange(len(hold)),hold)
        block*=gain(-h[:,None])
    return audio


# ----------------- second version / instruments inside the case -----------------
# The very first RNG draw per event addresses a sample. This also makes it
# possible to assemble and verify an offline edition before synthesizing.
REL=[8,11,17,22,28,33,40,45,47,52,57,60,65,72,79]
def release_name(p):
    return 'rel%d.ogg'%min(REL,key=lambda q:abs(q+20-p))
def grain_name(p):
    k=min((27,33,39,45,51,57,63,69,75,81,87),key=lambda q:abs(q-p))
    return piano_name(k,11),k
def needs(score):
    names=set()
    for j,(_,kind,p,_,v,*_) in enumerate(score):
        if kind in ('key','mute','breath','bolt'):
            names.add(piano_name(*key_layer(p,v,kind,np.random.default_rng(17011+j))))
        elif kind=='action': names.add(release_name(p))
        elif kind=='pedal': names.add('pedalD1.ogg' if p<45 else 'pedalU1.ogg')
        elif kind in ('cloud','residue'): names.add(grain_name(p)[0])
    return sorted(names)

def level(x,v,base,ref=None):
    db=base+28*math.log10(v/60)
    return norm(x,db) if ref is None else x*(gain(db)/rms(x[:round(SR*ref)]))
def fast_read(src,pos):
    i=pos.astype('i')
    return src[i]+(src[i+1]-src[i])*(pos-i).astype('f')
def fin(t,d,rise,fall):
    return ramp(t/rise)*ramp((d-t)/fall)
def action(p,d,v,kind,col):
    name=release_name(p) if kind=='action' else ('pedalD1.ogg' if p<45 else 'pedalU1.ogg')
    x=sample(name,2).mean(axis=1)
    ratio=2**(col/12)
    t=times(min(d,(len(x)-4)/(SR*ratio)))
    x=fast_read(x,t*(SR*ratio))
    x=filtered(x,52,'highpass')
    x*=fin(t,t[-1],.0008,.026)
    return level(x,v,-29 if kind=='action' else -27,.103)

def bolt(p,d,v,end,col):
    # A rigid object chattering against a string. Mechanical sidebands
    # locked to the original pitch become independent during its decay.
    sound=piano(p,d,v,'bolt').mean(axis=1)
    n=min(len(sound),round(d*SR))
    t=np.arange(n,dtype='f')/SR
    u=t/d
    y=sound[:n]
    theta=2*PI/SR*np.cumsum(440*2**((p+(end-p)*ramp(u)-69)/12),dtype='d')
    rm=np.sin(theta*(1.42+col*.21)+.43*np.sin(theta*.073)).astype('f')
    z=filtered(np.tanh(y*13)*rm,6800)
    z*=ramp(.52+drift(n,67)*.28)*.85+.15
    out=(.64-.29*col)*y+z*.18
    out*=np.exp(-1.47*u)*fin(t,d,.0006,.014)
    return level(out,v,-24.9,.109)

def grains(p,d,v,end,col):
    # Plane of attack: read the instrument from the keybed outwards
    # or work backwards from the tail of a string to the hammer.
    name,key=grain_name(p)
    src=sample(name,3).mean(axis=1)
    n=int(d*SR)
    x=np.zeros((n,2),'f')
    now=0
    while now<n-72:
        u=now/n
        mix=u if col>=0 else 1-u
        rate=2**((p+(end-p)*ramp(u)-key+rng.normal(0,.09+1.7*abs(col)*mix))/12)
        rate*=rng.choice([1,1,1,1,.5,2])
        rate=np.clip(rate,.16,3.35)
        w=int(SR*rng.uniform(.021,.099)*(1.19-.64*mix))
        w=min(w,n-now)
        pos0=SR*max(0,.002+.60*(1-mix)**2+rng.uniform(-.04,.085))
        pos0=min(pos0,len(src)-w*rate-4)
        grain=fast_read(src,pos0+rate*np.arange(w))
        if rng.uniform()<.37: grain=grain[::-1]
        pan=rng.uniform(-.9,.9)
        y=grain*np.hanning(w).astype('f')*rng.uniform(.35,1.1)
        x[now:now+w]+=y[:,None]*np.sqrt([1-pan,1+pan])
        now+=int(SR*(.004+.043*(1-mix)**2)*rng.uniform(.31,1.71))
    t=np.arange(n,dtype='f')/SR
    x*=fin(t,d,min(.19,d*.25),min(.13,.25*d))[:,None]
    return level(filtered(x,[76,7800],'bandpass'),v,-29.6)

def residue(p,d,v,end,col):
    # Freeze real string partials. Read peaks from a short piano spectrum,
    # transferring only their frequencies and magnitudes to the oscillators.
    name,key=grain_name(p)
    src=sample(name,2).mean(axis=1)
    section=src[3700:3700+16384]
    mag=np.abs(fft.rfft(section*np.hanning(len(section)),65536))
    peaks=signal.find_peaks(mag,distance=28)[0]
    peaks=peaks[(peaks*SR/65536>32)&(peaks*SR/65536<5500)]
    peaks=sorted(peaks,key=lambda i:-mag[i])[:11]
    t=times(d)
    u=t/d
    step=(p-key+(end-p)*ramp((u-.12)/.81)+.021*drift(len(t),4))/12
    clock=2*PI/SR*np.cumsum(2**step,dtype='d')
    out=np.zeros_like(t)
    for i,ix in enumerate(peaks):
        f=ix*SR/65536
        if f*2**((max(p,end)-key)/12)>13000: continue
        if col<0 and i<2: continue
        a=(mag[ix]/mag[peaks[0]])**.54
        theta=f*clock+rng.uniform(0,6.28)+.07*drift(len(t),13)
        tone=np.sin(theta).astype('f')
        tone+=.64*np.sin(theta+2*PI*(.35+.115*i)*t*(1+abs(col))).astype('f')
        out+=a*tone*(.62+.26*np.sin(u*(4+i)*PI+rng.uniform(-2,2))+.08*drift(len(t),7))
    out*=fin(t,d,.38*d,.34*d)
    return level(out,v,-31.4-max(0,p-75)*.12)

def scrape(p,d,v,end,col):
    # Pressure builds until the bow slips. The partials split at
    # different rates as the bow migrates from the string to the bridge.
    t=times(d)
    n=len(t)
    u=t/d
    pressure=np.maximum(.08,.56+.24*drift(n,5)+.14*drift(n,44))
    contour=ramp((u-.08)/.83)+.012*drift(n,7)
    phase=2*PI/SR*np.cumsum(hz(p)*2**(((end-p)*contour+drift(n,60)*.19)/12),dtype='d')
    x=np.zeros(n,'f')
    for i,f in enumerate([.503,1,1.011,1.761,2.034,2.91,3.11,4.13,5.8,7.71,11.34,15.03]):
        if hz(max(p,end))*f>10700: continue
        w=phase*f+drift(n,33+i*9)*(.39+i*.07)+rng.uniform(0,6)
        x+=np.sin(w).astype('f')*(.47+drift(n,9+i)*.27)*f**(-.31)
    x+=filtered(noise(n),[480,8400],'bandpass')*(pressure+.22)
    x=filtered(np.tanh(x*pressure*1.7),5800)
    x*=pressure**1.25*fin(t,d,(.56 if col>0 else .035)*d,(.092 if col>0 else .69)*d)
    return level(x,v,-30)

def backwards(p,d,v,arrival,rests):
    # Carry the same modes through a rest, with no new strike or noise burst.
    ringing=next(((a,b) for a,b in rests if abs(a-arrival)<.11),None)
    modes_at_crest=[] if ringing else None
    x=modal(p,d,v,'bell',modes_at_crest)[::-1].copy()
    t=np.arange(len(x),dtype='f')/SR
    x*=fin(t,d,.075,.007)
    if not ringing:
        return x

    a,b=ringing
    # The reversed strike fades into free vibration just before the gap.
    # Bass modes ring longest. High partials and closely spaced gestures
    # have much shorter releases, leaving room for the next attack.
    rt=(.44+1.57*(b-a))*2**((38-p)/68)
    pivot=len(x)-round(max(.012,arrival-a)*SR)
    overlap=round(.028*SR)
    start=pivot-overlap
    u=np.arange(-overlap,round(rt*SR),dtype='d')/SR
    clock=(len(x)-1-pivot)/SR-u
    tail=np.zeros(len(u),'f')
    for f,phase,amp,decay in modes_at_crest:
        env=np.exp(-6.91*(np.maximum(0,u)/rt+np.maximum(clock,0)/d)/decay)
        tail+=amp*np.sin(2*PI*f*clock+phase)*env
    tail*=.39*ramp((u[-1]-u)/.038)
    blend=ramp(1+u[:overlap]/(overlap/SR))
    tail[:overlap]=x[start:pivot]*(1-blend)+tail[:overlap]*blend
    return np.concatenate((x[:start],tail))

# Release times in seconds to fall by 60 dB after the player stops.
# A struck key can ring only once. Sustained gestures may resume in
# progress after a rest, without restarting their phase or their sample.
RELEASE={'key':.51,'bow':.31,'scrape':.12,'cloud':.15,
         'friction':.16,'residue':.41,'breath':.22,'bolt':.23,'reverse':.23}

def articulate(x,at,k,p,d,rests):
    if k not in RELEASE:
        return
    for a,b in rests:
        if a>=at+len(x)/SR:
            break
        if a<at:
            continue
        if k=='reverse' and abs(at+d-a)<.11:
            break  # already continued by backwards()
        rt=min(RELEASE[k],1.65*(b-a))
        if k=='key':
            rt*=2**((55-p)/86)
        i=round(a*SR)-round(at*SR)
        stop=len(x) if k=='key' else min(len(x),round(b*SR)-round(at*SR)+round(.038*SR))
        t=np.arange(stop-i,dtype='f')/SR
        release=np.exp(-6.91*t/rt)
        if k!='key':
            release+=(1-release)*ramp((t-(b-a))/.038)
        x[i:stop]*=release[:,None]
        if k=='key':
            break

def perform(score,rests=(),silences=()):
    global rng
    dry=np.zeros((LENGTH*SR,2),'f')
    room=np.zeros_like(dry)
    deep=np.zeros(len(dry),'f')
    sends={'key':(.30,.14),'mute':(.18,.03),'bow':(.38,.25),'breath':(.44,.32),
           'wood':(.19,.02),'bell':(.40,.24),'ice':(.45,.15),'friction':(.42,.28),
           'action':(.18,.018),'pedal':(.27,.04),'bolt':(.25,.06),'scrape':(.33,.21),
           'cloud':(.27,.21),'residue':(.36,.45),'reverse':(.28,.09)}
    for j,(at,k,p,d,v,pan,end,col,send) in enumerate(score):
        rng=np.random.default_rng(17011+j)
        if j%140==0: print('At',round(at,2),'s',flush=True)
        if k in ('key','mute','breath'):
            x=piano(p,d,v,k)
            pan+=np.clip((p-60)/324,-.15,.15)
        elif k=='bow': x=bowed(p,end,d,v,col)
        elif k=='friction': x=friction(p,end,d,v)
        elif k in ('action','pedal'): x=action(p,d,v,k,col)
        elif k=='cloud': x=grains(p,d,v,end,col)
        elif k=='residue': x=residue(p,d,v,end,col)
        elif k=='scrape': x=scrape(p,d,v,end,col)
        elif k=='bolt': x=bolt(p,d,v,end,col)
        elif k=='reverse': x=backwards(p,d,v,at+d,rests)
        else: x=modal(p,d,v,k)
        i=round(at*SR)
        # Nothing may start in a splice or outlive it on any bus.
        stop=min(i+len(x),len(dry))
        for a,b in silences:
            if a<=at<b:
                raise ValueError(f'Attack in a silent interval at {at}')
            if at<a:
                stop=min(stop,round(a*SR))
                break
        o=slice(i,stop)
        pan=np.clip(pan,-.94,.94)
        if x.ndim==1: x=x[:,None]
        x=x[:len(dry[o])]*np.array([(1-pan)**.5,(1+pan)**.5],'f')
        if k=='reverse' and abs(at+d-124)<.05:
            # Converge the four bells to the centre in the last 1.8 seconds.
            t=(np.arange(len(x),dtype='f')+i)/SR
            motion=ramp((t-122.2)/1.8)
            moving=pan*(1-.98*motion)
            x[:,0]*=np.sqrt((1-moving)/(1-pan))
            x[:,1]*=np.sqrt((1+moving)/(1+pan))
        articulate(x,at,k,p,d,rests)
        a,b=sends[k]
        dry[o]+=x
        room[o]+=x*(a*send)
        deep[o]+=(x[:,0]+x[:,1])*(.5*b*send)
    sample.cache_clear()
    return space(dry,room,deep,rests,silences)
