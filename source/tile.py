# SPDX-License-Identifier: AGPL-3.0-or-later
"""tile.py SHEETS OUT.png id view [pictures 0,3,7..|start|end|all] [crop x0,y0,x1,y1 in 0..1] [columns]: contact sheet of one view; start/end = the 8 pictures nearest to that end of the movement."""
import sys,json; from PIL import Image,ImageDraw
S,O,e,v=sys.argv[1:5]; w=sys.argv[5] if len(sys.argv)>5 else 'all'; c=[float(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 and sys.argv[6]!='-' else [0,0,1,1]; C=int(sys.argv[7]) if len(sys.argv)>7 else 4
a=json.load(open(f'{S}/{e}/anim.json')); N=a['frames']; I=dict(start=list(range(8)),end=list(range(N-8,N)),all=[round(i*(N-1)/7) for i in range(8)]).get(w) or [int(x) for x in w.split(',')]
im=Image.open(f'{S}/{e}/{v}.webp').convert('RGBA'); W=560; T=480; R=-(-len(I)//C); s=T/max(c[2]-c[0],c[3]-c[1]); tw,th=int((c[2]-c[0])*s),int((c[3]-c[1])*s); Z=Image.new('RGB',(C*tw,R*th),(238,240,242)); d=ImageDraw.Draw(Z)
for k,i in enumerate(I):
    f=im.crop((i%8*W,i//8*W,i%8*W+W,i//8*W+W)).crop(tuple(int(x*W) for x in c)).resize((tw,th),Image.LANCZOS); x,y=k%C*tw,k//C*th; Z.paste(f,(x,y),f); d.text((x+6,y+4),f'{e} {v} {i}/{N-1}',fill=(90,96,104))
Z.save(O)
