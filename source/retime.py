# SPDX-License-Identifier: AGPL-3.0-or-later
"""retime.py ids...: write the timing of clock.py into the finished animations of these exercises, both styles, without rendering or compressing again.

It works only while the pictures stay the same: the longer of the two ways must keep its length."""
import sys,struct
from pathlib import Path
IDS=sys.argv[1:]; sys.argv=sys.argv[:1]
from ren import moves,VW
import clock
A=Path(__file__).resolve().parent.parent/'animations'
short={getattr(moves,n).id:n for n in VW if hasattr(getattr(moves,n,None),'id')}
for e in IDS:
    t=0; D=[]
    for _,m in clock.steps(short[e]): D.append(round(t+m)-round(t)); t+=m
    for p in [d/f'{e}-{v}.webp' for d in(A,A/'3d') for v in('front','back')]:
        b=bytearray(p.read_bytes()); i=12; at=[]
        while i<len(b):
            k,z=struct.unpack('<4sI',b[i:i+8])
            if k==b'ANMF': at.append(i+20)   # after the chunk header: x, y, width, height (3 bytes each), then 3 bytes of milliseconds
            i+=8+z+z%2
        if len(at)!=len(D): sys.exit(f'{p.name}: {len(at)} pictures in the file, {len(D)} in the sources: render it again')
        for i,m in zip(at,D): b[i:i+3]=m.to_bytes(3,'little')
        p.write_bytes(b)
    print(e,f'{t/1000:.2f} s')
