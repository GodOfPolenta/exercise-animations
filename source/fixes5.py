# SPDX-License-Identifier: AGPL-3.0-or-later
"""Fifth round of corrections: every published exercise measured again (audit.py) and looked at by the independent reviewers of docs/reviewers.md. Bars that stopped in the air now touch the body, straight ends are straight. Applied last."""
import common,moves,fixes
import numpy as np
from fixes2 import patch
from fixes4 import tempo
from scipy.interpolate import PchipInterpolator as curve
from scipy.optimize import brentq
from sculpt import WOMAN
from views import V as VW
W=lambda man,woman: woman if WOMAN else man
def install():
    # --- the load touches the body where it should ---
    patch('squat',('.485,-.118',f'.485,{W(-.099,-.097)}')); patch('smithsquat',('.485,-.118','.485,-.098'))
    patch('bbrow',('A(0,-.335,.09+np.sqrt(.795**2-.28**2))','A(0,-.300,.09+np.sqrt(.795**2-.245**2))'),('A(0,.172,.205)',f'A(0,{W(.137,.135)},.205)'))
    q=np.linspace(0,1,9); track=lambda n,man,woman: setattr(moves,n,curve(q,W(man,woman)))   # how far forward the load is, measured on the skin of each figure: it slides along the legs
    track('dl_by',[.012,.034,.042,.037,.027,.026,.050,.085,.122],[.012,.031,.040,.039,.031,.019,.028,.062,.104]); moves.dl_dy=curve([0,.4,1],[.045,.03,-.150]); moves.dl_lean=curve([0,.22,.45,.75,1],[63,60,49,20,-1])
    moves.dl_low=brentq(lambda q:common.hinge(moves.dl_by(0),moves.dl_dy(0),moves.dl_lean(0),q,common.G)[2]-.225,.40,.80)
    patch('deadlift',('_by(t)','dl_by(t)'),('_lean(t)','dl_lean(t)'),('_dy(t)','dl_dy(t)'),('_low+(.853-_low)','dl_low+(.853-dl_low)'))
    patch('goblet',('A(0,.260,.335)',f'A(0,{W(.212,.199)},.335)'))
    patch('pallof',('mix(.265,.572,q)','mix(.175,.572,q)'))
    patch('cablerow',('A(0,.200,.425)','A(0,.135,.390)'),('A(m*.17,.895,.215)','A(m*.17,.885,.2125)'),('s.head(.03)','s.box(40,A(0,-.01,.0275),np.eye(3),A(.19,.19,.0275),.014); s.head(.03)'))
    patch('benchrow',('A(m*.16,.858,.400)','A(m*.16,.867,.404)'),('A(0,.178,zt+.300)','A(0,.128,zt+.300)'))
    patch('sapd',('mix(.638,.618,t)','mix(.646,.631,t)'),('mix(122,14,t)',f'mix(122,{W(5,3)},t)'))
    track('rdl_by',[.147,.123,.098,.074,.053,.024,.015,.002,-.022],[.134,.104,.077,.053,.037,.019,.013,.003,-.016])
    track('dbrdl_by',[.221,.191,.163,.138,.115,.093,.075,.053,.028],[.207,.174,.145,.121,.102,.087,.077,.059,.033])
    patch('dbrdl',('mix(.195,.075,ease(0,1,t)*.6+.4*t)','float(dbrdl_by(t))'),('mix(.0,-.385,t)','mix(.0,-.365,t)')); patch('rdl',('mix(.0,-.385,t)','mix(.0,-.335,t)'),('by=mix(.153,-.015,t)','by=float(rdl_by(t))'))
    if not WOMAN: patch('incbb',('A(0,.150,.390)','A(0,.162,.390)'))
    patch('cablelat',("s.arm(-1,s.sho(-1)+A(-.045+WOMAN*.036,.10,-.50),A(-1,-.75,-.1),A(1,-.1,-.1),flat=A(.35,.75,-.55))","o,R=s.fr['pelvis']; s.arm(-1,o+R@A(-.180,.030,.115),A(-1,-.35,.0),R@A(1,-.1,0),flat=R@A(.25,.75,-.62))"))
    # --- the whole range ---
    patch('fwdlunge',('.545,E5(.40,1.)','.485,E5(.40,1.)'),('A(m*.06,.02,-.615)','A(m*(.06+.016*np.sin(np.pi*t)),.02,-.615)'))
    patch('lunge',('mix(.94,.545,t**1.1)','mix(.94,.485,t**1.1)'),('A(m*.05,.02,-.6205)','A(m*(.060+.020*np.sin(np.pi*t)),.02,-.6205)'))
    patch('shrug',('stand(s,.12,12,.0,2); s.lift=.052*t','s.lift=.077*t; stand(s,.12,12,.0,2)')); tempo('shrug',1.1,1.7,.5,.35)
    patch('ringpull',('mix(.606,.105,t)',f'mix({W(.620,.638)},.105,t)'))
    if WOMAN: patch('sledpress',('x=.255','x=.266'))
    patch('sledpress',('mix(.838,.595,t)','mix(.853,.595,t)')); patch('hack',('.838**2','.853**2'))
    patch('ringdip',('mix(.620,.385,t)','mix(.620,.335,t)')); patch('pushup',('mix(.560,.215,t)','mix(.560,.180,t)')); patch('diamond',('.235,t)','.205,t)'),('A(m*.078,-.150','A(m*.083,-.150'))
    tempo('pushup',1.8,1.3,.35,.4); tempo('ringpush',1.8,1.3,.35,.4); tempo('diamond',1.8,1.3,.35,.4)
    patch('superman',('d*.600','d*.624')); tempo('superman',1.1,1.7,.7,.45)
    if not WOMAN: patch('pecdeck',('mix(2,101,t)','mix(2,105,t)'))
    patch('mlegext',('mix(-4,85,t)','mix(-4,83,t)'))
    patch('incdb',('A(m*.68,.42,-.52)','A(m*.68,.40,-.66)'))
    patch('calf',('hs+.002+.007*max(0,np.sin(p))','hs+.002+.009*max(0,np.sin(p))')); tempo('calf',1.1,1.7,.5,.45)
    # --- hanging: the body stays under the bar ---
    legs=('hip+A(m*.07,-.16,-.80)','hip+A(m*.07,mix(-.12,.10,t),-.81)'); toes=('A(0,.55,-1),Y,up=A(0,.6,.8)','A(0,.62,-.9),Y,up=A(0,.75,.62)')
    fixes.SRC['pullupbar']=fixes.SRC['pullup'].replace('def pullup(','def pullupbar(',1); fixes.SRC.pop('pullup')   # the source kept under that name is the one of the bar; pull-up is the neutral grip of more.py
    patch('pullupbar',('s=Scene()','s=moves.Scene()'),legs,toes,('mix(.6165,.050,t)','mix(.621,.045,t)'),('mix(-.01,-.165,t)','mix(-.01,-.146,t)-.022*np.sin(np.pi*t)'),('mix(-2,-13,t)','mix(-2,-11,t)'))
    patch('chinup',legs,toes,('mix(-.01,-.170,t)','mix(-.01,-.135,t)'),('mix(-2,-15,t)','mix(-2,-12,t)'))
    patch('bandpull',('mix(-.110,-.195,t)','mix(-.110,-.150,t)'),('mix(-3,-13,t)','mix(-3,-9,t)'))
    patch('legraise',('sh=A(0,mix(-.0,-.05,k),zb-.619)','yb=-.17*k*k*(3-2*k); sh=A(0,yb,zb-np.sqrt(.619**2-yb*yb))'))
    # --- elbows, hands, balance ---
    patch('banddip',('A(-m*.02,-1,-.05)','A(m*.06,-1,-.05)')); VW['banddip']=(VW['banddip'][0],(-84,6)+VW['banddip'][1][2:],VW['banddip'][2])
    patch('dbpress',('mix(.235,.035,q**1.2)','mix(.165,.035,q**1.2)'))
    patch('bulgarian',('top+.052','top+.031'),('A(-.10,.30,.09)','A(-.10,.21,.09)'),('mix(6,15,t)','mix(6,23,t)'),('mix(.855,.565,t)','mix(.900,.480,t)'))
    patch('dbsquat',('mix(.105,.27,','mix(.138,.290,')); patch('hammer',('h=h+X*m*.0','h=h+X*m*'+W('.048','.054')+'*(1-t)'))
    if not WOMAN: patch('woodchop',('ax*.041*m','ax*.047*m'))
    patch('ohtri',('A(0,.0,.915)','A(0,.0,.905)'))
    patch('facepull',('stand(s,.14,12,.0,-3)','stand(s,.14,12,.02,-9)'),('A(0,1.25,0)','A(0,1.36,0)'))
    # --- gear ---
    patch('cablefly',('A(m*1.26,.10,0)','A(m*1.26,-.28,0)'))
    patch('seatcurl',("s.tube(92,A(0,k0[1]-.31,hip[2]-.215),A(.335,k0[1]-.0,hip[2]-.15),.022,Z); ",""),('s.head(.12)','s.head(-.16)'))
    patch('jleg',('s.head(.12)','s.head(-.06)'),('py=.68','py=.45'),('return c,-d,tg','k=np.radians(-10); return c,-d*np.cos(k)-tg*np.sin(k),tg*np.cos(k)-d*np.sin(k)'),('D_(a)-.838','D_(a)-.850'),('x=.56,handle=False','x=.625,handle=False'),('A(.555,.012,.165)','A(.620,.012,.165)'))
    patch('jincline',('back=55,pz=1.80,off=.205','back=75,pz=1.80,off=.165'))
    patch('hipthrust',W(('mix(.172,.160,t),mix(.062,','mix(.180,.162,t),mix(.090,'),('mix(.172,.140,min(1,2*t)),mix(.062,','mix(.176,.140,min(1,2*t)),mix(.078,')))
    patch('preacher',('upright(9)','upright(20)'),('mid=sh+ua*.20-n*.088','mid=sh+ua*.270-n*.092'),('A(.27,.030,.145)','A(.27,.030,.105)'),('s.head(.02)','s.head(.14)'))
    patch('backext',('ld*.20+fr*.135,np.stack([X,fr,-ld],1),A(.20,.035,.13)','ld*.222+fr*.161,np.stack([X,fr,-ld],1),A(.20,.035,.115)'),('ld*.20+fr*.17','ld*.20+fr*.18'))
    patch('seatcalf',('s=S(); hip','s=S(); s.deck=.13; hip'))
    patch('csrow',('A(m*.55,.6,-.7)','A(m*.95,.6,-.7)'),('A(m*.30,-.62,.131)','A(m*.325,-.62,.131)'),('zc,.15,.70','zc,.12,.70')); patch('revfly',('A(m*.55,.6,-.7)','A(m*.95,.6,-.7)'),('A(m*.30,-.62,.131)','A(m*.325,-.62,.131)'),('zc,.15,.70','zc,.12,.70'))
    patch('closepulldown',('A(0,.166,.415)','A(0,'+W('.184','.174')+',.415)'),('.665),A(.24,y,.665)','.685),A(.24,y,.685)'))
    patch('adductor',('45,12,-1','45,7,-1'))
    patch('mlegext',('s.head(.10)','s.head(-.10)')); patch('standcalf',('zt+.118','zt+'+W('.111','.106')))
    # the side towards the floor holds the body up
    VW['sideplank']=({**{k:v for k,v in VW['sideplank'][0].items() if k!='obliques'},'obliques:R':1,'obliques:L':.5},)+VW['sideplank'][1:]
    # both legs brake the step, as in the other lunges
    VW['fwdlunge']=({**VW['fwdlunge'][0],**{k+':L':.5 for k in('vastus-lateralis','vastus-medialis','rectus-femoris') if VW['fwdlunge'][0].get(k+':L',0)==0}},)+VW['fwdlunge'][1:]
