# SPDX-License-Identifier: AGPL-3.0-or-later
"""Home-gym equipment built on the Scene primitives."""
from figure import *
X,Y,Z=A(1,0,0),A(0,1,0),A(0,0,1)
def rack(s,yf,yb,h=2.15,x=.56,g=80,bar=False,zbar=None):
    """Power rack: front uprights at yf, rear ones at yb."""
    for i,(m,y) in enumerate(((-1,yf),(1,yf),(-1,yb),(1,yb))): s.tube(g+i,A(m*x,y,0),A(m*x,y,h),.032)
    for i,m in enumerate((-1,1)): s.tube(g+4+i,A(m*x,yf,.035),A(m*x,yb,.035),.03,X); s.tube(g+6+i,A(m*x,yf,h-.03),A(m*x,yb,h-.03),.03,X)
    s.tube(g+8,A(-x,yb,h-.03),A(x,yb,h-.03),.03)
    if zbar: s.rod(g+9,A(-x,yf,zbar),A(x,yf,zbar),.016)
    else: s.tube(g+9,A(-x,yf,h-.03),A(x,yf,h-.03),.03)
def column(s,o,d,pull,load,high,g=60,out=.45,h=2.12):
    """Plate-loaded lat machine: rods, carriage raised by `pull` metres, high or low pulley. d: towards the lifter.
    Returns the point where the cable leaves the pulley."""
    l=np.cross(d,Z); B=lambda a,b,c:o+l*a+d*b+Z*c
    s.tube(g,B(-.30,0,.03),B(.30,0,.03),.03); s.tube(g+1,B(0,-.02,h),B(0,out if high else .16,h),.03,Z); s.tube(g+2,B(-.13,0,h-.035),B(.13,0,h-.035),.03)
    s.rod(g+3,B(-.10,0,.05),B(-.10,0,h-.05),.013); s.rod(g+4,B(.10,0,.05),B(.10,0,h-.05),.013)
    z=.32+pull; s.box(g+5,B(0,0,z),np.stack([l,d,Z],1),A(.135,.03,.055)); s.rod(g+6,B(-.36,0,z),B(.36,0,z),.024)
    for i,m in enumerate((-1,1)): s.disc(g+7+i,B(m*.19,0,z),l,.025,.17)
    s.line(g+9,B(0,0,z+.05),B(0,0,h))
    if high: p=B(0,out-.03,h-.09); s.disc(g+10,p,l,.012,.055,(.4,)); return p-Z*.05
    p=B(0,.13,.12); s.disc(g+10,p,l,.012,.055,(.4,)); s.tube(g+11,B(0,0,.03),B(0,.18,.03),.03,Z); return p+Z*.03
def adjustable_bench(s,hinge,back,seat_len,back_len,g=40,top_w=.14,feet=True,seat_tilt=0.):
    """hinge: point on top of the pad where seat and backrest meet; back: unit vector up along the backrest (in the yz plane)."""
    n=np.cross(X,back); n=n if n[2]>0 else -n
    sd=unit(A(0,np.cos(seat_tilt),np.sin(seat_tilt))); sd=sd*(1 if back[1]<=0 else -1); sn=A(0,-sd[2],sd[1]) if sd[1]>0 else A(0,sd[2],-sd[1])
    s.box(g,hinge+back*(back_len/2+.01)-n*.035,np.stack([X,np.cross(back,X),back],1),A(top_w,.035,back_len/2),.013)
    s.box(g+1,hinge+sd*(seat_len/2+.01)-sn*.035,np.stack([X,np.cross(sd,X),sd],1),A(top_w,.035,seat_len/2),.013)
    if feet:
        c=hinge+sd*seat_len*.35; e=hinge+back*back_len*.55; y1=e[1]
        s.tube(g+2,A(0,c[1],.05),A(0,c[1],c[2]-.08),.028); s.tube(g+3,A(0,c[1],.05),A(0,y1,.05),.03,Z); s.tube(g+4,A(0,y1,.05),e-n*.08,.024)
        s.tube(g+5,A(-.24,c[1],.03),A(.24,c[1],.03),.03); s.tube(g+6,A(-.24,y1,.03),A(.24,y1,.03),.03)
def jammer(s,hinge_y,hinge_z,ang,L,out,g=100,x=.56,grip=.30,handle=True):
    """Lever arms hinged on the front uprights. ang: from hanging straight down, positive away from the rack (direction `out`=+-1 on y).
    Returns the handle height/depth point (x=0)."""
    e=A(0,hinge_y+out*np.sin(ang)*L,hinge_z-np.cos(ang)*L); u=unit(e-A(0,hinge_y,hinge_z))
    for i,m in enumerate((-1,1)):
        b=g+i*8; s.tube(b,A(m*x,hinge_y,hinge_z)+out*Y*.0,A(m*x,e[1],e[2])+u*.03,.027,X); s.disc(b+1,A(m*(x+.036),hinge_y,hinge_z),X,.010,.075,(.25,))
        s.cyl(b+2,A(m*x,e[1],e[2]),A(m*(x+.24),e[1],e[2]),.025); s.disc(b+3,A(m*(x+.075),e[1],e[2]),X,.028,.17)
        if handle: s.cone(b+4,A(m*x,e[1],e[2]),A(m*(grip-.075),e[1],e[2]),.0155,.0155)
    return e
