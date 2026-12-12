"""Render the music, stereo space, and self-contained HTML in sequence."""
from pathlib import Path
import os, subprocess, sys

if __name__=='__main__':
    root=Path(__file__).resolve().parent
    os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
    if not (root/'out/Ossicle.png').exists():
        raise FileNotFoundError('Keep the included cover at out/Ossicle.png')
    for name in ('score','space','master','assemble'):
        subprocess.run([sys.executable, str(root/f'src/{name}.py')],cwd=root,check=True)
