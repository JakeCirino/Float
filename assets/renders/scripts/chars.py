import bpy,bmesh,math
from mathutils import Vector as V, Matrix as M
from PIL import Image,ImageDraw
def hexc(h):
    s=[int(h[k:k+2],16)/255 for k in(1,3,5)]
    return tuple(c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4 for c in s)+(1,)
_m={}
def mat(name,hexa,rough=.45,metal=0,bump=0,emit=0,coat=0):
    if name in _m: return _m[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=hexc(hexa); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.15
    if emit: b.inputs['Emission Color'].default_value=hexc(hexa); b.inputs['Emission Strength'].default_value=emit
    if bump:
        t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=bump; t.inputs['Detail'].default_value=4
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.03
        c=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(c.outputs['Object'],t.inputs['Vector'])
        nt.links.new(t.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    _m[name]=m; return m
def obj(name,bm,material,mw=None,smooth=True):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(name,me); me.materials.append(material)
    bpy.context.scene.collection.objects.link(o)
    if mw: o.matrix_world=mw
    return o
def rbox(name,size,material,mw,bevel=.08,seg=4):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=size,verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bevel,segments=seg,profile=.5,affect='EDGES',clamp_overlap=True)
    o=obj(name,bm,material,mw)
    w=o.modifiers.new('wn','WEIGHTED_NORMAL'); w.keep_sharp=True
    return o
def cyl(name,r,l,material,mw,seg=40,bevel=.05,r2=None):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=l)
    if bevel:
        e=[e for e in bm.edges if len(e.link_faces)==2 and any(len(f.verts)>4 for f in e.link_faces)]
        bmesh.ops.bevel(bm,geom=e,offset=bevel,segments=3,profile=.5,affect='EDGES')
    o=obj(name,bm,material,mw); o.modifiers.new('wn','WEIGHTED_NORMAL'); return o
def frame(x,y,z,o): return M(((x.x,y.x,z.x,o.x),(x.y,y.y,z.y,o.y),(x.z,y.z,z.z,o.z),(0,0,0,1)))
def along(p,q,xh):  # frame at midpoint, z along p->q, x near xh
    z=(q-p).normalized(); y=z.cross(xh).normalized(); x=y.cross(z); return frame(x,y,z,(p+q)/2)
def ik(a,t,l1,l2,hint):
    d=t-a; L=min(d.length,l1+l2-.01); n=d.normalized()
    c=(l1*l1+L*L-l2*l2)/(2*l1*L); c=max(-1,min(1,c))
    h=(hint-n*hint.dot(n)).normalized()
    j=a+n*l1*c+h*l1*math.sqrt(1-c*c); return j,a+n*L
def limb(nm,a,t,l1,l2,hint,mu,ml,mend,endlen,top,foot=None,w=.98):
    j,e=ik(a,t,l1,l2,hint)
    ax=(j-a).cross(e-j)
    if ax.length<1e-3: ax=hint.cross(e-a)
    ax.normalize()
    d1=(j-a).normalized(); d2=(e-j).normalized()
    rbox(nm+'U',(w,w,l1+top),mu,along(a-d1*top,j,ax),.09)
    cyl(nm+'J',w/2-.022,w-.05,mu,along(j-ax*.5,j+ax*.5,d1),48,.06)
    k=e-d2*endlen
    rbox(nm+'L',(w-.015,w-.015,(k-j).length),ml,along(j,k,ax),.07)
    f=along(k-d2*.05,e,ax)
    if foot is not None:
        ff=(foot-d2*foot.dot(d2)).normalized(); x=ff.cross(d2).normalized()
        rbox(nm+'E',(w+.06,w+.30,endlen+.05),mend,frame(x,ff,x.cross(ff),(k+e)/2+ff*.14),.13)
        rbox(nm+'S',(w+.12,w+.38,.14),mat('sole','#E9E6DC',.6),frame(x,ff,x.cross(ff),e+ff*.14),.06)
    else: rbox(nm+'E',(w-.03,w-.03,endlen+.05),mend,f,.12)
    return j,e,d2
def face_img(path,kind):
    S=2048; im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); K=(18,16,20,255); Wh=(250,250,248,255)
    def eye(cx,cy,w,h,look):
        d.ellipse((cx-w,cy-h,cx+w,cy+h),fill=K); 
        d.ellipse((cx-w*.35+look,cy-h*.72,cx+w*.35+look,cy-h*.12),fill=Wh)
    def brow(x1,y1,x2,y2,t=62):
        d.line((x1,y1,x2,y2),fill=K,width=t); 
        for x,y in((x1,y1),(x2,y2)): d.ellipse((x-t/2,y-t/2,x+t/2,y+t/2),fill=K)
    eye(690,860,105,175,20); eye(1358,860,105,175,20)
    if kind=='shout':
        brow(500,560,850,690); brow(1548,560,1198,690)
        d.chord((640,900,1408,1700),8,172,fill=K)
        d.chord((800,1380,1248,1760),200,340,fill=(214,60,64,255))
        d.polygon([(735,1362),(1313,1362),(1270,1450),(778,1450)],fill=Wh)
    else:
        brow(500,640,850,600); brow(1548,640,1198,600)
        d.rounded_rectangle((690,1260,1358,1540),radius=120,fill=K)
        d.rounded_rectangle((730,1300,1318,1500),radius=85,fill=Wh)
        for x in(877,1024,1171): d.line((x,1300,x,1500),fill=K,width=20)
        d.line((730,1400,1318,1400),fill=K,width=20)
    im.resize((1024,1024),Image.LANCZOS).save(path)
def head(nm,c,R,F,U,hexa,kind,tmp):
    r,h,b=.62,1.22,.27; prof=[(0,-h/2)]+[(r-b+b*math.sin(t),-h/2+b-b*math.cos(t)) for t in[math.pi/2*i/8 for i in range(9)]]
    prof+= [(a,-z) for a,z in prof[::-1]]
    bm=bmesh.new(); n=64; rings=[]
    for a,z in prof: rings.append([bm.verts.new((a*math.cos(2*math.pi*i/n),a*math.sin(2*math.pi*i/n),z)) for i in range(n)] if a>0 else [bm.verts.new((0,0,z))])
    for A,B in zip(rings,rings[1:]):
        for i in range(n):
            k=(i+1)%n; q=[A[i%len(A)],A[k%len(A)],B[k%len(B)],B[i%len(B)]]; q=list(dict.fromkeys(q)); bm.faces.new(q)
    p=f'{tmp}/face_{kind}.png'; face_img(p,kind)
    m=bpy.data.materials.new(nm+'skin'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; Lk=nt.links.new
    bs=next(x for x in N if x.type=='BSDF_PRINCIPLED'); bs.inputs['Roughness'].default_value=.38
    bs.inputs['Subsurface Weight'].default_value=.08
    tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); Lk(tc.outputs['Object'],sp.inputs[0])
    cb=N.new('ShaderNodeCombineXYZ')
    def mth(op,a,b=None,c=None):
        x=N.new('ShaderNodeMath'); x.operation=op
        for i,q in enumerate((a,b,c)):
            if q is None: continue
            if isinstance(q,(int,float)): x.inputs[i].default_value=q
            else: Lk(q,x.inputs[i])
        return x.outputs[0]
    # viewer looks at the face: viewer-left is char right (+x) -> u = .5 - x
    Lk(mth('MULTIPLY_ADD',sp.outputs[0],-.88,.5),cb.inputs[0]); Lk(mth('MULTIPLY_ADD',sp.outputs[2],.88,.5),cb.inputs[1])
    ti=N.new('ShaderNodeTexImage'); ti.image=bpy.data.images.load(p); ti.extension='CLIP'; Lk(cb.outputs[0],ti.inputs[0])
    front=mth('GREATER_THAN',sp.outputs[1],0)
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; Lk(mth('MULTIPLY',ti.outputs['Alpha'],front),mx.inputs[0]); mx.inputs[6].default_value=hexc(hexa); Lk(ti.outputs['Color'],mx.inputs[7])
    Lk(mx.outputs[2],bs.inputs['Base Color'])
    return obj(nm+'Head',bm,m,frame(R,F,U,c))
