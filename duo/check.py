from pathlib import Path
from zipfile import ZipFile
import json, re, base64,csv
d=Path(__file__).parent
p=d.parent
page=(d/'Records-Residual.html').read_bytes()
if (d/'Records-offline.zip').exists():
    with ZipFile(d/'Records-offline.zip') as z:
        assert z.namelist()==['index.html'] and z.read('index.html')==page
assert page.count(b'<article data-start')==16 and page.count(b'<canvas ')==8
assert page.count(b'<audio hidden')==2 and b'audio controls' not in page and b'<hr' not in page
assert not re.search(b'@[A-Z_]+@',page)
assert (d/'assets/spectrum.bin').stat().st_size==276*18*96
audio=re.findall(b'data:audio/mpeg;base64,([^"]+)',page)
assert len(audio)==2
a=re.search(b'data:audio/mpeg;base64,([^"]+)',(p/'incision/Incision.html').read_bytes())
assert a[1]==audio[0]
assert base64.b64decode(audio[1],validate=True)==(d/'assets/Residual.mp3').read_bytes()
sleeves=re.findall(rb'data:image/jpeg;base64,([^"]+)',page)
assert len(sleeves)==2
assert base64.b64decode(sleeves[1],validate=True)==(d/'assets/cover.jpg').read_bytes()
events=list(csv.DictReader((d/'assets/events.csv').open()))
end=[e for e in events if float(e['time'])>=242]
assert len(end)==20 and all(e['part'] in {'grain','difference'} and e['bank'] for e in end)
assert all(any(x['bank']==e['bank'].split()[0] and x['part'] not in {'difference','grain'} and float(x['time'])<242 for x in events) for e in end)
print('Two embedded recordings, sixteen panels, both covers, all 20 coda entries trace back to the residual bank.')
