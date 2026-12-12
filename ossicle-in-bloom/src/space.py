"""Acoustic space for Ossicle in Bloom. Stereo synthetic impulse response."""
import numpy as np
from scipy import signal
S=44100
rng=np.random.default_rng(381)
dry=np.load('work/dry.npy')
z=np.load('work/send.npy')
def filt(x,hz,kind='low'):
    return signal.sosfilt(signal.butter(2,hz,btype=kind,fs=S,output='sos'),x).astype('f')
def ir():
    t=np.arange(S*5)/S
    late=rng.standard_normal(t.size)*np.minimum(1,np.maximum(0,t-.023)/.126)
    late=late*(.75+np.sin(t*8.2+.25)**2*.25)
    # Velvet early diffusion and two overlapping, progressively darker tails.
    early=rng.standard_normal(t.size)*(rng.random(t.size)<.032)*(t>.017)*np.exp(-t/.067)
    h=early*6.1+late*np.exp(-t/.358)*.6+filt(late,2800)*np.exp(-t/.77)
    h=filt(filt(h,7900),155,'high')
    response=np.abs(np.fft.rfft(h))
    h*=.53/np.sqrt(np.mean(response[900:7100]**2))
    for d,a in zip([.019,.031,.059,.083,.17,.287,.527,.824],[.087,-.081,.109,.078,.071,-.146,.099,.063]):
        h[round((d+rng.uniform(-.004,.004))*S)]+=a
    return h
for c in (0,1):
    h=ir()
    y=np.zeros_like(z)
    for i in range(0,len(z),12*S):
        v=signal.fftconvolve(h,z[i:i+12*S])
        m=min(len(z)-i,len(v))
        y[i:i+m]+=v[:m]
    def ramp(a,b,g1,g2):
        return np.linspace(g1,g2,round(b*S)-round(a*S),dtype='f')
    def gate(vec,breaks):
        for (a,x),(b,y) in zip(breaks,breaks[1:]):
            vec[round(S*a):round(S*b)]*=ramp(a,b,x,y)
    gate(dry[c],[(75.62,1),(75.77,0),(76.24,0),(76.36,1),(159.69,1),(159.98,0),(160.01,0),(160.1,1)])
    gate(y,[(75.62,1),(75.8,0),(76.25,0),(76.38,1),(159.77,1),(160.1,.83),(162,1)])
    dry[c]+=y
    gate(dry[c],[(0,0),(.094,1),(188.82,1),(191.97,0),(192,0)])
    dry[c]=filt(dry[c],28,'high')
    print(c,'peak',np.max(abs(dry[c])))
np.save('work/mix.npy',dry)
