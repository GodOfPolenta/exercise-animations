# SPDX-License-Identifier: AGPL-3.0-or-later
"""video.py SHEETS OUT.mp4 id[:view] ...: films finished sheets exactly as the app shows them (steps of anim.json), one tile per id, 60 fps, two loops of the longest."""
import sys,json,subprocess,numpy as np; from PIL import Image,ImageDraw,ImageFont
S,O=sys.argv[1:3]; Q=[(q+':front').split(':')[:2] for q in sys.argv[3:]]; W=560; FPS=60
try: ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
except OSError: ft=ImageFont.load_default()
T=[]
for e,v in Q:
    a=json.load(open(f'{S}/{e}/anim.json')); im=Image.open(f'{S}/{e}/{v}.webp').convert('RGBA'); L=[]
    for i in range(a['frames']):
        f=im.crop((i%8*W,i//8*W,i%8*W+W,i//8*W+W)); b=Image.new('RGB',(W,W),(238,240,242)); b.paste(f,(0,0),f); ImageDraw.Draw(b).text((12,10),f'{e} {v}',fill=(110,116,124),font=ft); L.append(np.asarray(b))
    c=np.cumsum([m for _,m in a['steps']]); T.append((L,[i for i,_ in a['steps']],c))
c=min(len(T),2 if len(T)<=4 else 3); r=-(-len(T)//c); D=max(t[2][-1] for t in T)*2; Z=np.full((W,W,3),(238,240,242),np.uint8)
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W*c}x{W*r}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-crf','20','-movflags','+faststart',O],stdin=subprocess.PIPE); old=None
for k in range(int(D*FPS/1000)):
    J=[s[min(int(np.searchsorted(u,(k*1000/FPS)%u[-1],'right')),len(s)-1)] for _,s,u in T]
    if J!=old: X=[t[0][j] for t,j in zip(T,J)]+[Z]*(r*c-len(T)); F=np.concatenate([np.concatenate(X[a*c:a*c+c],1) for a in range(r)],0).tobytes(); old=J
    p.stdin.write(F)
p.stdin.close(); sys.exit(p.wait())
