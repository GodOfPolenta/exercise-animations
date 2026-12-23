# SPDX-License-Identifier: AGPL-3.0-or-later
"""Still front/back figure for the muscle heat map: one path per muscle and side, same drawing as the animations.
python3 heat.py OUT_DIR -> body-front.svg, body-back.svg, muscles.json"""
import sys,re,json,subprocess,numpy as np
from scipy import ndimage as nd
import moves,anatomy,figure; from figure import *
W=1500; SIZE=1.98
NAMES={'adductors':('Adduttori','legs'),'biceps':('Bicipite','arms'),'brachialis':('Brachiale','arms'),'brachioradialis':('Brachioradiale','arms'),'deltoid-ant':('Deltoide anteriore','shoulders'),'deltoid-lat':('Deltoide laterale','shoulders'),'deltoid-post':('Deltoide posteriore','shoulders'),'forearm-flexors':('Flessori dell\'avambraccio','arms'),'forearm-extensors':('Estensori dell\'avambraccio','arms'),'triceps':('Tricipite','arms'),
'gastrocnemius':('Gastrocnemio','legs'),'soleus':('Soleo','legs'),'peroneus':('Peroneo','legs'),'tibialis-anterior':('Tibiale anteriore','legs'),'gluteus-maximus':('Grande gluteo','legs'),'gluteus-medius':('Medio gluteo','legs'),'tensor-fasciae':('Tensore della fascia lata','legs'),'sartorius':('Sartorio','legs'),'rectus-femoris':('Retto femorale','legs'),'vastus-lateralis':('Vasto laterale','legs'),'vastus-medialis':('Vasto mediale','legs'),'biceps-femoris':('Bicipite femorale','legs'),'semitendinosus':('Semitendinoso','legs'),
'latissimus':('Gran dorsale','back'),'trapezius':('Trapezio','back'),'teres-major':('Grande rotondo','back'),'infraspinatus':('Sottospinato','back'),'erector-spinae':('Erettori spinali','back'),'pectoralis':('Gran pettorale','chest'),'rectus-abdominis':('Retto dell\'addome','core'),'obliques':('Obliqui','core'),'serratus':('Dentato anteriore','core'),'neck':('Collo','neck')}
def potrace(m,turd=12,opt=.5):
    h,w=m.shape; pbm=b'P4\n%d %d\n'%(w,h)+np.packbits(m,axis=1).tobytes()
    o=subprocess.run(['potrace','-b','svg','--flat','-u','1','-t',str(turd),'-O',str(opt),'-a','1.1','-o','-','-'],input=pbm,capture_output=True,check=True).stdout.decode()
    return ' '.join(re.sub(r'\s+',' ',d) for d in re.findall(r' d="([^"]+)"',o))
def pose():
    s=anatomy.Anat(); s.relaxed=True; moves.stand(s,.105,16,.0,1,.945)
    for m in(-1,1):
        sh=s.sho(m); el=sh+unit(A(m*.30,-.05,-1))*UPPER; f=unit(A(m*.13,.17,-1)); s.arm(m,el+f*.326,palm=unit(A(-m*.9,-.42,0)),el=el,flat=unit(A(m*.03,.12,-1)))
    s.head(); return s
def clean(I,fg,sig=3.6):
    """Smooth label map: every pixel goes to the label that is most present around it, small islands disappear."""
    best=np.full(I.shape,-1.,np.float32); out=np.zeros_like(I); H,W_=I.shape; p=16
    for g in np.unique(I[fg]):
        m=I==g; lab,n=nd.label(m)
        if n>1: c=np.bincount(lab.ravel()); c[0]=0; m=c[lab]>=260
        y,x=np.where(m)
        if not len(y): continue
        S=np.s_[max(y.min()-p,0):y.max()+p,max(x.min()-p,0):x.max()+p]; f=nd.gaussian_filter(m[S].astype(np.float32),sig); w=f>best[S]; best[S][w]=f[w]; out[S][w]=g
    j=nd.distance_transform_edt(best<.02,return_distances=False,return_indices=True); return np.where(fg,out[tuple(j)],0)
def view(name,az,out):
    s=pose(); s.widths=(2.2,1.2,1.1); cam=moves.cam(az,8 if az==0 else 5,(0,.0,.925),SIZE,14.); mask,I,D,P,key,(Rt,U,F)=trace(s,cam,W)
    dx=np.gradient(P,axis=1); dy=np.gradient(P,axis=0); N=np.cross(dy,dx); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-12; N*=np.where((N@F)>0,-1,1)[...,None]
    raw=I>0; fg=nd.gaussian_filter(raw*1.,2.2)>.5; lam=np.clip(N@unit(-F*.75+U*.75-Rt*.45),0,1); sg=5.; lam=nd.gaussian_filter(np.where(raw,lam,0),sg)/(nd.gaussian_filter(raw*1.,sg)+1e-6)
    I=np.where(np.isin(I,[1,3,4,5,6]),1,I); skin=np.isin(I,anatomy.SKIN_IDS); J=np.where(skin,7,I); L=clean(J,fg); skin=L==7
    y,x=np.where(fg); x0,x1=x.min()-16,x.max()+17; y0,y1=y.min()-16,y.max()+17; c=lambda M:M[y0:y1,x0:x1]; h,w=y1-y0,x1-x0; R={}
    for g,q in s.mus.items():
        cx=np.mean([p[:,0].mean() for p,_ in q['poly']]); R.setdefault((q['name'],'right' if cx>0 else 'left'),[]).append(g)
    body=['<path class="base" d="%s"/>'%potrace(c(fg)),'<path class="skin" d="%s"/>'%potrace(c(skin))]; seen={}
    for (n,side),gs in sorted(R.items()):
        m=np.isin(L,gs)
        if m.sum()<300: continue
        body.append(f'<path id="{name}-{n}-{side}" class="muscle" data-muscle="{n}" data-side="{side}" style="fill:var(--m-{n},var(--muscle))" d="{potrace(c(m))}"/>'); seen.setdefault(n,[]).append(side)
    hd=np.isin(I,[HEAD,BEARD,HAIR])
    for th in(.86,.74,.62,.50,.38,.26): body.append('<path class="shade" d="%s"/>'%potrace(c(fg&(lam<th)&~hd),90,1.))
    for th in(.93,.975): body.append('<path class="light" d="%s"/>'%potrace(c(fg&(lam>th)&~hd&~skin),90,1.))
    e=np.zeros_like(fg); d=L[1:]!=L[:-1]; e[1:]|=d; e[:-1]|=d; d=L[:,1:]!=L[:,:-1]; e[:,1:]|=d; e[:,:-1]|=d; e&=nd.binary_erosion(fg,iterations=3)
    deep=e&nd.binary_dilation(s.sil&raw,iterations=5)&(nd.distance_transform_edt(fg)>13); fat=lambda M,r:nd.gaussian_filter(nd.distance_transform_edt(~M),1.2)<r if M.any() else M
    lab,n=nd.label(deep,np.ones((3,3))); cn=np.bincount(lab.ravel()); cn[0]=0; deep=cn[lab]>70
    blk=((key==BEARD*16+9)|(key==HAIR*16+9)); hand=mask&~blk&nd.binary_erosion(skin,iterations=4)
    edge=fg&(nd.distance_transform_edt(fg)<4.2)
    body+=['<path class="hair" d="%s"/>'%potrace(c(blk),3),'<path class="line inner" d="%s"/>'%potrace(c(fat(e,1.55)&fg&~blk),6),'<path class="line" d="%s"/>'%potrace(c((fat(deep,2.3)&fg)|hand|edge),6),'<path class="edge" d="%s"/>'%potrace(c(fg))]
    css='.b{--muscle:#dcdce0;--base:#f3f3f4;--skin:#f9e9dc;--line:#2b1e1c;--inner:#77727a;--hair:#2b1e1c;--edge:none;--light:.16}.base{fill:var(--base)}.skin{fill:var(--skin)}.shade{fill:#2c1511;opacity:.055}.light{fill:#fff;opacity:var(--light)}.line{fill:var(--line)}.inner{fill:var(--inner)}.hair{fill:var(--hair)}.edge{fill:none;stroke:var(--edge);stroke-width:3}.shade,.light,.line,.hair,.edge{pointer-events:none}'
    svg=f'<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->\n<svg xmlns="http://www.w3.org/2000/svg" class="b" viewBox="0 0 {w} {h}" role="img" aria-label="{name}"><style>{css}</style><g transform="translate(0,{h}) scale(1,-1)" fill-rule="evenodd">\n'+'\n'.join(body)+'\n</g></svg>\n'
    open(f'{out}/body-{name}.svg','w').write(svg); print(name,w,h,len(svg)//1024,'KB'); return seen,s.warn
if __name__=='__main__':
    o=sys.argv[1]; import os; os.makedirs(o,exist_ok=True); r={}
    for n,a in(('front',0),('back',180)):
        seen,wn=view(n,a,o); print(wn)
        for k,v in seen.items(): r.setdefault(k,{})[n]=v
    r={k:dict(it=NAMES[k][0],group=NAMES[k][1],**v) for k,v in sorted(r.items())}
    json.dump(r,open(o+'/muscles.json','w'),indent=1,ensure_ascii=False); print(len(r),list(r))
