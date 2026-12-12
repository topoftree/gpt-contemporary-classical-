"""听骨开花 • Ossicle in Bloom
Run from the folder containing out/ and src/. Deterministic stereo event score.
Frequencies are in Hz. Positions on the plate run from 0 to 1, top to bottom.
"""
from pathlib import Path
import json, math
import numpy as np
from scipy import signal as sg
from PIL import Image
from numpy import sin, cos, exp, pi
Path('work').mkdir(exist_ok=True)
S=44100
D=192
N=S*D
TAU=2*pi
R=np.random.default_rng(71113)
u=R.uniform
f32=np.float32
dry=np.zeros((2,N),f32)
send=np.zeros(N,f32)
events=[]
def times(d):
    return np.arange(round(S*d),dtype=f32)/S
def line(t,X,Y):
    return np.interp(t,X,Y).astype(f32)
def ease(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)
def contour(t,a,r):
    return ease(t/a)*ease((t[-1]-t)/r)
def noise(t,lo,hi):
    b=sg.butter(2,[lo,hi],'bandpass',fs=S,output='sos')
    w=sg.sosfilt(b,R.standard_normal(len(t),dtype=f32)).astype(f32)
    return w/(w.std()+1e-6)
def place(at,x,p=0,wet=.35):
    start=round(at*S)
    n=min(N-start,len(x))
    if start<0 or n<=0: return
    x=x[:n]
    angle=(p+1)*(.25*pi)
    dry[0,start:start+n]+=x*cos(angle)
    dry[1,start:start+n]+=x*sin(angle)
    send[start:start+n]+=x*wet
def mark(at,pos,amp,kind):
    events.append([round(at,3),round(float(pos[0]),4),round(float(pos[1]),4),round(float(amp),3),kind])

# Scan a moving slit over the cover. Vertical zones modulate individual partials.
plate=Image.open('out/Ossicle.png').convert('RGB')
rgb=np.asarray(plate,dtype=f32)/255
red=np.maximum(rgb[:,:,0]-rgb[:,:,1]-.18,0)
field=np.asarray(plate.convert('L').resize((192,16)),dtype=f32)/255
# Sample filaments in proportion to the local vermilion excess.
cdf=np.cumsum(red.ravel().astype(float)**1.45)
cdf/=cdf[-1]
def pollen(count):
    y,x=np.unravel_index(np.searchsorted(cdf,R.random(count)),red.shape)
    return sorted(zip(x/red.shape[1],y/red.shape[0]))
sites=[(.518,.52),(.721,.266),(.644,.319),(.47,.459),(.269,.591),(.159,.77)]
motif=[432,648,594,576,504,345.6]
mt=[0,1,1.68,1.8,3,4.625]
mv=[1,.75,.37,.79,.74,.9]

def mallet(f,d=2.8,k=.4):
    # Two materials share a strike. A stiff vibrating shell sits around a
    # pitched prong. Their inharmonic modes have unequal lifetimes.
    t=times(d)
    rel=t/d
    phi=TAU*f*(t+.00075*(1-exp(-t*91))+.000035*sin(31*t))
    x=.88*sin(phi+.21*exp(-32*t)*sin(phi*2.02))*exp(-5.85*rel)
    for i,(m,w,q) in enumerate([(2.003,.27,12),(3.013,.23,11),(4.027,.085,15),
                               (1.417,.28,48),(2.714,.32,36),(4.57,.28,58),
                               (6.856,.18,64),(8.32,.12,88),(11.15,.09,120)]):
        if f*m>14300: continue
        w*= (1.3-k*.45 if i<3 else .35+1.4*k)
        x+=w*sin(phi*m+u(0,TAU))*exp(-q*rel)
    # A slightly mistuned after-image is audible as the first mode dies.
    x+=.22*sin(phi*1.003+1.2)*exp(-4*rel)
    z=t[:min(len(t),int(.06*S))]
    x[:len(z)]+=(.06+.14*k)*noise(z,900,7500)*exp(-z*185)
    return x*contour(t,.0018+.002*(1-k),.02)
def bone(at,f,v=.24,p=0,d=2.8,k=.5,wet=.38,rev=False,pos=None):
    x=mallet(f,d,k)
    place(at,x[::-1]*v if rev else x*v,p,wet)
    mark(at+d if rev else at,pos if pos is not None else (.49+p*.35,.78-.18*math.log2(f/140)),v*2.9,1)
    return x
def tick(at,f,v,p,k=.5,wet=.14,pos=None):
    # The attack slips down in pitch. A few shorter modes scatter on impact.
    t=times(.035+.115*k)
    a=TAU*f*(t+.0011*(1-exp(-t*610)))
    x=sin(a)*exp(-t*(165-89*k))+.39*sin(a*1.613)*exp(-240*t)
    x+=.29*noise(t,1500,9000)*exp(-180*t)
    place(at,x*v*contour(t,.00045,.005),p,wet)
    if pos is not None: mark(at,pos,v*5,2)
def pulse(at,f,v=.35,d=.69,p=0):
    t=times(d)
    a=TAU*(f*t+1.45*(1-exp(-47*t))+.23*(1-exp(-450*t)))
    x=np.tanh(1.12*sin(a)+.34*sin(2*a+.26)+.16*sin(3*a)*exp(-8*t))
    x+=.16*sin(4.718*a)*exp(-77*t)+.08*noise(t,450,4300)*exp(-116*t)
    place(at,v*x*contour(t,.002,.04)*exp(-5*t/d),p,.108)
    mark(at,sites[0],v*1.7,0)
def bass(at,f,d,v=.18,end=None):
    t=times(d)
    q=t/d
    freq=f+.12*sin(4.1*t)+.16*sin(1.43*t)
    if end: freq+=(end-f)*ease((q-.5)*2)
    a=TAU/S*np.cumsum(freq,dtype=float)
    g=.5+.43*cos(5*q+.4)+.07*sin(15*t)
    x=sin(a)+(.41+.26*g)*sin(2*a+.3)+.28*sin(3*a+.24*sin(3*t))+.12*g*sin(a*5.002)
    x=np.tanh(.96*x+.11*sin(7*a)*g*g)
    place(at,x*v*contour(t,min(d*.31,.74),min(d*.5,1.25)),0,.13)
def air(at,d,lo,hi,v,p=0,attack=.62,wet=.43):
    # Sound of air passing over the lip of a hollow structure.
    t=times(d)
    e=line(t,[0,d*attack,d],[0,1,0])
    z=noise(t,lo,hi)*(.64+.22*sin(14*t)+.09*sin(38*t))
    place(at,z*v*ease(e)**1.8,p,wet)

def choir(at,f,d,v=.074,p=0,opening=.61,bend=0,start=.0,stop=1.,wet=.6):
    """A single 'singer'. The height of each slit on the plate is a
    frequency band. Mixed with two migrating vowel resonances."""
    t=times(d)
    q=t/d
    phase=u(0,TAU)
    flutter=.0027*sin(t*TAU*u(4.4,5.2)+phase)*(.66+.33*sin(2.1*t+phase))
    drift=.0026*sin(t*1.63+phase)+.0015*sin(t*2.418)
    a=TAU/S*np.cumsum(f*(1+flutter+drift+bend*(1-ease(q/.75))),dtype=float)
    a+=phase
    x=np.zeros_like(t)
    h=np.linspace(0,1,128)
    path=np.linspace(start,stop,len(h))
    jaw=(.5+.5*sin(5.5*h+phase))*opening
    for j in range(1,16):
        pitch=j*f
        if pitch>9200: break
        slit=np.interp(path,np.linspace(0,1,192),field[16-j])
        body=.65*np.exp(-((pitch-450-365*jaw)/226)**2)
        edge=.5*np.exp(-((pitch-2050+810*jaw)/325)**2)
        high=.29*np.exp(-((pitch-2720)/260)**2)
        w=(.73/j+(body+edge+high)/j**.44)*(.26+slit*1.75)
        if j==1: w+=.36
        x+=sin(a*j+u(0,TAU))*line(q,h,w)
    x+=.035*noise(t,520,2700)
    env=contour(t,d*u(.27,.55),d*u(.3,.48))*(.82+.13*sin(1.92*t+phase)+.05*cos(13*t))
    place(at,x*env*v,p,wet)
def chord(at,notes,d,level=.074,spread=.72,op=.75,bends=()):
    for i,f in enumerate(notes):
        p=[-.26,.45,-.93,.94,-.58,.18][i%6]*spread
        choir(at+u(0,.1*d),f,d*u(.86,1.03),level*(1-i*.042),p,op,
              bends[i] if i<len(bends) else 0.,*( (1.,0.) if i%2 else (0.,1.) ))
def cloud(at,d,count,amp=.1,back=False):
    # A line of red pixels is read as a flock of micro-percussionists.
    for x,y in pollen(count):
        m=1-x if back else x
        a=at+d*m
        f=1120*2**(1.98*(.5-y))*u(.91,1.08)
        v=amp*(.16+.84*sin(pi*m)**2)*u(.28,1.22)
        tick(a,f,v,1.9*x-.95,u(0,1),u(.15,.6),(x,y))
def recite(at,speed=1,scale=1,level=.21,flip=1,notes=motif,spread=.8,length=1,wet=.42):
    for i,f in enumerate(notes):
        p=(2*sites[i][0]-1)*spread*flip
        d=length*[3.8,2.72,.54,3.43,3.2,4.2][i]
        bone(at+mt[i]*speed,scale*f,level*mv[i],p,d,.65 if i!=2 else .85,wet,pos=sites[i])

print("I  /  叩骨",flush=True)
# The five notes and a tiny undecided grace note form the entire seed.
recite(.38,1.32,level=.255)
seed=dry[:,int(.38*S):int(8.38*S)].mean(axis=0).copy()
def granules(at,d,n,v,rate=1,rev=.45,sweep=1):
    # Contract, stretch or fold the first eight seconds without changing
    # the written melody. Each fragment has a raised-cosine window.
    for j in range(n):
        m=u(0,1)
        dur=u(.047,.36)
        t=times(dur)
        read=(m if sweep>0 else 1-m)*7.3+u(-.28,.28)
        pitch=rate*R.choice([.5,1,1,1,1.5,2])*u(.989,1.011)
        pos=(read+t*pitch)*S
        frag=np.interp(pos,seed_index,seed,left=0,right=0).astype(f32)
        if u()<rev: frag=frag[::-1]
        x=frag*sin(pi*t/dur)**2
        place(at+m*d,x*(v*(.2+.8*sin(pi*m))*u(.45,1.2)),np.clip(.8*sin(13*m)+u(-.28,.28),-.96,.96),.68)
seed_index=np.arange(len(seed))
tick(.12,1950,.11,-.46)
for a,f,p in [(1.57,1260,.37),(2.52,789,-.54),(4.02,2700,.71),(5.93,880,-.59),(6.06,1180,-.66)]:
    tick(a,f,.079,p)
air(.6,6.3,215,880,.023,.44)
bass(2.5,54,5.84,.14)
choir(3.2,216,6.9,.086,-.47,.52,.036)
choir(4.75,324,6.52,.072,.45,.75,-.031)
cloud(5.5,3.2,31,.104)
bone(7.35,144,.28,-.28,5,.9)
pulse(7.36,54,.29,1.1)
air(7.36,4.7,360,2120,.033,-.59,.035)
chord(8.02,[144,216,252,396],10.2,.078,bends=[0,.004,-.04,.06])
granules(8.4,6.6,95,.29,.5,.78,-1)
bone(9.87,864,.092,.64,2.32,.1,.72,True)
bone(12.21,216,.287,.22,4.52,.32)
bass(11.79,48,7,.16,54)
bone(14.12,378,.17,-.55,3,.51)
bone(14.21,384,.12,.51,2.97,.65)
cloud(14,4.5,47,.082,True)
air(14.25,4.1,1200,5800,.026,.21,.84)
recite(17.27,.78,.75,.219,-1,length=.81)
pulse(17.26,72,.305,1.01)
chord(17.34,[108,162,216,259.2],7.52,.085,op=1.)
bass(18.92,43.2,5.9,.172)
bone(21,108,.26,-.13,3.2,.79)
for j in range(16):
    a=22.2+2.27*(1-(1-j/16)**1.76)
    tick(a,424*1.066**j,.18*(1-j/21),.74-j*.087)
chord(22.4,[144,216,288,405],9.32,.096,bends=[-.034,.02,0,.05])
bass(24.15,54,7.7,.186)
bone(24.5,216,.27,-.3,4.48)
bone(26.91,324,.174,.45,2.9)
bone(27.39,336,.137,-.52,1.6)
granules(25.4,6.33,127,.31,1,.87)
air(26.42,5.58,310,3800,.055,0,.9)
cloud(27.26,4.46,56,.09)
for j,f in enumerate([108,144,216,288,324,432]):
    bone(31.84-1.42-j*.287,f,.12-j*.008,(-1)**j*.52,1.42+j*.287,.34,.45,True)

print("II /  抽丝",flush=True)
# Eleven four-second measures. One hand divides by 7, another by 11,
# the low membrane by 16. Subtract attacks instead of looping a beat.
harmony=[
(54,[108,162,216,288,324,432,504]),
(48,[96,144,216,256,288,384,432]),
(43.2,[129.6,172.8,216,259.2,324,432,518.4]),
(48,[144,192,216,288,336,384,432]),
(54,[108,162,216,270,324,432,540]),
(63,[126,168,189,252,336,378,504]),
(57.6,[115.2,172.8,230.4,259.2,345.6,432,518.4]),
(43.2,[86.4,129.6,172.8,216,259.2,345.6,432]),
(48,[96,144,192,256,288,360,432]),
(54,[108,162,216,288,324,396,432]),
(54,[108,162,216,288,324,432,594])]
def machine(a,k,h,strong=1,climax=False):
    root,notes=h
    choices=[[0,6,10,13],[0,3,9,14],[0,7,10],[0,3,6,11,12.5]]
    for j in choices[k%4]:
        pulse(a+j*.25,root if j in (0,10,9) else root*1.5,
              strong*(.391 if j==0 else .273 if j%2==0 else .203),
              .86 if j==0 else .5)
    for j in range(7):
        if (j+k*3)%7==5:continue
        idx=[1,4,3,2,5,2,3][j] if k%3!=2 else [3,1,5,3,4,2,6][j]
        f=notes[idx]
        tm=a+4*j/7+.007*sin(4*k+j)
        v=[.165,.087,.145,.113,.096,.135,.087][j]*strong
        p=.56*sin(1.17*j+.46*k)
        bone(tm,f,v,p,u(.55,1.59),.67,.27)
        if j in (2,5) and k%2:
            tick(tm+.046,f*4,.102,p*.88,.75)
    for j in range(11):
        if (j*3+k)%11<(5 if not climax else 3): continue
        f=notes[(j+4*k)%6+1]
        tm=a+4*j/11+.021
        p=.83*cos(j*1.176-.65*k)
        tick(tm,4.71*f,.111*strong,p,.45,.24)
        if (j+k)%4==0:
            bone(tm,f*2,.077*strong,p,.61,.43,.36)
    # Folded paper/snapping sound, with a ghost just ahead of alternating hits.
    for j in ([4,12] if k%3!=2 else [5.5,12]):
        tm=a+j*.25
        z=times(.27)
        x=noise(z,830,7100)*(.19+.81*cos(87*z)**2)*exp(-25*z)
        x+=(sin(TAU*202*z+.95*sin(TAU*174*z))+.28*sin(TAU*366*z))*exp(-21*z)
        place(tm,x*contour(z,.0009,.04)*.135*strong,.16*cos(k),.36)
        if (k+j)%3==1: air(tm-.167,.15,2200,6700,.039,.5,.88)
        if climax:
            for l in range(3):
                tick(tm+.12+l*.0625,2850-332*l,.076-.014*l,-.53+.37*l)
for k,h in enumerate(harmony):
    a=32+4*k
    root,n=h
    machine(a,k,h,[.91,.94,.93,.81,1,.95,1,.84,1,1,.9][k])
    if k not in (3,7,10): bass(a+.09,root,3.92,.146)
    else: bass(a+.09,root,2.47,.14)
    if k in (1,3,5,7,9):
        chord(a-.77,n[1:5],5.3,.074,.96,1)
    if k in (2,5,8):
        cloud(a+1.08,2.83,32,.118,k==5)
    if k==3 or k==7:
        bone(a+2,n[5],.152,.24,1.94,.8,.53,True)
        air(a+2,2,620,4300,.045,-.45,.91)
recite(39.93,1,1,.164,length=.9)
recite(48.44,.84,1,.18,1,[432,648,540,540,504,378],.77,.82)
recite(55.94,1,.8,.204,-1)
granules(61,7.27,154,.241,1.5,.27)
recite(64.5,1.5,1,.191,1,[384,576,540,504,432,324])
chord(70,[108,216,324,432,594],6,.084,bends=[.02,0,-.034,.02,-.07])
cloud(70.32,5,108,.119,True)
air(71.95,3.94,460,5800,.056,.28,.78)
for j in range(13):
    bone(74.03+1.561*(1-(1-j/13)**1.8),[216,324,432,576,648][j%5]*(1+j*.0009),
         .127,.84*sin(j*.4),.33,.84,.16)
# A dry excision of the whole acoustic space is applied later.
print("III / 悬停",flush=True)
tick(76.39,1020,.132,.56)
bone(76.68,432,.18,.25,5,.17,.81)
granules(76.8,10.8,316,.313,.5,.93,-1)
choir(77.03,428.7,9.0,.068,-.63,.62,.07)
choir(78.08,435.3,9.61,.064,.69,.8,-.087)
chord(79.42,[108,162,216,270],9.82,.082,1,.88,[.08,-.06,.04,-.09])
bass(80,54,8.6,.153,48)
air(80,9.3,430,1830,.044,-.37,.66)
for j,f in enumerate(motif[::-1]):
    d=2.98+.43*j
    bone(86.72+j*.238-d,f*.5,.15,.52*cos(j),d,.76,.64,True)
bone(87.95,96,.282,-.2,6.21,.73,.61)
chord(86.23,[96,144,192,288,336,432],10.8,.092,.93,.75)
bass(88,48,8.43,.198)
cloud(88.21,7.53,45,.102,True)
granules(88.29,13.73,346,.278,1,.87)
recite(91.28,1.63,.5,.207,-1,length=1.37,wet=.76)
chord(93.8,[129.6,172.8,216,259.2,324],7.81,.093,1,1,[-.06,.06,0,.04,.02])
chord(98.27,[108,162,216,288,324,432],6.3,.095,1,.8,[-.08,.08,-.06,.06,-.04,.04])
bass(96.63,43.2,4.96,.16,54)
air(97.5,6.47,150,5300,.056,0,.93)
for j in range(31):
    tick(99.12+4.84*(1-(1-j/31)**2),460*1.052**j,.18,.67*cos(j*.43),.87)
cloud(100.65,3.32,89,.127)

print("IV /  盛放",flush=True)
# Two versions of the refrain overlap. Accelerated high answers play
# across an augmented low melody. In the middle all percussion evaporates.
progression=[0,1,2,3,4,5,6,7,8,9,2,8,0,0]
for k,index in enumerate(progression):
    a=104+k*4
    h=harmony[index]
    root,n=h
    if k<6 or 8<=k<13: machine(a,k+3,h,.96,True)
    if k in (0,2,4,6,8,10,12):
        pulse(a,root,.333,1.42)
        air(a,3.37,920,6210,.035,.6*(-1)**(k//2),.018)
    bass(a+.06,root,4.12,.18 if k!=7 else .138)
    chord(a-1.1,n[1:6],6.45,.081 if k not in (6,7) else .1,.98,1.)
    if k not in (6,7,13):
        for j,step in enumerate([0,3,5,7,9,12,14]):
            i=[5,4,2,3,5,6,3][(j+k)%7]
            f=n[i]*(2 if (k+j)%5==1 else 1)
            p=.77*sin(1.334*k+j)
            bone(a+.125+.25*step+u(-.012,.012),f,.106 if j%3==0 else .069,p,u(.73,1.84),.33,.56)
    if k in (1,3,8,10,11,12):
        cloud(a+.4,3.6,44,.098,not k%2)
    if k in (3,5,7,11,12):
        for j in range(3):
            bone(a+2-.3*j,n[4-j],.143,.62*cos(3*j),1.94+.3*j,.4,.47,True)
    if k in (5,7,9,11,12):
        air(a+1.05,2.94,470,4600,.051,-.4,.93)
recite(104,1.49,1,.221,-1,length=1.31)
recite(108.3,.75,.5,.179,1,spread=1,length=.71)
recite(112.04,1.58,1,.213,1,[432,648,561.6,518.4,432,384])
recite(120,1.38,1,.227,1,[432,648,594,540,504,378])
recite(124.68,.73,1.5,.121,-1,length=.62)
granules(126.9,8.8,228,.312,.75,.83,-1)
recite(128.3,1.21,.8,.245,-1,spread=1.27,length=1.18)
bone(134.96,432,.219,0,1,.84,.4,True)
recite(136,1.8,1,.231,1,[384,576,528,504,432,345.6])
recite(137.97,.97,1.5,.147,-1,length=.96)
granules(140,15,397,.244,1.5,.48)
recite(144,1.58,1,.222,-1)
recite(148,.86,.75,.182)
recite(152,1,.5,.25,1,length=1.3)
for j,f in enumerate([108,162,216,252,288,324,432,504,576,648,864,1188,1296]):
    a=155.84+j*j*.019
    bone(a,f,.214/(1+.09*j),-.76+j*.126,3.48,.78,.62)
chord(155,[108,162,216,324,432,648],6.22,.076,.91,.92,[-.018,.021,0,-.012,.009,-.013])
cloud(155.42,4.06,150,.1)
air(156.71,3.18,460,8400,.054,0,.7)
print("V  /  余听",flush=True)
# Only the resonant tail passes through the hinge at 160.
granules(160.08,8.67,127,.29,.5,.82,-1)
choir(160.08,216,9.22,.079,.4,.74,-.01)
choir(161.46,144,8.81,.073,-.46,.87,.04)
bass(160.14,54,8,.138)
for j in range(6):
    i=5-j
    bone(161.34+(4.625-mt[i])*1.97,motif[i]/2,.214*mv[i],-.74+j*.29,4.53,.35,.63,pos=sites[i])
cloud(165.4,6.8,23,.072)
air(167.65,6.3,390,1670,.036,-.43,.49)
chord(168.2,[108,162,216,324],10.16,.075,1,.57)
bass(170,54,7.47,.14)
recite(173.25,1.42,1,.184,-1,length=1.47,wet=.67)
choir(176.8,216,8.1,.067,.58,.83,.005)
granules(178,7,92,.245,1,.95)
bone(181.88,144,.201,-.32,5.7,.37,.47)
bone(183.44,216,.143,.46,4.48,.4,.52)
bone(184.16,432,.109,-.14,3.58,.28,.39,True)
bone(187.781,432,.137,.06,3.62,.32,.51,pos=sites[0])
tick(189.24,1950,.057,.46)
events.sort()
Path('work/events.json').write_text(json.dumps(events,separators=(',',':')))
np.save('work/dry.npy',dry)
np.save('work/send.npy',send)
print(len(events),'visual cues • done',flush=True)
