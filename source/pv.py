# SPDX-License-Identifier: AGPL-3.0-or-later
"""pv.py FRAMES OUT.mp4 name:view ...: trial video straight from the frames of prev.py."""
import sys,os,json,tempfile,subprocess; from PIL import Image
F,O=sys.argv[1:3]; A=sys.argv[3:]; sys.argv=['x']; import clock; from ren import moves
T=tempfile.mkdtemp(); q=[]
for a in A:
    n,v=a.split(':'); v=int(v); N=len(clock.frames(n)); d=f'{T}/{n}'; os.makedirs(d,exist_ok=True); S=Image.new('RGBA',(4480,560*((N+7)//8)))
    for i in range(N): S.paste(Image.open(f'{F}/{n}-{v}-{i:02d}.png').convert('RGBA'),(i%8*560,i//8*560))
    w=('front','back')[v]; S.save(f'{d}/{w}.webp',quality=92,method=0); json.dump(dict(frames=N,steps=clock.steps(n)),open(d+'/anim.json','w')); q.append(f'{n}:{w}')
subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),'video.py'),T,O,*q],check=True)
