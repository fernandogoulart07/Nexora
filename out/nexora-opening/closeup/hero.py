"""Mandy so close that the lens sees her pores: the fine relief (relief.py), real eyeballs behind the lids, lashes, brows and hair one by one. Orthographic: the picture falls on the photograph.
python hero.py OUT.exr CX CY WIDTH ASPECT RESX SPP [groups|all] [shut]      (geo px)"""
import bpy, math, sys, numpy as np, os, cv2
from mathutils import Vector
A=sys.argv; OUT=A[1]; CX,CY,WI,ASP=map(float,A[2:6]); RX,SPP=int(A[6]),int(A[7]); GRP=None if len(A)<9 or A[8]=='all' else A[8].split(','); SHUT=len(A)>9 and A[9]=='shut'
U=.000813; X0,Y0=468.,165.; T=np.load('model_shut.npz' if SHUT else 'model.npz'); Z,tex,mk,Q,RX0,RY0=T['z'],T['tex'],T['mk'],int(T['q']),float(T['x0']),float(T['y0']); Z0=float(T['z0']); w3=lambda x,y,z:np.stack([(x-X0)*U,(z-Z0)*U,-(y-Y0)*U],-1)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; C=sc.collection; H,W=Z.shape; mask=T['m']; rn=np.random.default_rng(3)


def grid():
    idx=np.full((H,W),-1); idx[mask]=np.arange(mask.sum()); yy,xx=np.nonzero(mask); gx,gy=RX0+(xx+.5)/Q-.5,RY0+(yy+.5)/Q-.5; V=w3(gx,gy,Z[mask]); q=mask[:-1,:-1]&mask[1:,:-1]&mask[:-1,1:]&mask[1:,1:]; F=np.stack([idx[:-1,:-1][q],idx[1:,:-1][q],idx[1:,1:][q],idx[:-1,1:][q]],1)
    e=np.concatenate([np.stack([F[:,i],F[:,(i+1)%4]],1) for i in range(4)]); k=np.sort(e,1); _,inv,cnt=np.unique(k[:,0].astype(np.int64)*len(V)+k[:,1],return_inverse=True,return_counts=True); b=e[cnt[inv]==1]; u=np.unique(b); mp=np.full(len(V),-1); mp[u]=np.arange(len(u)); S=[F]; n=len(V); L=[V]; pr=u.copy(); ib=cv2.GaussianBlur(mask.astype(np.float32),(0,0),7*Q); ig=np.stack([np.gradient(ib,axis=1),np.gradient(ib,axis=0)],-1)[yy[u],xx[u]]; ig/=np.linalg.norm(ig,axis=1,keepdims=True)+1e-9; inw=np.stack([ig[:,0],ig[:,0]*0,-ig[:,1]],1)
    for j,(dy,s) in enumerate(((.003,.0002),(.010,.0012),(.03,.005),(.07,.016))): v=V[u].copy(); v[:,1]+=dy; v+=inw*s; L.append(v); now=n+np.arange(len(u)); S.append(np.stack([pr[mp[b[:,1]]],pr[mp[b[:,0]]],now[mp[b[:,0]]],now[mp[b[:,1]]]],1)); pr=now; n+=len(u)
    V=np.concatenate(L); F=np.concatenate(S); me=bpy.data.meshes.new('body'); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
    uv=me.uv_layers.new(name='uv'); vx=np.concatenate([xx]+[xx[u]]*4).astype(np.float32); vy=np.concatenate([yy]+[yy[u]]*4).astype(np.float32); uv.data.foreach_set('uv',np.stack([(vx+.5)/W,1-(vy+.5)/H],1)[F.ravel()].astype(np.float32).ravel()); me.materials.append(m); o=bpy.data.objects.new('body',me); C.objects.link(o)
def image(name,a,cs='sRGB'):
    h,w=a.shape[:2]; p=np.ones((h,w,4),np.float32); p[...,:3]=(a if a.ndim==3 else a[...,None]).astype(np.float32)/(255 if a.dtype==np.uint8 else 1); i=bpy.data.images.new(name,w,h,float_buffer=False); i.colorspace_settings.name=cs; i.pixels.foreach_set(p[::-1].ravel()); i.pack(); return i


# mk: blue (cloth), lips, eye (the wet ball), detail of the skin (what is dark or light in the small)
m=bpy.data.materials.new('skin'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; N=t.nodes.new; Lk=t.links.new; isn=lambda v:hasattr(v,'is_linked')
def tx(i): n=N('ShaderNodeTexImage'); n.image=i; n.interpolation='Cubic'; return n.outputs[0]
def sep(s): n=N('ShaderNodeSeparateColor'); Lk(s,n.inputs[0]); return n.outputs
def mth(op,a,c=0.,d=None):
    q=N('ShaderNodeMath'); q.operation=op
    for i,v in enumerate((a,c) if d is None else (a,c,d)): Lk(v,q.inputs[i]) if isn(v) else setattr(q.inputs[i],'default_value',v)
    return q.outputs[0]
lerp=lambda a,c,k:mth('ADD',mth('MULTIPLY',a,mth('SUBTRACT',1.,k)),mth('MULTIPLY',c,k))
Lk(tx(image('base',tex)),b.inputs['Base Color']); M1=sep(tx(image('m1',mk[...,:3],'Non-Color'))); M2=sep(tx(image('m2',mk[...,3:6],'Non-Color'))); blue,lips,eye=M1[0],M1[1],M1[2]; det,oil,wet=M2[0],M2[1],M2[2]; dull=sep(tx(image('m3',mk[...,6:9],'Non-Color')))[0]; Lk(mth('MULTIPLY',.5,mth('SUBTRACT',1.,dull)),b.inputs['Specular IOR Level'])
no=N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2600; no.inputs['Detail'].default_value=3; tc=N('ShaderNodeTexCoord'); Lk(tc.outputs['Object'],no.inputs['Vector']); vo=N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=1150; Lk(tc.outputs['Object'],vo.inputs['Vector']); n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=260; n2.inputs['Detail'].default_value=2; Lk(tc.outputs['Object'],n2.inputs['Vector'])
ro=lerp(mth('ADD',.50,mth('MULTIPLY',mth('SUBTRACT',n2.outputs[0],.5),.22)),.36,oil); ro=lerp(ro,.30,lips); ro=lerp(ro,.92,blue); ro=lerp(ro,.06,mth('MINIMUM',1.,mth('ADD',eye,wet))); Lk(ro,b.inputs['Roughness'])
sk=mth('MULTIPLY',mth('SUBTRACT',1.,blue),mth('SUBTRACT',1.,mth('MINIMUM',1.,mth('ADD',eye,dull)))); Lk(mth('ADD',mth('MULTIPLY',sk,.22),mth('MULTIPLY',eye,.10)),b.inputs['Subsurface Weight']); b.inputs['Subsurface Radius'].default_value=(1,.32,.16); b.inputs['Subsurface Scale'].default_value=.0042
Lk(mth('MULTIPLY',blue,.45),b.inputs['Sheen Weight']); b.inputs['Sheen Tint'].default_value=(.10,.14,1,1); b.inputs['Sheen Roughness'].default_value=.45; Lk(mth('MINIMUM',1.,mth('ADD',mth('ADD',eye,wet),mth('MULTIPLY',lips,.45))),b.inputs['Coat Weight']); Lk(lerp(.16,.015,mth('MINIMUM',1.,mth('ADD',eye,wet))),b.inputs['Coat Roughness'])
nose=mth('SUBTRACT',1.,mth('MINIMUM',1.,mth('ADD',eye,wet)))
b1=N('ShaderNodeBump'); Lk(mth('MULTIPLY',nose,.20),b1.inputs['Strength']); b1.inputs['Distance'].default_value=.00016; Lk(mth('ADD',no.outputs[0],mth('MULTIPLY',mth('SMOOTH_MIN',vo.outputs[0],.55,.2),.9)),b1.inputs['Height'])
b2=N('ShaderNodeBump'); Lk(mth('MULTIPLY',nose,.55),b2.inputs['Strength']); b2.inputs['Distance'].default_value=.00045; Lk(det,b2.inputs['Height']); Lk(b1.outputs[0],b2.inputs['Normal']); Lk(b2.outputs[0],b.inputs['Normal']); grid()


def curves(name,P,r0,taper,mat):
    n,k=P.shape[:2]; c=bpy.data.hair_curves.new(name); c.add_curves([k]*n); c.points.foreach_set('position',P.astype(np.float32).ravel()); r=(np.asarray(r0,np.float32)[:,None]*taper[None]).ravel(); a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',r.astype(np.float32)); c.materials.append(mat); o=bpy.data.objects.new(name,c); C.objects.link(o); return o
def hairmat(n,**k):
    q=bpy.data.materials.new(n); q.use_nodes=True; t=q.node_tree; t.nodes.clear(); h=t.nodes.new('ShaderNodeBsdfHairPrincipled'); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(h.outputs[0],o.inputs[0]); h.model='CHIANG'; h.parametrization=k.pop('par','MELANIN')
    for a,v in k.items(): h.inputs[a.replace('_',' ')].default_value=v
    return q
S=np.load('strands_hd.npz'); P=S['p']; ex=P[:,:,1].max(1)>-50; P=w3(*[P[ex][...,i].astype(float) for i in range(3)]); v=np.linspace(0,1,P.shape[1])
curves('hair',P,.000037*S['r'][ex]*(.75+.5*rn.random(len(P))),np.where(v>.84,1-(v-.84)/.16*.85,1)*(.8+.2*np.minimum(1,v*4)),hairmat('hair',Melanin=.955,Melanin_Redness=.12,Roughness=.29,Radial_Roughness=.34,Coat=.0,Random_Color=.30,Random_Roughness=.35,IOR=1.55))
K=np.load('lash_shut.npz' if SHUT else 'lash.npz'); hm=hairmat('lash',Melanin=1.,Melanin_Redness=.0,Roughness=.38,Radial_Roughness=.45,IOR=1.28)
for n in ('up','low','brow'): q=K[n]; v=np.linspace(0,1,q.shape[1]); curves(n,w3(*[q[...,i].astype(float) for i in range(3)]),K[n+'_r'],np.maximum(.08,1-v**1.6),hm if n!='brow' else hairmat('brow',Melanin=.90,Melanin_Redness=.25,Roughness=.34,Radial_Roughness=.4,IOR=1.55))
# the nap of the fleece and the down of the cheek
s1=lambda a:a[::Q,::Q]; z=s1(Z); f=s1(mk[...,0]).astype(np.float32)/255*s1(mask); h,w=z.shape; gx,gy=np.gradient(cv2.GaussianBlur(z,(0,0),1.),axis=1),np.gradient(cv2.GaussianBlur(z,(0,0),1.),axis=0); sl=np.sqrt(gx**2+gy**2); t_=np.linspace(0,1,5)[None,:,None]
def tuft(pr,nf): i=rn.choice(h*w,nf,p=(pr/pr.sum()).ravel()); y,x=np.divmod(i,w); n=np.stack([gx[y,x],gy[y,x],-np.ones(nf)],1); n/=np.linalg.norm(n,axis=1,keepdims=True); return np.stack([RX0+x+rn.random(nf)-.5,RY0+y+rn.random(nf)-.5,z[y,x]],1),n
if f.max()>.5:
    nf=110000; p,n=tuft(f*(f>.6)*(.10+np.clip(sl/2.2,0,1.6)),nf); d=n+rn.normal(size=(nf,3))*.55+np.array([0,.25,0]); d/=np.linalg.norm(d,axis=1,keepdims=True); L=(1.0+2.6*rn.random(nf)**2)*1.1; c=rn.normal(size=(nf,1,3))*.5; q=p[:,None]+(d[:,None]*t_+c*t_**2)*L[:,None,None]; curves('nap',w3(q[...,0],q[...,1],q[...,2]),.000024*(.7+.6*rn.random(nf)),np.array([1,.95,.8,.6,.25]),hairmat('nap',par='COLOR',Color=(.05,.065,.80,1),Roughness=.55,Radial_Roughness=.7,IOR=1.45))
sk_=s1(T['skin']).astype(np.float32); nf=9000; p,n=tuft(sk_*(.02+np.clip(sl/1.5-.2,0,1.5)),nf); d=n*.6+np.array([0,.7,0])+rn.normal(size=(nf,3))*.25; q=p[:,None]+d[:,None]*t_*(1.0+rn.random(nf)[:,None,None]*1.1); curves('down',w3(q[...,0],q[...,1],q[...,2]),np.full(nf,.0000060),np.array([1,.9,.7,.5,.2]),hairmat('down',Melanin=.12,Roughness=.4,Radial_Roughness=.4))


def lamp(n,kind,loc,look,energy,color,lg,**k):
    d=bpy.data.lights.new(n,kind); d.energy=energy; d.color=color; o=bpy.data.objects.new(n,d); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.lightgroup=lg
    for a,v in k.items(): setattr(d,a,v)
    if lg in ('hair','top'): o.light_linking.receiver_collection=ONLY                                 # these two are for the hair alone
ONLY=bpy.data.collections.new('hair only'); ONLY.objects.link(bpy.data.objects['hair'])
O=(0,0,-.02); W_,B_=(1,.93,.84),(.36,.52,1.); po=lambda az,el,r:(r*math.sin(math.radians(az))*math.cos(math.radians(el)),-r*math.cos(math.radians(az))*math.cos(math.radians(el)),r*math.sin(math.radians(el)))
LAMPS=dict(back=[('AREA',(0,.60,.05),(0,0,.02),45,W_,dict(size=.8,shape='DISK'))], hair=[('AREA',(-.75,-1.5,.42),(0,0,.0),60,(.86,.92,1),dict(shape='RECTANGLE',size=.6,size_y=.62)),('AREA',(.95,-1.3,.36),(0,0,.0),34,(.80,.88,1),dict(shape='RECTANGLE',size=.45,size_y=.6))], top=[('AREA',(-.1,.45,1.2),(0,.02,.05),60,(.95,.95,1),dict(size=.5))],
 rl=[('AREA',(-1.15,.80,.25),O,130,B_,dict(size=.5))], rr=[('AREA',(1.15,.80,.25),O,130,B_,dict(size=.5))], scr=[('AREA',(0,-.95,-.10),O,7,(.62,.76,1),dict(shape='RECTANGLE',size=.62,size_y=.14))], soft=[('AREA',(.5,-1.9,.9),(0,0,-.05),34,(.90,.94,1),dict(size=1.5))],
 **{f's{i}':[('AREA',po(az,el,1.5),O,46,W_,dict(size=.42))] for i,(az,el) in enumerate(((-84,18),(-60,28),(-38,36),(-12,40),(24,36),(58,26)))}, **{f'p{i}':[('AREA',(x,-.42,-.075),(x*.3,0,-.02),1.6,B_,dict(size=.075))] for i,x in enumerate((-.27,-.09,.09,.27))})
for g in LAMPS:
    if GRP and g not in GRP: continue
    for q in LAMPS[g]: lamp(g,*q[:5],g,**q[5])
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); C.objects.link(co); sc.camera=co; c.type='ORTHO'; c.ortho_scale=max(WI,WI*ASP)*U; co.location=w3(CX,CY,Z0-3000); co.rotation_euler=(math.pi/2,0,0); c.clip_end=20
r=sc.render; r.engine='CYCLES'; r.resolution_x=RX; r.resolution_y=round(RX*ASP); y=sc.cycles; y.samples=SPP; y.use_adaptive_sampling=True; y.adaptive_threshold=.015; y.max_bounces=10; y.diffuse_bounces=2; y.glossy_bounces=3; y.transmission_bounces=8; y.transparent_max_bounces=8; y.sample_clamp_indirect=4; y.use_denoising=False; y.caustics_reflective=False; y.caustics_refractive=False; r.film_transparent=True; r.threads_mode='FIXED'; r.threads=4; sc.cycles_curves.shape='RIBBONS'
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[1].default_value=0
vl=sc.view_layers[0]; [vl.lightgroups.add(name=g) for g in LAMPS if not GRP or g in GRP]; vl.use_pass_z=True; vl.cycles.denoising_store_passes=True
f=r.image_settings; f.media_type='MULTI_LAYER_IMAGE'; f.file_format='OPEN_EXR_MULTILAYER'; f.color_depth='16'; r.filepath=OUT; bpy.ops.render.render(write_still=True)
