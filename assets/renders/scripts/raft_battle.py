# Renders ../raft-battle.png from the raft props. Bake the fire once, then render:
#   blender -b --factory-startup --python smoke.py
#   blender -b --factory-startup --python raft_battle.py -- x=3840 spp=128 noise=.025 out=raft-battle.png
# Quick preview: -- fast=1 x=1200 spp=20 noise=.1   Editable scene: add save=/path/scene.blend
# The sky and fire are cached in $RAFT_CACHE (default: <temp dir>/raft-battle).
import bpy,bmesh,math,os,sys,numpy as np
from mathutils import Vector as V, Matrix as M, Euler, noise
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import tempfile
CACHE=os.environ.get('RAFT_CACHE',tempfile.gettempdir()+'/raft-battle'); os.makedirs(CACHE,exist_ok=True)
import chars as C, sky as SKY
from chars import mat,rbox,cyl,frame,limb,hexc
P='/home/jakec/roblox/float/assets/props/'
A=dict(a.split('=') for a in sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else {}
RX=int(A.get('x',1280)); SPP=int(A.get('spp',64)); OUT=os.path.abspath(A.get('out','prev.png')); FAST=int(A.get('fast',0))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
rng=np.random.default_rng(5)
SUN_AZ=math.radians(5); SUN_EL=math.radians(9)
sund=V((math.sin(SUN_AZ)*math.cos(SUN_EL),math.cos(SUN_AZ)*math.cos(SUN_EL),math.sin(SUN_EL)))
# ---------------------------------------------------------------- camera
CAM=V((-1.5,-39,3.4)); TGT=V((.2,0,5.6))
cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam')); col.objects.link(cam); sc.camera=cam
cam.location=CAM; cam.data.lens=34.5; cam.data.clip_end=9000; cam.data.clip_start=.1
q=(TGT-CAM).to_track_quat('-Z','Y'); cam.rotation_euler=(q.to_matrix()@M.Rotation(math.radians(-2.2),3,'Z')).to_euler()
cam.data.dof.use_dof=True; cam.data.dof.focus_distance=(TGT-CAM).length-.5; cam.data.dof.aperture_fstop=.9
# ---------------------------------------------------------------- palette material
def palmat(name,color=None,rough=.42):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links.new
    b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    tc=N.new('ShaderNodeTexCoord'); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.3; no.inputs['Detail'].default_value=8; no.inputs['Roughness'].default_value=.65
    L(tc.outputs['Object'],no.inputs['Vector'])
    r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=.35; r.inputs[2].default_value=.65; r.inputs[3].default_value=.74; r.inputs[4].default_value=1.08; L(no.outputs[0],r.inputs[0])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
    if color: mx.inputs[6].default_value=hexc(color)
    else:
        t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(P+'palette.png',check_existing=True); t.interpolation='Closest'; L(t.outputs[0],mx.inputs[6])
    L(r.outputs[0],mx.inputs[7]); L(mx.outputs[2],b.inputs['Base Color'])
    r2=N.new('ShaderNodeMapRange'); r2.inputs[1].default_value=.35; r2.inputs[2].default_value=.65; r2.inputs[3].default_value=rough-.17; r2.inputs[4].default_value=rough+.13; L(no.outputs[0],r2.inputs[0]); L(r2.outputs[0],b.inputs['Roughness'])
    be=N.new('ShaderNodeBevel'); be.samples=4; be.inputs[0].default_value=.045; L(be.outputs[0],b.inputs['Normal'])
    return m
PAL=palmat('PropPalette'); DR={k:palmat('Drum'+k,h,.33) for k,h in dict(blue='#2F6FB5',sky='#8CCBE8',red='#D13B34').items()}
_mesh={}
def prop(name,parent=None,mw=M(),drum=None,scale=1):
    k=(name,drum)
    if k not in _mesh:
        with bpy.data.libraries.load(P+name+'.blend') as (s,d): d.meshes=[n for n in s.objects if False] or s.meshes
        me=d.meshes[0]; me.materials.clear(); me.materials.append(DR[drum] if drum else PAL); _mesh[k]=me
    o=bpy.data.objects.new(name,_mesh[k]); col.objects.link(o); o.matrix_world=(parent or M())@mw@M.Scale(scale,4); return o
class Raft:
    def __init__(s,name): s.items=[]; s.n=name
    def at(s,name,x,y,z,rz=0,rx=0,ry=0,drum=None,scale=1):
        s.items.append((name,M.Translation((x,y,z))@Euler([math.radians(a) for a in(rx,ry,rz)],'XYZ').to_matrix().to_4x4(),drum,scale))
    def on(s,name,x,y,rz=0,z=0,rx=0,ry=0,drum=None,scale=1): # bottom rests on z
        o=prop(name,None,M(),drum); R=(M.Rotation(math.radians(rz),4,'Z')@Euler([math.radians(a) for a in(rx,ry,0)],'XYZ').to_matrix().to_4x4())
        lo=min((R@v.co).z for v in o.data.vertices)*scale; bpy.data.objects.remove(o)
        s.items.append((name,M.Translation((x,y,z-lo))@R,drum,scale))
    def build(s,mw):
        s.mw=mw
        for n,m,d,k in s.items: prop(n,mw,m,d,k)
# ---------------------------------------------------------------- raft A: household junk (deck top z=0)
a=Raft('A')
for y in(-3,3): a.at('DockSection',0,y,-.5,rz=90)
for i,(y,cs) in enumerate(((-4.6,('blue','red','blue')),(-1.4,('sky',)*3),(1.4,('sky',)*3),(4.6,('red','blue','red')))):
    for j,c in enumerate(cs): a.at('Drum',-4.05+4.05*j,y,-2.45,drum=c,rx=17*i+31*j)
a.on('Couch',-3.0,2.2,rz=168); a.on('ArcadeCabinet',1.6,4.0,rz=196); a.on('VendingMachine',-1.9,4.6,rz=176)
a.on('Fridge',-5.0,4.6,rz=160); a.on('OldTV',-5.0,4.5,rz=165,z=7,scale=.8)
a.on('Cooler',-4.6,-2.6,rz=150); a.on('GardenGnome',4.9,-4.9,rz=130,scale=1.25)
a.on('Crate',-4.7,-.2,rz=14,scale=.8); a.on('Watermelon',-4.6,-.2,rz=40,z=2.4,scale=.75)
a.on('Ladder',4.2,4.6,rz=8); a.on('BeachBall',-1.6,-1.3,rz=30,rx=30,scale=.55)
a.on('WoodenChair',1.5,-.2,rz=230,rx=0)
for x in(-3.6,.6): a.at('Tire',x,-6.45,-1.0,rz=90,rx=0,scale=.72)
a.at('PoolFloat',4.0,-6.35,-.9,rx=82,scale=.8)
a.at('SwimRing',6.45,1.0,-.9,scale=.7)
# ---------------------------------------------------------------- raft B: industrial fortress
b=Raft('B')
for x in(-3,3):
    for y in(-1.5,4.5): b.at('DockFloat',x,y,-1)
b.at('Pontoon',0,-6.3,-1.35); b.at('Pontoon',0,9.2,-1.35)
b.at('SteelIBeam',-4.6,1.4,.5,rz=90); 
b.on('Pallet',-3.3,-2.0,rz=6); b.on('Pallet',-3.2,-2.1,rz=-9,z=1); b.on('Sandbags',-4.7,4.6,rz=95)
b.on('Sandbags',-4.75,4.6,rz=88,z=1.75,scale=.85)
b.on('BlastDoor',1.6,6.3,rz=180); b.on('ConcreteBarrier',3.6,-3.2,rz=176,scale=.8)
b.on('Drum',4.6,1.6,ry=90,drum='red'); b.on('Drum',4.2,4.7,ry=90,rz=40,drum='red'); b.on('Drum',1.0,4.2,ry=90,rz=80,drum='red')
b.on('PropaneTank',1.2,.4,ry=-90,rz=20); b.on('PropaneTank',2.9,-.6,ry=-90,rz=70)
b.at('Truss',5.2,6.6,4,ry=90); b.on('MooringBuoy',5.2,6.6,z=8,scale=.62)
b.on('ChainLinkFence',6.1,-.2,rz=92); b.on('TrafficCone',.2,-3.6,rz=20,scale=.8); b.on('Toilet',1.5,-1.0,rz=-165,z=0)
for x in(-3.9,0,3.9): b.at('Tire',x,-8.55,-.9,rz=90,rx=20*x,scale=.7)
b.on('Crate',4.9,-1.2,rz=12,scale=.9)
# ---------------------------------------------------------------- ocean: sum of Gerstner waves on a camera-polar grid
NA,NR=(900,900) if FAST else (1600,1700)
az=np.linspace(math.radians(-48),math.radians(48),NA); r=np.exp(np.linspace(math.log(3.0),math.log(6000),NR))
AZ,RR=np.meshgrid(az,r); X=(CAM.x+RR*np.sin(AZ)); Y=(CAM.y+RR*np.cos(AZ))
gap=RR*max(math.log(2000)/NR,math.radians(96)/NA)
NW=110; lam=np.exp(np.linspace(math.log(46),math.log(.55),NW)); wd=math.radians(205)
hx=np.zeros_like(X);hy=hx.copy();hz=hx.copy();jx=hx.copy()
wr=np.random.default_rng(23)
for i,l in enumerate(lam):
    k=2*math.pi/l; spread=.35+.9*(i/NW); th=wd+wr.normal()*spread; ph=wr.uniform(0,6.283)
    amp=.0155*l**1.0*(1.0 if l<22 else .62)*wr.uniform(.6,1.4); amp*= .62
    f=np.clip((l/gap-3)/4,0,1); 
    if f.max()==0: continue
    dx,dy=math.cos(th),math.sin(th); q=k*(X*dx+Y*dy)+ph; c=np.cos(q);s_=np.sin(q); ch=1.15
    hx-=ch*amp*f*dx*s_; hy-=ch*amp*f*dy*s_; hz+=amp*f*c; jx+=ch*amp*k*f*c
WX,WY,WZ=X+hx,Y+hy,hz
print('wave std',WZ[RR<80].std(),'max',WZ[RR<80].max())
def plane(cx,cy,yaw,hx_,hy_,damp=.55):
    c,s=math.cos(yaw),math.sin(yaw); lx=(WX-cx)*c+(WY-cy)*s; ly=-(WX-cx)*s+(WY-cy)*c
    k=(abs(lx)<hx_)&(abs(ly)<hy_)&(RR<90); B=np.c_[lx[k],ly[k],np.ones(k.sum())]
    p=np.linalg.lstsq(B,WZ[k],rcond=None)[0]; return p[0]*damp,p[1]*damp,p[2]
RAFTS=[]
def seat(raft,cx,cy,yaw,wl,ex,ey,oy=0,extra=(0,0)):
    yaw=math.radians(yaw); sx,sy,z=plane(cx,cy,yaw,ex,ey); sx+=extra[0]; sy+=extra[1]
    n=V((-sx,-sy,1)).normalized(); xa=V((1,0,sx)).normalized(); ya=n.cross(xa)
    mw=M.Translation((cx,cy,z-wl))@M.Rotation(yaw,4,'Z')@frame(xa,ya,n,V((0,0,0)))
    raft.build(mw); RAFTS.append((mw,wl,ex,ey,oy)); print(raft.n,'z',z,'slopes',sx,sy); return mw
MA=seat(a,-11.5,1.5,-9,-2.15,6.0,6.1,0,(.05,.02)); MB=seat(b,11.7,1.0,11,-1.25,6.0,9.0,.8,(-.05,.03))
contact=np.zeros_like(X)
for mw,wl,ex,ey,oy in RAFTS:
    I=np.array(mw.inverted()); w=np.stack([WX,WY,WZ,np.ones_like(WX)]); L=np.tensordot(I,w,1)
    ddx=abs(L[0])-ex; ddy=abs(L[1]-oy)-ey
    d=np.hypot(np.maximum(ddx,0),np.maximum(ddy,0))+np.minimum(np.maximum(ddx,ddy),0)
    under=np.clip(.5-d/1.6,0,1); under=under*under*(3-2*under)
    # keep water off the deck: pull towards the raft's waterline
    WZ+=(np.where(True,wl-L[2],0))*under*.9
    contact=np.maximum(contact,np.exp(-np.maximum(d,0)/1.15))
crest=np.clip((jx-.42)/.55,0,1)
verts=np.stack([WX,WY,WZ],-1).reshape(-1,3).astype(np.float32)
idx=np.arange(NA*NR).reshape(NR,NA); F=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4)
me=bpy.data.meshes.new('Ocean'); me.vertices.add(len(verts)); me.vertices.foreach_set('co',verts.ravel())
me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32))
me.update(calc_edges=True); me.shade_smooth()
for nm,arr in(('crest',crest),('contact',contact),('height',WZ)):
    at=me.attributes.new(nm,'FLOAT','POINT'); at.data.foreach_set('value',arr.ravel().astype(np.float32))
del verts,idx,F,AZ,RR,X,Y,hx,hy,hz,jx,gap,WX,WY,WZ,contact,crest,L,I,w,d,ddx,ddy,under # free ~2 GB before rendering
oc=bpy.data.objects.new('Ocean',me); col.objects.link(oc)
m=bpy.data.materials.new('Water'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; Lk=nt.links.new
bs=next(n for n in N if n.type=='BSDF_PRINCIPLED'); out=next(n for n in N if n.type=='OUTPUT_MATERIAL')
def nd(t,**k):
    n=N.new(t)
    for a_,v in k.items():
        if a_[0]=='_': n.inputs[a_[1:].replace('_',' ')].default_value=v
        else: setattr(n,a_,v)
    return n
def mt(op,*a_):
    n=nd('ShaderNodeMath',operation=op)
    for i,v in enumerate(a_):
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: Lk(v,n.inputs[i])
    return n.outputs[0]
def ss(x,lo,hi):
    n=nd('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); Lk(x,n.inputs[0])
    for i,v in((1,lo),(2,hi)):
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: Lk(v,n.inputs[i])
    return n.outputs[0]
geo=nd('ShaderNodeNewGeometry'); pos=geo.outputs['Position']
at=lambda s:(lambda n:n.outputs['Fac'])(nd('ShaderNodeAttribute',attribute_name=s))
hgt=ss(at('height'),-1.4,2.2)
cr=nd('ShaderNodeValToRGB'); Lk(hgt,cr.inputs[0]); e=cr.color_ramp.elements
e[0].color=(.002,.018,.030,1); e[1].color=(.03,.30,.28,1); x=e.new(.55); x.color=(.006,.075,.09,1)
# foam lace: warped voronoi edges
wn=nd('ShaderNodeTexNoise',_Scale=.9,_Detail=5); Lk(pos,wn.inputs['Vector'])
va=nd('ShaderNodeVectorMath',operation='MULTIPLY_ADD'); Lk(wn.outputs['Color'],va.inputs[0]); va.inputs[1].default_value=(1.1,1.1,0); Lk(pos,va.inputs[2])
def lace(s):
    v=nd('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE',_Scale=s); Lk(va.outputs[0],v.inputs['Vector']); return v.outputs[0]
fn=nd('ShaderNodeTexNoise',_Scale=.55,_Detail=9,_Roughness=.68); Lk(pos,fn.inputs['Vector'])
ln=mt('ADD',mt('MULTIPLY',lace(1.1),.75),mt('MULTIPLY',lace(3.2),1.1))
fo=mt('MAXIMUM',mt('MULTIPLY',at('contact'),.92),mt('MULTIPLY',at('crest'),.8))
fo=mt('MULTIPLY',fo,ss(fn.outputs[0],.30,.62))
foam=mt('MULTIPLY',ss(mt('SUBTRACT',fo,ln),-.05,.28),.93)
mx=nd('ShaderNodeMix',data_type='RGBA'); Lk(foam,mx.inputs[0]); Lk(cr.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.80,.86,.88,1)
Lk(mx.outputs[2],bs.inputs['Base Color']); Lk(mt('MULTIPLY_ADD',foam,.55,.055),bs.inputs['Roughness']); bs.inputs['IOR'].default_value=1.33
# fake crest translucency
Lk(cr.outputs[0],bs.inputs['Emission Color']); Lk(mt('MULTIPLY',ss(at('height'),.3,2.4),.55),bs.inputs['Emission Strength'])
r1=nd('ShaderNodeTexNoise',_Scale=2.6,_Detail=7,_Roughness=.6); mp=nd('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1.7,1); mp.inputs['Rotation'].default_value=(0,0,.4); Lk(pos,mp.inputs[0]); Lk(mp.outputs[0],r1.inputs['Vector'])
bp=nd('ShaderNodeBump',_Strength=.5,_Distance=.10); Lk(mt('ADD',r1.outputs[0],mt('MULTIPLY',foam,.5)),bp.inputs['Height']); Lk(bp.outputs[0],bs.inputs['Normal'])
me.materials.append(m)
# ---------------------------------------------------------------- characters
YEL='#F5CD30'
def torso(nm,cen,R,F,U,m):
    rbox(nm+'Torso',(2,1,1.5),m,frame(R,F,U,cen+U*.27),.10); rbox(nm+'Hip',(1.97,.97,.62),m,frame(R,F,U,cen-U*.72),.10)
def basis(F,U):
    U=U.normalized(); F=(F-U*F.dot(U)).normalized(); return F.cross(U),F,U
# --- A: leaping attacker
cA=V((-1.0,-2.6,6.9)); R,F_,U=basis(V((.72,-.69,-.05)),V((.34,-.12,.93)))
blue=mat('noobblue','#0D69AC',.6,bump=26); grn=mat('noobgreen','#4B974B',.65,bump=26); yel=mat('noobyel',YEL,.38); org=mat('vest','#F26A1B',.55,bump=30); blk=mat('black','#17181B',.4); sho=mat('shoeA','#2A2D34',.45)
torso('A',cA,R,F_,U,blue)
rbox('Avest',(2.16,1.17,1.28),org,frame(R,F_,U,cA+U*.30),.13)
for z in(.62,.08): rbox('Astrap',(2.20,1.21,.15),blk,frame(R,F_,U,cA+U*z),.03); 
for z in(.62,.08): rbox('Abuckle',(.34,.10,.24),mat('buckle','#D9DDE2',.25,1),frame(R,F_,U,cA+U*z+F_*.62),.03)
rbox('Azip',(.07,1.19,1.2),blk,frame(R,F_,U,cA+U*.30),.01)
for x_ in(-.62,.62): rbox('Arefl',(.26,1.195,.34),mat('refl','#E8EEF0',.25),frame(R,F_,U,cA+U*.35+R*x_),.02)
hU=(U*.9+V((-.10,0,.35))).normalized(); hR,hF,hU=basis(V((.42,-.90,-.16)),hU)
C.head('A',cA+U*1.0+hU*.64,hR,hF,hU,YEL,'shout',CACHE)
# polearm held overhead, sign end cocked up-left, about to come down on B
sA=[cA+U*.62+R*1.47,cA+U*.62-R*1.47]
hR0,g1,_=limb('AarmR',sA[0],sA[0]+V((-.75,-.45,1.55)),.8,.95,V((-1,-.3,-.2)),blue,yel,yel,.5,.5)
limb('AarmL',sA[1],sA[1]+V((1.62,-.10,.32)),.8,.95,V((.1,.3,-1)),blue,yel,yel,.5,.5)
g1=g1+V((.05,0,-.28)); pdir=V((-.60,-.05,.80)).normalized(); g2=g1-pdir*.9; top=g1+pdir*3.1
steel=mat('steel','#B9C0C8',.28,1); 
cyl('Pole',.13,(top-g1).length+.75,steel,C.along(g1-pdir*.75,top,V((0,1,0))),24,.03)
for g in(g1,): cyl('grip',.17,.9,blk,C.along(g-pdir*.45,g+pdir*.45,V((0,1,0))),24,.03)
sf=V((.45,-.89,.1)); sx=pdir; sR,sF,sU=basis(sf,pdir)
prop('RoadSign',None,frame(sR,sF,sU,top-pdir*.2+sF*.22),scale=.72)
hip=[cA-U*.98+R*.5,cA-U*.98-R*.5]
limb('AlegR',hip[0],hip[0]+V((-1.75,-.35,-1.05)),1.0,1.05,V((.4,-.3,-1)),grn,grn,sho,.42,.12,foot=V((-.3,-.2,-1)))
limb('AlegL',hip[1],hip[1]+V((1.25,-.1,-1.15)),1.0,1.05,V((1,-.4,.8)),grn,grn,sho,.42,.12,foot=V((1,-.4,.25)))
# --- B: braced defender on raft B's left edge
bl=V((-3.2,-2.05,2.0)); foot0=MB@bl; upB=(MB.to_3x3()@V((0,0,1))).normalized()
hood=mat('hood','#2B2440',.75,bump=30); pants=mat('pants','#23262D',.75,bump=30); skin=mat('skinB','#E8B48A',.4); shoB=mat('shoeB','#B3202A',.4)
cB=foot0+upB*2.72+V((.25,0,0)); R,F_,U=basis(V((-.78,-.62,.12)),V((.24,.05,.97)))
torso('B',cB,R,F_,U,hood); rbox('Bpocket',(1.25,.22,.55),hood,frame(R,F_,U,cB+F_*.47-U*.02),.09)
rbox('Bhood',(1.45,.62,.55),hood,frame(R,F_,U,cB-F_*.42+U*1.02),.24,6)
for x_ in(-.18,.18): cyl('string',.035,.5,mat('string','#E9E6DC',.7),C.along(cB+F_*.52+U*.92+R*x_,cB+F_*.54+U*.42+R*x_*1.1,V((0,1,0))),10,.01)
hR,hF,hU=basis(V((-.74,-.66,.22)),U)
hc=cB+U*1.0+hU*.62; C.head('B',hc,hR,hF,hU,'#E8B48A','grit',CACHE)
prop('TrafficCone',None,frame(hR,hF,(hU+hR*.10).normalized(),hc+hU*(.50+.78))@M.Rotation(.5,4,'Z'),scale=.62)
prop('SwimRing',None,frame(U,F_,R*-1,cB-U*.62)@M.Rotation(.3,4,'X'),scale=.80)
# shield on the right (far) arm, sword cocked back in the left (near) arm
shR=cB+U*.62+R*1.47; shL=cB+U*.62-R*1.47
gs=shR+V((-1.45,-.35,.62)); j,e_,d2=limb('BarmR',shR,gs,.8,.95,V((.2,.2,-1)),hood,skin,skin,.42,.5)
dR,dF,dU=basis(V((-.72,-.58,.42)),V((.25,.05,1))); prop('CarDoor',None,frame(dR,dF,dU,e_+dF*.32+dU*.15),scale=.80)
gw=shL+V((1.25,-.75,.75)); j,e_,d2=limb('BarmL',shL,gw,.8,.95,V((.5,-.2,-1)),hood,skin,skin,.42,.5)
h=e_-d2*.25; sd=V((.30,-.10,.95)).normalized(); sR,sF,sU=basis(V((-.3,-1,0)),sd)
def sword(o):
    fr=lambda z:frame(sR,sF,sU,o+sU*z)
    cyl('hilt',.12,.9,blk,fr(0),20,.03); rbox('guard',(1.15,.34,.22),mat('gold','#D9A426',.25,1),fr(.52),.06); cyl('pommel',.19,.22,mat('gold','#D9A426'),fr(-.5),20,.06)
    bm=bmesh.new(); w,t,l=.27,.085,3.3; rg=[]
    for z,k in((.6,1),(.6+l,.92)): rg.append([bm.verts.new((x*w*k,y*t*k,z)) for x,y in((-1,0),(-.45,-1),(.45,-1),(1,0),(.45,1),(-.45,1))])
    tip=bm.verts.new((0,0,.6+l+.5))
    for i in range(6):
        k=(i+1)%6; bm.faces.new((rg[0][i],rg[0][k],rg[1][k],rg[1][i])); bm.faces.new((rg[1][i],rg[1][k],tip))
    bm.faces.new(rg[0][::-1]); C.obj('blade',bm,mat('blade','#E4ECF2',.32,.55),frame(sR,sF,sU,o),False)
sword(h)
hip=[cB-U*.98+R*.5,cB-U*.98-R*.5]
f1=MB@(bl+V((-1.15,.75,0))); f2=MB@(bl+V((1.25,-.85,0)))
limb('BlegR',hip[0],f1+upB*.07,1.0,1.05,V((-1,-.4,.3)),pants,pants,shoB,.42,.12,foot=V((-1,-.35,0)))
limb('BlegL',hip[1],f2+upB*.07,1.0,1.05,V((-.3,-1,.3)),pants,pants,shoB,.42,.12,foot=V((-.45,-1,0)))
# ---------------------------------------------------------------- dressing: string lights, flags, glows
def light(kind,loc,power,color,size=.3,tgt=None,**k):
    l=bpy.data.lights.new(kind,kind); l.energy=power; l.color=color
    if kind=='AREA': l.shape='RECTANGLE'; l.size,l.size_y=size
    elif kind!='SUN': l.shadow_soft_size=size
    o=bpy.data.objects.new(kind,l); col.objects.link(o); o.location=loc
    if tgt is not None: o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler()
    o.visible_camera=False; return o
bulb=mat('bulb','#FFB45A',.4,emit=28); wire=mat('wire','#0E0E10',.6)
def strand(p,q,sag,n):
    pts=[p.lerp(q,t)-V((0,0,sag*4*t*(1-t))) for t in np.linspace(0,1,25)]
    cu=bpy.data.curves.new('wire','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.028; s=cu.splines.new('POLY'); s.points.add(24)
    for a_,b_ in zip(s.points,pts): a_.co=(*b_,1)
    cu.materials.append(wire); col.objects.link(bpy.data.objects.new('wire',cu))
    for i in range(n):
        t=(i+.5)/n; c=p.lerp(q,t)-V((0,0,sag*4*t*(1-t)+.16)); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=.13); C.obj('bulb',bm,bulb,M.Translation(c))
strand(MA@V((4.2,4.5,9.9)),MA@V((-1.9,4.0,7.1)),.8,8); strand(MA@V((-1.9,4.0,7.1)),MA@V((-6.0,-5.4,3.2)),1.0,9)
rbox('postA',(.22,.22,3.4),mat('wood','#7A5230',.7),MA@M.Translation((-5.8,-5.6,1.6)),.03)
light('POINT',MA@V((1.3,1.7,4.6)),140,(.55,.3,1),.5); light('POINT',MA@V((-1.9,2.4,4.5)),160,(.45,.8,1),.5); light('POINT',MA@V((-3,0,6)),260,(1,.62,.3),.8)
def flag(mw,w,h,c1,c2,seed):
    bm=bmesh.new(); nx,ny=320,180; g=[[None]*(ny+1) for _ in range(nx+1)]
    for i in range(nx+1):
        for j in range(ny+1):
            u,v=i/nx,j/ny; g[i][j]=bm.verts.new((u*w,math.sin(u*7.5+v*1.3+seed)*.30*u**.7,(v-.5)*h-.25*u*u))
    for i in range(nx):
        for j in range(ny):
            f=bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1])); u,v=(i+.5)/nx-.42,((j+.5)/ny-.5)*h/w; f.material_index=int(min(abs(u-v),abs(u+v))<.075 and abs(u)<.24) if c2=='x' else int(u*u+v*v<.035)
    o=C.obj('flag',bm,c1,mw); o.data.materials.append(mat('flag2'+str(seed),'#F2F2EC',.8)); return o
pA=MA@V((4.2,4.6,9.5)); cyl('fpA',.09,4,steel,M.Translation(pA+V((0,0,1.4))),16,.02); flag(M.Translation(pA+V((0,0,2.5)))@M.Rotation(math.radians(188),4,'Z'),3.2,1.8,mat('flagA','#F07A24',.8),'s',1)
pB=MB@V((5.2,6.6,10)); cyl('fpB',.09,4.4,steel,M.Translation(pB+V((0,0,1.6))),16,.02); flag(M.Translation(pB+V((0,0,2.8)))@M.Rotation(math.radians(184),4,'Z'),3.4,2.0,mat('flagB','#1B1D22',.8),'x',2)
# ---------------------------------------------------------------- spray
def droplets(name,pts,rad,material):
    pc=bpy.data.pointclouds.new(name); pc.resize(len(pts))
    pc.attributes['position'].data.foreach_set('vector',np.asarray(pts,np.float32).ravel())
    ra=pc.attributes.get('radius') or pc.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.asarray(rad,np.float32))
    pc.materials.append(material); o=bpy.data.objects.new(name,pc); col.objects.link(o)
dm=bpy.data.materials.new('Drop'); dm.use_nodes=True; d_=next(n for n in dm.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
d_.inputs['Base Color'].default_value=(.80,.90,.94,1); d_.inputs['Roughness'].default_value=.12; d_.inputs['Transmission Weight'].default_value=.55; d_.inputs['IOR'].default_value=1.33
def splash(cen,n,vmin,vmax,cone,lean,spread,jets,smax=.034,rs=0,g=14):
    q=np.random.default_rng(rs); jz=q.uniform(0,2*math.pi,jets); jv=q.uniform(.35,1,jets)**2.0; jc=q.uniform(.1,1,jets)*(1.25-.75*jv)
    j=q.integers(0,jets,n); wd_=.03+.11*q.random(n)**2; th=jz[j]+q.normal(0,1,n)*wd_*1.6; co=cone*jc[j]+q.normal(0,1,n)*wd_*.7
    sp=(vmin+(vmax-vmin)*jv[j])*q.uniform(.55,1.0,n)**.6; t=q.uniform(.05,.62,n)
    v=np.stack([np.cos(th)*np.sin(co),np.sin(th)*np.sin(co),np.cos(co)],-1)*sp[:,None]+np.array(lean)
    off=(q.normal(0,1,(jets,3))[j]+q.normal(0,.12,(n,3)))*np.array(spread); p=np.array(cen)+off+v*t[:,None]; p[:,2]-=.5*g*t*t
    p+=q.normal(0,.022,(n,3))*(1+4*t[:,None])
    rd=smax*q.power(.38,n)*q.uniform(.3,1,n)*(1.15-t)+.0035; k=p[:,2]>cen[2]-1.2; return p[k],rd[k]
S=[]
nz=.5 if FAST else 1
S.append(splash(MB@V((-6.6,-6.2,-1.6)),int(240000*nz),3,10.5,.75,(-2.8,-.8,.4),(.35,1.3,.1),150,rs=1))
S.append(splash(MA@V((6.3,-3.8,-2.3)),int(230000*nz),3,13,.75,(1.5,-.6,.5),(.3,1.4,.1),120,rs=2))
S.append(splash(MA@V((-2,-6.9,-2.4)),int(80000*nz),2,5.5,.9,(0,-1,0),(3.0,.3,.1),60,.026,rs=3))
S.append(splash(MB@V((2,-8.8,-1.5)),int(80000*nz),2,5.5,.9,(0,-1,0),(3.2,.3,.1),60,.026,rs=4))
droplets('Splash',np.concatenate([s[0] for s in S]),np.concatenate([s[1] for s in S]),dm)
q=np.random.default_rng(9); n=int(1100) # water flung off the leaper and fine airborne spray
t=q.uniform(0,1,n)[:,None]; p=np.array(cA+V((-1.6,0,-2.2)))+t*np.array([-3.6,.5,-3.2])+q.normal(0,.35,(n,3))*(.4+t); 
droplets('Trail',p,.026*q.power(.6,n)+.004,dm)
n=2600; p=np.stack([q.uniform(-20,20,n),q.uniform(-22,14,n),q.uniform(-.5,13,n)*q.uniform(0,1,n)**1.5*.6],-1); droplets('Air',p,.011*q.power(.7,n)+.003,dm)
# ---------------------------------------------------------------- burning fuel drum
FL=CACHE+'/fluid'; fr=int(A.get('ff',80)); vol=bpy.data.volumes.new('Fire'); vol.filepath=FL+'/data/fluid_data_%04d.vdb'%fr
vm=bpy.data.materials.new('FireSmoke'); vm.use_nodes=True; vn=vm.node_tree; vn.nodes.clear()
def vv(t): return vn.nodes.new(t)
pv=vv('ShaderNodeVolumePrincipled'); mo=vv('ShaderNodeOutputMaterial'); vn.links.new(pv.outputs[0],mo.inputs['Volume'])
pv.inputs['Color'].default_value=(.10,.085,.08,1); pv.inputs['Density Attribute'].default_value='density'; pv.inputs['Density'].default_value=4.5; pv.inputs['Anisotropy'].default_value=.35
fa=vv('ShaderNodeAttribute'); fa.attribute_name='flame'; rp=vv('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color=(0,0,0,1); rp.color_ramp.elements[1].color=(1,.62,.20,1); q_=rp.color_ramp.elements.new(.35); q_.color=(1,.16,.015,1)
mm=vv('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=6; vn.links.new(fa.outputs['Fac'],rp.inputs[0]); vn.links.new(fa.outputs['Fac'],mm.inputs[0]); vn.links.new(rp.outputs[0],pv.inputs['Emission Color']); vn.links.new(mm.outputs[0],pv.inputs['Emission Strength'])
vol.materials.append(vm); vo=bpy.data.objects.new('Fire',vol); col.objects.link(vo); fp=MB@V((4.6,1.6,3.7)); vo.matrix_world=M.Translation(fp)@M.Scale(1.5,4)@M.Translation((-3,-3.5,-.3))
light('POINT',fp+V((0,-.9,1.9)),650,(1,.38,.10),.8)
# ---------------------------------------------------------------- sky + lights
import hashlib
_w=3072 if FAST else 6144; _k=CACHE+'/sky_%s.npy'%hashlib.md5((open(HERE+'/sky.py').read()+str((SUN_AZ,SUN_EL,_w))).encode()).hexdigest()[:10]
img=np.load(_k) if os.path.exists(_k) else SKY.make(SUN_AZ,SUN_EL,_w)
if not os.path.exists(_k): np.save(_k,img)
Hh,Ww=img.shape[:2]
im=bpy.data.images.new('sky',Ww,Hh,float_buffer=True); im.pixels.foreach_set(img.ravel()); im.pack(); del img
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; wn_=w.node_tree; bg=next(n for n in wn_.nodes if n.type=='BACKGROUND'); en=wn_.nodes.new('ShaderNodeTexEnvironment'); en.image=im; wn_.links.new(en.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=float(A.get('sky',.35))
sl=light('SUN',(0,0,50),9,(1,.52,.22)); sl.data.angle=math.radians(1.2); sl.rotation_euler=(-sund).to_track_quat('-Z','Y').to_euler()
light('AREA',(-13,-24,17),2500,(1,.80,.62),(12,9),tgt=(0,0,5)); light('AREA',(20,-22,12),1500,(.50,.68,1),(12,9),tgt=(4,0,4))
# ---------------------------------------------------------------- render
sc.render.engine='CYCLES'; cy=sc.cycles
pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices()
for d in pr.devices: d.use=d.type=='OPTIX'
cy.device='GPU'; cy.samples=SPP; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.use_adaptive_sampling=True; cy.adaptive_threshold=float(A.get('noise',.05)); cy.denoising_use_gpu=True; cy.sample_clamp_indirect=6; cy.max_bounces=8; cy.transparent_max_bounces=8
sc.render.resolution_x=RX; sc.render.resolution_y=round(RX/2.39/2)*2
if A.get('crop'):
    c_=[float(v) for v in A['crop'].split(',')]; sc.render.use_border=True; sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=c_
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.38
cy.volume_step_rate=2 if FAST else 1; cy.volume_bounces=0 if FAST else 1
ng=bpy.data.node_groups.new('Post','CompositorNodeTree'); ng.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); sc.compositing_node_group=ng
rl=ng.nodes.new('CompositorNodeRLayers'); gl=ng.nodes.new('CompositorNodeGlare'); go=ng.nodes.new('NodeGroupOutput')
for k_,v_ in(('Type','Bloom'),('Quality','High'),('Threshold',1.6),('Strength',.10),('Size',.6),('Maximum',12.0)): gl.inputs[k_].default_value=v_
ng.links.new(rl.outputs[0],gl.inputs[0]); ng.links.new(gl.outputs[0],go.inputs[0])
if A.get('save'): bpy.ops.wm.save_as_mainfile(filepath=A['save'],compress=True)
sc.render.filepath=OUT; sc.render.image_settings.file_format='PNG'; import time; _t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER %.1fs'%(time.time()-_t))
