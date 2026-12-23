# SPDX-License-Identifier: AGPL-3.0-or-later
"""MakeHuman base mesh (CC0) -> muscular man in rest pose, metres, z up, facing +y, joints and skin weights."""
import numpy as np,gzip,json,glob,os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'makehuman','')
def load(mix):
    V=[];F=[];G={};g=None
    for l in open(D+'3dobjs/base.obj'):
        if l[:2]=='v ': V.append([float(x) for x in l.split()[1:4]])
        elif l[:2]=='g ': g=l.split()[1]; G.setdefault(g,[])
        elif l[:2]=='f ': G[g].append([int(x.split('/')[0])-1 for x in l.split()[1:]])
    V=np.array(V)
    for n,w in mix.items():
        f=glob.glob(D+'targets/**/'+n+'.target.gz',recursive=True); assert len(f)==1,(n,f)
        for l in gzip.open(f[0],'rt'):
            p=l.split()
            if len(p)==4 and p[0][0]!='#': V[int(p[0])]+=w*np.array([float(x) for x in p[1:]])
    raw=V.copy(); V=np.stack([-V[:,0],V[:,2],V[:,1]],1)*.1   # y up, +z front -> z up, +y front; his right is -x... x mirrored back below
    V[:,0]*=1
    J={k[6:]:V[sorted({i for f in v for i in f})].mean(0) for k,v in G.items() if k.startswith('joint-')}
    return V,G,J
if __name__=='__main__':
    V,G,J=load({'universal-male-young-maxmuscle-averageweight':1,'caucasian-male-young':1}); b=np.unique(np.array([i for f in G['body'] for i in f])); print(len(b),V[b].min(0),V[b].max(0)); print({k:v.round(3).tolist() for k,v in J.items() if not k[0:1]=='r' or 1})
