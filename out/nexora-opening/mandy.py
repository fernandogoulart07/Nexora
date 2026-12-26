"""Mandy in Blender (Cycles): the relief of her photograph (geo.npz), her hair strand by strand (strands.npz), the nap of the fleece. Orthographic, so the picture falls exactly on the photograph.
python mandy.py OUT.exr CX CY WIDTH ASPECT RESX SPP      (centre and width of the frame in geo px)"""
import bpy, math, sys, numpy as np, os, cv2
from mathutils import Vector
OUT=sys.argv[1]; CX,CY,WI,ASP=map(float,sys.argv[2:6]); RX=int(sys.argv[6]); SPP=int(sys.argv[7]); GRP=sys.argv[8].split(',') if len(sys.argv)>8 else None
U=.000813; G=np.load('geo.npz'); Z,al,col=G['z'].copy(),G['a'],G['col']; H,W=Z.shape; X0,Y0,Z0=468.,165.,float(np.median(Z[130:200,410:470])); w3=lambda x,y,z:np.stack([(x-X0)*U,(z-Z0)*U,-(y-Y0)*U],-1)      # the middle of her head is the origin; the lens is at -Y
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; C=sc.collection
YB=int(min(H,CY+WI*ASP/2+160)); M=al>.5; M[YB:]=0; M[14:60,430:500]|=cv2.morphologyEx(M.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((31,31),np.uint8))[14:60,430:500]>0
def grid(mask,name,mat,back=.09):
    idx=np.full((H,W),-1); idx[mask]=np.arange(mask.sum()); yy,xx=np.nonzero(mask); V=w3(xx.astype(float),yy.astype(float),Z[mask]); q=mask[:-1,:-1]&mask[1:,:-1]&mask[:-1,1:]&mask[1:,1:]; F=np.stack([idx[:-1,:-1][q],idx[1:,:-1][q],idx[1:,1:][q],idx[:-1,1:][q]],1)
    # the edge of the figure goes on backwards, so that light from behind meets a body and not a sheet
    e=np.concatenate([np.stack([F[:,i],F[:,(i+1)%4]],1) for i in range(4)]); k=np.sort(e,1); _,inv,cnt=np.unique(k[:,0].astype(np.int64)*len(V)+k[:,1],return_inverse=True,return_counts=True); b=e[cnt[inv]==1]; u=np.unique(b); mp=np.full(len(V),-1); mp[u]=np.arange(len(u)); S=[F]; n=len(V); L=[V]; pr=u.copy(); ib=cv2.GaussianBlur(mask.astype(np.float32),(0,0),7); ig=np.stack([np.gradient(ib,axis=1),np.gradient(ib,axis=0)],-1)[yy[u],xx[u]]; ig/=np.linalg.norm(ig,axis=1,keepdims=True)+1e-9; inw=np.stack([ig[:,0],ig[:,0]*0,-ig[:,1]],1)
    for j,(dy,s) in enumerate(((.006,.0004),(.022,.0022),(.05,.007),(back,.020))): v=V[u].copy(); v[:,1]+=dy; v+=inw*s; L.append(v); now=n+np.arange(len(u)); S.append(np.stack([pr[mp[b[:,1]]],pr[mp[b[:,0]]],now[mp[b[:,0]]],now[mp[b[:,1]]]],1)); pr=now; n+=len(u)
    V=np.concatenate(L); F=np.concatenate(S); me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
    uv=me.uv_layers.new(name='uv'); vx=np.concatenate([xx]+[xx[u]]*4).astype(np.float32); vy=np.concatenate([yy]+[yy[u]]*4).astype(np.float32); uv.data.foreach_set('uv',np.stack([(vx+.5)/W,1-(vy+.5)/H],1)[F.ravel()].astype(np.float32).ravel()); me.materials.append(mat); o=bpy.data.objects.new(name,me); C.objects.link(o); return o


def image(name,a,cs='sRGB'):
    h,w=a.shape[:2]; p=np.ones((h,w,4),np.float32); p[...,:3]=a if a.ndim==3 else a[...,None]; i=bpy.data.images.new(name,w,h,float_buffer=False); i.colorspace_settings.name=cs; i.pixels.foreach_set(p[::-1].ravel()); i.pack(); return i
import cv2
B=np.load('bust.npz'); big=B['rgb'].astype(np.float32)/255; hm=np.load('strands.npz')['m']
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import facemap; fm=facemap.Map('.')          # her eyes are shut in the picture that is lit: what comes out is the light on her, and the films put every frame of the face under it
hmB=cv2.resize(hm.astype(np.float32),(big.shape[1],big.shape[0])); ov=fm.oval(*big.shape[:2])*(1-cv2.GaussianBlur(cv2.dilate(hmB,np.ones((7,7))),(0,0),4))
if fm.on: sh=cv2.imread('f07/raw/open00.png')[...,::-1].astype(np.float32)/255; big=big*(1-ov[...,None])+fm.lay(sh,0,0,1.,big.shape[1],big.shape[0])*ov[...,None]
# the colour of things without the light of the studio: the fleece loses most of its shading (the relief makes it again), the skin a little
lin=big; lum=lin.max(2); blue=np.clip((lin[...,2]-np.maximum(lin[...,0],lin[...,1])*1.6)/.12,0,1); blue=cv2.GaussianBlur(blue,(0,0),2); hue=np.array([.035,.045,.62],np.float32); s=np.clip(lin[...,2]/.62,.25,1.25)**.45; fle=hue[None,None]*s[...,None]
gr=lin.mean(2,keepdims=True); sk0=np.clip((lin[...,0]-lin[...,2])/.15,0,1)[...,None]; lin=lin*(1-.06*sk0)+gr*.06*sk0
base=lin*(1-blue[...,None])+fle*blue[...,None]; hmb=cv2.GaussianBlur(cv2.resize(hm.astype(np.float32),(big.shape[1],big.shape[0])),(0,0),3); neu=np.clip(1-(lin.max(2)-lin.min(2))/.16,0,1); band=neu*np.clip((lum-.35)/.1,0,1); yy=np.mgrid[0:big.shape[0],0:1][0]; band=cv2.GaussianBlur((band*(yy>1300)*(yy<1900)).astype(np.float32),(0,0),3); band=cv2.morphologyEx(band,cv2.MORPH_CLOSE,np.ones((41,41)))
np.save('ov.npy',ov.astype(np.float16)); base=np.clip(base,0,1); hmb[:140,900:1600]=1; base=base*(1-hmb[...,None])+np.array([.10,.095,.10])*hmb[...,None]; I=image('base',base); eg=np.zeros(big.shape[:2],np.float32); q=np.load('f07/q.npy') if fm.on else None
for o in ((0,24) if fm.on else ()): e_=q[o:o+24]; c_=e_.mean(0); cv2.fillPoly(eg,[((c_+(e_-c_)*[1.35,2.3])+[560,-fm.dy]).astype(np.int32)],1.)          # the eyes: no gloss of their own here (the frames of the face bring it)
eg=cv2.GaussianBlur(eg,(0,0),9); IE=image('eyes',eg,'Non-Color'); IM=image('mask',np.dstack([blue,hmb,band]),'Non-Color')
det=cv2.GaussianBlur(lum,(0,0),1.2)-cv2.GaussianBlur(lum,(0,0),9); np.save('base.npy',(base*255+.5).astype(np.uint8)); ID=image('det',np.clip(det*2+.5,0,1),'Non-Color')
m=bpy.data.materials.new('skin'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; N=t.nodes.new; Lk=t.links.new
ti=N('ShaderNodeTexImage'); ti.image=I; ti.interpolation='Cubic'; tm=N('ShaderNodeTexImage'); tm.image=IM; sp=N('ShaderNodeSeparateColor'); Lk(tm.outputs[0],sp.inputs[0]); td=N('ShaderNodeTexImage'); td.image=ID; Lk(ti.outputs[0],b.inputs['Base Color'])
def mr(src,lo,hi): r=N('ShaderNodeMapRange'); Lk(src,r.inputs[0]); r.inputs[3].default_value=lo; r.inputs[4].default_value=hi; return r.outputs[0]
def math_(op,a,c): q=N('ShaderNodeMath'); q.operation=op; [Lk(v,q.inputs[i]) if hasattr(v,'links') or hasattr(v,'is_linked') else setattr(q.inputs[i],'default_value',v) for i,v in enumerate((a,c))]; return q.outputs[0]
ro=math_('SUBTRACT',mr(sp.outputs[0],.47,.92),math_('MULTIPLY',sp.outputs[2],.16)); Lk(ro,b.inputs['Roughness']); Lk(mr(sp.outputs[0],0,.55),b.inputs['Sheen Weight']); b.inputs['Sheen Tint'].default_value=(.10,.14,1,1); b.inputs['Sheen Roughness'].default_value=.45; Lk(math_('MULTIPLY',sp.outputs[2],.65),b.inputs['Metallic'])
sk=math_('SUBTRACT',1.,math_('MINIMUM',1.,math_('ADD',math_('ADD',sp.outputs[0],sp.outputs[1]),sp.outputs[2]))); Lk(math_('MULTIPLY',sk,.12),b.inputs['Subsurface Weight']); b.inputs['Subsurface Radius'].default_value=(1,.32,.16); b.inputs['Subsurface Scale'].default_value=.004; te=N('ShaderNodeTexImage'); te.image=IE; Lk(mr(te.outputs[0],.36,.0),b.inputs['Specular IOR Level'])
no=N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1500; no.inputs['Detail'].default_value=3; tc=N('ShaderNodeTexCoord'); Lk(tc.outputs['Object'],no.inputs['Vector']); b1=N('ShaderNodeBump'); b1.inputs['Strength'].default_value=.16; b1.inputs['Distance'].default_value=.0004; Lk(no.outputs[0],b1.inputs['Height']); b2=N('ShaderNodeBump'); b2.inputs['Strength'].default_value=.35; b2.inputs['Distance'].default_value=.0012; Lk(td.outputs[0],b2.inputs['Height']); Lk(b1.outputs[0],b2.inputs['Normal']); Lk(b2.outputs[0],b.inputs['Normal'])
grid(M,'body',m)


def curves(name,P,r0,taper,mat):
    n,k=P.shape[:2]; c=bpy.data.hair_curves.new(name); c.add_curves([k]*n); c.points.foreach_set('position',P.astype(np.float32).ravel()); r=(np.asarray(r0,np.float32)[:,None]*taper[None]).ravel(); a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',r.astype(np.float32)); c.materials.append(mat); o=bpy.data.objects.new(name,c); C.objects.link(o); return o
def hairmat(n,**k):
    q=bpy.data.materials.new(n); q.use_nodes=True; t=q.node_tree; t.nodes.clear(); h=t.nodes.new('ShaderNodeBsdfHairPrincipled'); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(h.outputs[0],o.inputs[0]); h.model='CHIANG'; h.parametrization=k.pop('par','MELANIN')
    for a,v in k.items(): h.inputs[a.replace('_',' ')].default_value=v
    return q
S=np.load('strands.npz'); P=S['p']; P=w3(P[...,0].astype(float),P[...,1].astype(float),P[...,2].astype(float)); K=P.shape[1]; v=np.linspace(0,1,K); rn=np.random.default_rng(3)
curves('hair',P,.000048*S['r']*(.7+.6*rn.random(len(P))),np.where(v>.88,1-(v-.88)/.12*.8,1)*(.75+.25*np.minimum(1,v*4)),hairmat('hair',Melanin=.975,**{'Melanin_Redness':.0,'Roughness':.27,'Radial_Roughness':.34,'Coat':.0,'Random_Color':.25,'Random_Roughness':.35,'IOR':1.55}))
# the nap of the fleece: short hairs, thick where the cloth turns away from us and the light behind catches it
f=cv2.resize(blue,(W,H),interpolation=cv2.INTER_AREA)*M; gx,gy=np.gradient(cv2.GaussianBlur(Z,(0,0),1.),axis=1),np.gradient(cv2.GaussianBlur(Z,(0,0),1.),axis=0); sl=np.sqrt(gx**2+gy**2); er=cv2.erode(M.astype(np.uint8),np.ones((3,3),np.uint8))>0
pr=f*(f>.6)*(.10+np.clip(sl/2.2,0,1.6))*(np.arange(H)[:,None]<YB); pr=pr/pr.sum(); nf=150000 if WI>500 else 190000; i=rn.choice(H*W,nf,p=pr.ravel()); y,x=np.divmod(i,W); x=x+rn.random(nf)-.5; y=y+rn.random(nf)-.5; iy,ix=np.clip(y.round().astype(int),0,H-1),np.clip(x.round().astype(int),0,W-1); z=Z[iy,ix]; n=np.stack([gx[iy,ix],gy[iy,ix],-np.ones(nf)],1); n[:,:2]*=1; n=np.stack([gx[iy,ix],gy[iy,ix],-np.ones(nf)],1)
edge=~er[iy,ix]; n/=np.linalg.norm(n,axis=1,keepdims=True); d=n+rn.normal(size=(nf,3))*.55+np.array([0,.25,0]); d/=np.linalg.norm(d,axis=1,keepdims=True); L=(1.0+2.6*rn.random(nf)**2)*1.25; t_=np.linspace(0,1,5)[None,:,None]; c=rn.normal(size=(nf,1,3))*.5; Q=np.stack([x,y,z],1)[:,None]+(d[:,None]*t_+c*t_**2)*L[:,None,None]
curves('nap',w3(Q[...,0],Q[...,1],Q[...,2]),.000026*(.7+.6*rn.random(nf)),np.array([1,.95,.8,.6,.25]),hairmat('nap',par='COLOR',Color=(.05,.065,.80,1),Roughness=.55,Radial_Roughness=.7,IOR=1.45))
# a little down on the cheek and the jaw, that only a light from the side shows
sk_=(1-cv2.resize(np.maximum(blue,hmb),(W,H)))*(cv2.resize(band,(W,H))<.2)*M*(np.arange(H)[:,None]<300)*(np.arange(H)[:,None]>150); pr=sk_*np.clip(sl/1.5-.2,0,1.5); pr/=pr.sum(); nf=5000; i=rn.choice(H*W,nf,p=pr.ravel()); y,x=np.divmod(i,W); x=x+rn.random(nf)-.5; y=y+rn.random(nf)-.5; iy,ix=np.clip(y.round().astype(int),0,H-1),np.clip(x.round().astype(int),0,W-1); n=np.stack([gx[iy,ix],gy[iy,ix],-np.ones(nf)],1); n/=np.linalg.norm(n,axis=1,keepdims=True); d=n*.6+np.array([0,.7,0])+rn.normal(size=(nf,3))*.25; Q=np.stack([x,y,Z[iy,ix]],1)[:,None]+d[:,None]*t_*(1.1+rn.random(nf)[:,None,None]*1.2)
curves('down',w3(Q[...,0],Q[...,1],Q[...,2]),np.full(nf,.0000085),np.array([1,.9,.7,.5,.2]),hairmat('down',Melanin=.12,Roughness=.4,Radial_Roughness=.4))


def lamp(n,kind,loc,look,energy,color,lg,**k):
    d=bpy.data.lights.new(n,kind); d.energy=energy; d.color=color; o=bpy.data.objects.new(n,d); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.lightgroup=lg
    for a,v in k.items(): setattr(d,a,v)
O=(0,0,0)
LAMPS=dict(back=[('AREA',(0,.60,.02),(0,0,.0),60,(1,.88,.72),dict(size=.95,shape='DISK'))],
 high=[('SPOT',(0,1.3,1.55),(0,.02,-.12),900,(.80,.88,1),dict(spot_size=1.2,shadow_soft_size=.08))],
 rl=[('AREA',(-1.25,1.05,.30),O,260,(.42,.58,1),dict(size=.55))], rr=[('AREA',(1.25,1.05,.30),O,260,(.42,.58,1),dict(size=.55))],
 k0=[('SPOT',(-1.45,-1.35,.95),(0,0,-.05),95,(1,.95,.88),dict(spot_size=.7,shadow_soft_size=.05))], k1=[('SPOT',(-.75,-1.9,.75),(0,0,-.05),95,(1,.95,.88),dict(spot_size=.7,shadow_soft_size=.05))], k2=[('SPOT',(.15,-2.0,.62),(0,0,-.05),95,(1,.95,.88),dict(spot_size=.7,shadow_soft_size=.05))], k3=[('SPOT',(1.1,-1.65,.80),(0,0,-.05),95,(1,.95,.88),dict(spot_size=.7,shadow_soft_size=.05))],
 soft=[('AREA',(-.6,-2.2,1.2),(0,0,-.1),42,(.92,.95,1),dict(size=1.6))], floor=[('AREA',(0,-.9,-1.5),(0,0,-.1),26,(.34,.48,1),dict(size=1.6))])
for g in LAMPS:
    if GRP and g not in GRP: continue
    for q in LAMPS[g]: lamp(g,*q[:5],g,**q[5])
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); C.objects.link(co); sc.camera=co; c.type='ORTHO'; c.ortho_scale=max(WI,WI*ASP)*U; co.location=w3(CX,CY,Z0-3000); co.rotation_euler=(math.pi/2,0,0); c.clip_end=20
r=sc.render; r.engine='CYCLES'; r.resolution_x=RX; r.resolution_y=round(RX*ASP); y=sc.cycles; y.samples=SPP; y.use_adaptive_sampling=True; y.adaptive_threshold=.015; y.max_bounces=10; y.diffuse_bounces=2; y.glossy_bounces=3; y.transmission_bounces=8; y.transparent_max_bounces=8; y.sample_clamp_indirect=4; y.use_denoising=False; y.caustics_reflective=False; y.caustics_refractive=False; r.film_transparent=True; r.threads_mode='FIXED'; r.threads=4; sc.cycles_curves.shape='RIBBONS'
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[1].default_value=0
vl=sc.view_layers[0]; [vl.lightgroups.add(name=g) for g in LAMPS if not GRP or g in GRP]; vl.use_pass_z=True; vl.cycles.denoising_store_passes=True
f=r.image_settings; f.media_type='MULTI_LAYER_IMAGE'; f.file_format='OPEN_EXR_MULTILAYER'; f.color_depth='16'; r.filepath=OUT; bpy.ops.render.render(write_still=True)
