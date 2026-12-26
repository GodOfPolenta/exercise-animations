# SPDX-License-Identifier: AGPL-3.0-or-later
"""Adjustable bench in the shape of a common home gym bench (short seat, long back pad on a ladder, one front foot, wide rear foot on wheels), drawn from public photos; no logo."""
from figure import *
import moves,gear
from sculpt import WOMAN
X,Y,Z=A(1,0,0),A(0,1,0),A(0,0,1)
def bench(s,hinge,back,d,seat_len,back_len,w=.14,sn=Z,seat_dir=None):
    """hinge: top of the pads where they meet. back: unit vector along the back pad. d: horizontal, from the hinge towards the feet of the lifter."""
    hinge=np.array(hinge,float); sd=d if seat_dir is None else seat_dir; n=np.cross(X,back); n=n if n[2]>0 else -n; T=.032; g=40
    pad=lambda c,u,nn,L:s.box(g,c,np.stack([X,np.cross(u,X),u],1),A(w,T,L/2),.013)
    pad(hinge+back*(back_len/2+.008)-n*T,back,n,back_len); pad(hinge+sd*(seat_len/2+.008)-sn*T,sd,sn,seat_len)
    s.box(41,hinge+back*back_len*.45-n*(2*T+.012),np.stack([X,np.cross(back,X),back],1),A(.045,.012,back_len*.40),.003); s.box(41,hinge+sd*seat_len*.45-sn*(2*T+.012),np.stack([X,np.cross(sd,X),sd],1),A(.045,.012,seat_len*.40),.003)
    c=hinge*A(0,1,0); P=lambda a,z:c+d*a+Z*z; q=hinge[2]-2*T-.075; f=seat_len*.80; r=-min(max(.62,back_len*.95),.90)
    top=P(-.07,q); B=[(1-t)**3*P(f-.02,.055)+3*t*(1-t)**2*P(.02,.03)+3*t*t*(1-t)*P(.05,q-.01)+t**3*top for t in np.linspace(0,1,24)]   # front foot, curve, hinge
    s.sweep=getattr(s,'sweep',[])+[(np.array(B),.026)]
    e=P(r+.03,.065); s.tube(42,top,e,.026,X); s.box(43,P(f,.022),np.eye(3),A(.17,.040,.022),.006); s.box(43,P(r,.034),np.eye(3),A(.27,.034,.026),.006)   # beam, feet
    for m in(-1,1): s.box(43,P(r,.012)+X*m*.24,np.eye(3),A(.045,.045,.012),.004); s.disc(44,P(r-.045,.040)+X*m*.20,X,.012,.030); s.tube(45,P(-.012,q-.02)+X*m*.034,hinge-Z*(2*T+.01)+X*m*.034,.010,Y,.045)
    s.tube(46,P(f,.04),hinge+sd*f-sn*(2*T+.015),.020,X); s.rod(46,P(f,.20)-X*.02,P(f,.20)+X*.075,.009)
    u=e-top; at=lambda k:top+u*k
    for k in(.16,.30,.44,.58,.72): s.box(47,at(k)+Z*.034,np.stack([X,unit(u),np.cross(X,unit(u))],1),A(.026,.010,.016),.002)
    a=hinge+back*back_len*.46-n*(2*T+.02); L=.40; ks=np.linspace(.12,.80,60); k=ks[np.argmin([abs(np.linalg.norm(at(k)-a)-max(L,a[2]*.62)) for k in ks])]
    for m in(-1,1): s.tube(48,a+X*m*.042,at(k)+Z*.03+X*m*.042,.012,Y,.020)
    s.rod(49,at(k)+Z*.035-X*.09,at(k)+Z*.035+X*.09,.010)
def flat(s,top,y0,y1): bench(s,A(0,y1-.30,top),-Y,Y,.30,y1-.30-y0)
def adjustable(s,hinge,back,seat_len,back_len,g=40,top_w=.14,feet=True,seat_tilt=0.):
    d=Y if back[1]<=0 else -Y; sd=unit(d*np.cos(seat_tilt)+Z*np.sin(seat_tilt)); sn=Z*np.cos(seat_tilt)-d*np.sin(seat_tilt); bench(s,hinge,back,d,seat_len,back_len,top_w,sn,sd)
def install(Man):
    """Every exercise that uses the bench gets this one, the leg machine attachment included."""
    Man.bench=flat; moves.adjustable_bench=adjustable; lc,le=moves.legcurl,moves.legext
    def strip(s,ids): s.p=[p for p in s.p if int(p[0]) not in ids]
    def legcurl(t): s,c=lc(t); strip(s,range(40,47)); bench(s,A(0,-.02,.52-(0 if WOMAN else .011)),Y,-Y,.36,.86,.15); return s,c
    for n,f,o in(('legcurl',legcurl,lc),): f.__dict__.update(o.__dict__); setattr(moves,n,f)
    def legext(t,adj=adjustable):
        moves.adjustable_bench=lambda s,*a,**k:None; s,c=le(t); moves.adjustable_bench=adj; strip(s,range(40,49)); bench(s,A(0,-.10,.545),moves.upright(-18)@Z,Y,.46 if WOMAN else .435,.78,.15); return s,c
    legext.__dict__.update(le.__dict__); moves.legext=legext
