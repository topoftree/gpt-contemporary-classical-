from pathlib import Path
from base64 import b64encode
from mutagen.mp3 import MP3
import numpy as np
from scipy import signal
import soundfile as sf
import re
base=Path("src")
page=(base/'index.html').read_text()
def sub(k,v):
    global page
    if isinstance(v,bytes): v=b64encode(v).decode('ascii')
    page=page.replace('%%'+k+'%%',v)
for script in ('player','instrument','garden'):
    sub(script.upper(),(base/(script+'.js')).read_text())
sub('LICENSE',(base/'OFL.txt').read_text().replace('--','–'))
sub('EVENTS',Path('work/events.json').read_text())
sub('METER',Path('work/meter.json').read_text())
sub('FONT',(base/'specimen.woff2').read_bytes())
sub('PLATE',Path('out/Ossicle.png').read_bytes())
mp=Path('out/Ossicle.mp3')
sub('MP3',mp.read_bytes()[MP3(mp).tags.size:])
seed=sf.read("out/Ossicle.flac",frames=8*44100,dtype="float32")[0].mean(axis=1)
seed=signal.resample_poly(seed,1,2)
sub('SEED',(seed*(29600/abs(seed).max())).astype('<i2').tobytes())
assert not re.search('%%[A-Z]+%%',page)
Path('out/Ossicle.html').write_text(page)
print('HTML',len(page))
