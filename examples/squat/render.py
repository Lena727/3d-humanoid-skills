"""Comparison renderer for the pinned HairSample_Female asset, native VRM 0 coordinates."""
import io, json, struct, os, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import moderngl as gl

f = open('actor.vrm','rb')
f.seek(12)
size, kind = struct.unpack('<II', f.read(8))
doc = json.loads(f.read(size))
f.read(8)
data = f.read()
nodes = doc['nodes']
vrm = doc['extensions']['VRM']
bones = {b['bone']: b['node'] for b in vrm['humanoid']['humanBones']}
def view(i):
    v = doc['bufferViews'][i]
    s = v.get('byteOffset', 0)
    return data[s:s+v['byteLength']]
def read(i):
    a = doc['accessors'][i]
    return np.frombuffer(view(a['bufferView']),{5123:'<u2',5125:'<u4',5126:'<f4',5121:'u1'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
def globals_for(frame):
    mats = np.tile(np.eye(4),(len(nodes),1,1))
    mats[:,:3,3] = [n['translation'] for n in nodes]
    q = np.array([n['rotation'] for n in nodes],float)
    for k,v in frame['rotations'].items():
        q[bones[k]] = v
    mats[bones['hips'],:3,3] = frame['hips']
    mats[:,:3,:3] = Rotation.from_quat(q).as_matrix()
    def descend(i):
        for c in nodes[i].get('children',[]):
            mats[c] = mats[i] @ mats[c]
            descend(c)
    for i in doc['scenes'][0]['nodes']:
        descend(i)
    return mats
def skin(si, mats):
    s = doc['skins'][si]
    return mats[s['joints']] @ read(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)

W,H,S = 470,566,2
def init():
    global ctx,prog,draws,fb,facebuf,face,blink,rounding,fx,unit,cloth,logo
    ctx = gl.create_standalone_context(backend='egl')
    prog = ctx.program(vertex_shader="""#version 330
    in vec3 p,n; in vec2 uv; in vec4 joints,weights;
    uniform mat4 b[160];
    uniform vec4 projection;
    uniform int shadow;
    out vec2 tex; out vec3 norm;
    void main(){
      mat4 m=mat4(0.);
      for(int k=0;k<4;k++) m+=b[int(joints[k])]*weights[k];
      vec3 a=(m*vec4(p,1.)).xyz;
      if(shadow==1) a=vec3(a.x-.42*a.y,0.,a.z+.39*a.y);
      vec3 forward=normalize(vec3(1.05,0.,-1.));
      vec3 side=vec3(forward.z,0.,-forward.x);
      float depth=dot(a,forward);
      gl_Position=vec4((dot(a,side)-projection.w)*projection.x,
           (a.y*.9928-depth*.12-projection.z)*projection.y,
           -.25*(depth+.121*a.y),1.);
      tex=uv;norm=mat3(m)*n;
    }""",fragment_shader="""#version 330
    in vec2 tex;in vec3 norm;
    uniform sampler2D diffuse;
    uniform vec3 tint;
    out vec4 color;
    void main(){
      vec4 c=texture(diffuse,tex);
      if(c.a<.45) discard;
      vec3 N=normalize(norm);
      float d=dot(N,normalize(vec3(.6,.9,-.6)));
      float rim=1.-abs(dot(N,normalize(vec3(1.05,.12,-1.))));
      vec3 shaded=c.rgb*tint*mix(vec3(.72,.74,.84),vec3(1.05,1.025,1.),smoothstep(-.35,.35,d));
      color=vec4(shaded+.056*rim*rim+.012,1.);
    }""")
    fb = {h:ctx.simple_framebuffer((W*S,h*S),components=4) for h in [H]}
    draws = []
    for node in nodes:
        if 'mesh' not in node: continue
        parts = doc['meshes'][node['mesh']]['primitives']
        attr = parts[0]['attributes']
        vb = ctx.buffer(np.hstack([read(attr[k]) for k in ['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0']]).astype('f4'))
        if node['mesh']==0:
            facebuf=vb
            face=np.hstack([read(attr[k]) for k in ['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0']]).astype('f4')
            blink,rounding=[read(parts[0]['targets'][i]['POSITION']) for i in [12,31]]
        if node['mesh']==2:
            parts=[pr for ix,pr in enumerate(parts) if ix>=6 and not 50<=ix<=65]
        batches = []
        for mi in sorted(set(p['material'] for p in parts)):
            ids = np.concatenate([read(p['indices']).ravel() for p in parts if p['material']==mi])
            if mi in (10,11): continue
            if mi==9:
                tri=ids.reshape(-1,3)
                pts=read(attr['POSITION'])[tri].mean(1)
                ids=tri[((np.abs(pts[:,0])>.512)&(pts[:,1]>1.20))|(pts[:,1]>1.367)].flatten()
            ib = ctx.buffer(ids.astype('u4'))
            vao = ctx.vertex_array(prog,[(vb,'3f 3f 2f 4f 4f','p','n','uv','joints','weights')],ib)
            ti = doc['materials'][mi]['pbrMetallicRoughness']['baseColorTexture']['index']
            im = Image.open(io.BytesIO(view(doc['images'][doc['textures'][ti]['source']]['bufferView']))).convert('RGBA')
            texture = ctx.texture(im.size,4,im.tobytes())
            texture.build_mipmaps()
            tint = vrm['materialProperties'][mi]['vectorProperties']['_Color'][:3]
            batches.append((vao,texture,tint))
        draws.append((node['skin'],batches))
    ctx.enable(gl.DEPTH_TEST)
    init_cloth()

from functools import lru_cache

def font(size):
    return ImageFont.truetype(os.getenv('FONT','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),size)

def init_cloth():
    global fx,logo,cloth,unit,ibuf
    fx=ctx.program(vertex_shader="""#version 330
    in vec3 p,n,base;
    in vec2 uv;
    uniform vec4 projection;
    uniform int shadow;
    out vec3 N,C;
    out vec2 coords;
    void main(){
      vec3 a=p;
      if(shadow==1) a=vec3(a.x-.42*a.y,0.,a.z+.39*a.y);
      vec3 forward=normalize(vec3(1.05,0.,-1.));
      vec3 side=vec3(forward.z,0.,-forward.x);
      float depth=dot(a,forward);
      gl_Position=vec4((dot(a,side)-projection.w)*projection.x,
           (a.y*.9928-depth*.12-projection.z)*projection.y,
           -.25*(depth+.121*a.y),1.);
      N=n;C=base;coords=uv;
    }""",fragment_shader="""#version 330
    in vec3 N,C;
    in vec2 coords;
    uniform sampler2D label;
    out vec4 color;
    void main(){
      vec3 n=normalize(N);
      float d=dot(n,normalize(vec3(.72,1.,-.51)));
      float v=abs(dot(n,normalize(vec3(1.05,.12,-1.))));
      vec3 pigment=C;
      if(abs(coords.y+3.) < .001 && coords.x > .43) pigment=vec3(.98);
      if(coords.y>=0. && coords.y<=1. && coords.x>=0. && coords.x<=1.)
         pigment=mix(C,vec3(1.),texture(label,coords).r);
      vec3 lit=pigment*(.52+.48*smoothstep(-.4,.4,d)+.12*max(d,0.));
      lit+=vec3(.1,.16,.22)*pow(1.-v,2.)+.07*pow(max(0.,dot(n,normalize(vec3(.8,.65,-.9)))),12.);
      color=vec4(C.r>1.?C:lit,1.);
    }""")
    img=Image.new('L',(384,120))
    dr=ImageDraw.Draw(img)
    dr.text((192,54),'adidas',anchor='mm',font=font(100),fill=255)
    logo=ctx.texture(img.size,1,img.tobytes())
    logo.build_mipmaps()
    unit=ctx.buffer(reserve=4000000)
    ibuf=ctx.buffer(reserve=4000000)
    cloth=ctx.vertex_array(fx,[(unit,'3f 3f 3f 2f','p','n','base','uv')],ibuf)

red=[.78,.09,.13]
dark=[.088,.115,.175]
trim=[.96,.965,.94]
blk=[.041,.051,.081]
def norm(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)
@lru_cache(None)
def triangles(r,c):
    a=np.arange((r-1)*c).reshape(-1,c)
    b=np.roll(a,-1,axis=1)
    return np.stack([a,b,a+c,b,b+c,a+c],axis=-1).ravel()
def patch(p,n,col,uv=None):
    global count
    r,c=p.shape[:2]
    buf=np.empty((r,c,11),'f4')
    buf[:,:,:3]=p
    buf[:,:,3:6]=n
    buf[:,:,6:9]=col
    buf[:,:,9:]= -1 if uv is None else uv
    chunks.append(buf.reshape(-1,11))
    indices.append(triangles(r,c)+count)
    count+=r*c
def tube(path,rad,side,color,stripes=False,aspect=1.,jacket=False,steps=48):
    path=np.asarray(path)
    if jacket:
        from scipy.ndimage import gaussian_filter1d
        path=gaussian_filter1d(path,.85,axis=0,mode='nearest')
    tang=norm(np.gradient(path,axis=0))
    y=norm(np.cross(tang,side))
    x=norm(np.cross(y,tang))
    angles=np.arange(steps)*2*np.pi/steps
    cs=np.cos(angles)[None,:,None]
    sn=np.sin(angles)[None,:,None]
    d=x[:,None,:]*cs+y[:,None,:]*sn*aspect
    radii=np.asarray(rad)[:,None,None]
    p=path[:,None,:]+d*radii
    n=norm(np.cross(np.roll(p,-1,1)-np.roll(p,1,1),np.gradient(p,axis=0)))
    col=np.broadcast_to(color,p.shape).copy().astype(float)
    uv=None
    if stripes:
        k=np.minimum(np.arange(steps),steps-np.arange(steps))
        uv=np.zeros((len(path),steps,2))
        uv[:,:,1]=-3
        uv[:,(k==0)|(k==2),0]=1.
        uv[-3:,:,0]=0.
        col[-3:,:,:]=np.array(color)*.69
        col[-2,:,:]=np.array(color)*.83
    if jacket:
        # front is the +90 degree meridian
        col[:,steps//4]=[.22,.035,.038]
        col[:3]*=.7
        col[-3:]*=.72
        uv=np.zeros((len(path),steps,2))
        uv[:,:,0]=(.067-radii[:,:,0]*cs[:,:,0])/.080+.5
        uv[:,:,1]=(len(path)-6-np.arange(len(path)))[:,None]*1.25+.5
        uv[:,sn[0,:,0]<0]=-1
        uv[:,:,1]=np.maximum(uv[:,:,1],-1.)
    patch(p,n,col,uv)
    return p
def cylinder(a,b,r,col):
    v=norm(b-a)
    side=np.eye(3)[np.argmin(abs(v))]
    tube([a,a+.0001*v,b-.0001*v,b],[.00001,r,r,.00001],side,col,steps=16)
def clothing(m,frame):
    global chunks,indices,count
    chunks,indices,count=[],[],0
    def at(k,offset=(0,0,0)):
        a=m[bones[k]]
        return a[:3,3]+a[:3,:3]@offset
    def axis(k,i):
        return m[bones[k],:3,i]
    # Hip yoke, pullover body and raised collar.
    hx=axis('hips',0)
    tube([at('hips',(0,h,.009)) for h in [-.118,-.100,-.075,-.025,.035]],[.018,.102,.136,.14,.12],hx,dark,aspect=.74)
    rings=[('hips',-.038,.12),('hips',-.034,.137),('hips',-.008,.137),
        ('hips',.005,.148),('spine',-.027,.142),('spine',.005,.14),('spine',.047,.128),
        ('chest',-.021,.125),('chest',.022,.134),('chest',.063,.149),
        ('upperChest',-.03,.15),('upperChest',.004,.151),('upperChest',.035,.152),
        ('upperChest',.065,.149),('upperChest',.089,.117),
        ('neck',-.004,.071),('neck',.02,.068),('neck',.031,.055)]
    path=[at(k,(0,h,.006)) for k,h,r in rings]
    p=tube(path,[r for k,h,r in rings],[axis(k,0) for k,h,r in rings],red,aspect=.78,jacket=True,steps=96)
    for i in range(2,len(path)-2):
        cylinder(p[i,24],p[i+1,24],.0023,[.82,.81,.76])
    cylinder(p[-3,24],p[-3,24]+np.array([0,-.021,-.007]),.004,trim)
    tube([at('neck',(0,-.04,0)),at('neck'),at('head'),at('head',(0,.04,0))],[.044,.043,.039,.042],axis('neck',0),[1.,.79,.65])
    # Gather the cropped back hair in a high tied bun.
    crown=at('head',(0,.123,.082))
    for j in range(2):
        rings=np.linspace(-1.54,1.54,16)
        radius=[.056,.043][j]
        center=crown+axis('head',1)*j*.029
        tube([center+axis('head',1)*radius*np.sin(t) for t in rings],
            radius*np.cos(rings),axis('head',0),[.14,.10,.17])
    ball=np.linspace(-1.54,1.54,22)
    tube([at("head",(0,.099+.081*np.sin(t),.016)) for t in ball],.083*np.cos(ball),axis("head",0),[.19,.14,.21],aspect=1.04)
    for s,sign in [('right',1),('left',-1)]:
        for arm in [True,False]:
            key,mid,end=[s+k for k in (('UpperArm','LowerArm','Hand') if arm else ('UpperLeg','LowerLeg','Foot'))]
            a,b,c=map(at,(key,mid,end))
            if arm:
                rs=[.006,.032,.048,.057,.055,.049,.048,.046,.048,.049,.046,.044,.042,.044,.042,.037,.041,.035,.029,.028,.023,.002]
                side=axis(key,1)
            else:
                rs=[.007,.057,.072,.077,.081,.079,.075,.069,.064,.061,.059,.059,.061,.061,.057,.05,.051,.045,.042,.043,.042,.008]
                side=norm(sign*axis(key,0)-.69*axis(key,2))
            path=np.array([a+(b-a)*t for t in [-.18,-.14,-.095,-.02,.1,.25,.5,.75,.9,.97]]+
                [b+(c-b)*t for t in [.015,.08,.19,.32,.5,.70,.79,.84,.89,.98,1.,1.02]])
            # Transport the upper segment's stripe direction through the bend.
            r=Rotation.from_matrix(m[bones[mid],:3,:3]@m[bones[key],:3,:3].T)
            sides=Rotation.from_rotvec(np.linspace(0,1,4)[:,None]*r.as_rotvec()).apply(side)
            dirs=np.vstack(([side]*9,sides,[sides[-1]]*9))
            tube(path,rs,dirs,red if arm else dark,True,steps=40)
        # Small gold hoops.
        angles=np.arange(20)*np.pi/10
        loop=[at('head',(sign*.079,.023+.012*np.sin(t),-.003+.010*np.cos(t))) for t in angles]
        tube(loop+loop[:1],np.full(21,.0018),axis('head',0),[.99,.74,.32],steps=8)
        k=s+'Foot'
        # Low sneakers with a layered rubber outsole and three side inserts.
        angles=np.arange(48)*2*np.pi/48
        shoe=[]
        levels=[(-.137,.01,.01,-.041),(-.137,.88,.95,-.041),(-.135,1.,1.,-.041),(-.115,1.,1.,-.041),
                (-.109,.995,.99,-.041),(-.089,.96,.96,-.041),(-.080,.92,.89,-.04),
                (-.055,.90,.59,-.009),(-.018,.93,.47,.001),(.008,.94,.46,.001),(.01,.55,.3,.001)]
        for h,w,d,z in levels:
            shoe.append([at(k,(.049*w*np.cos(t),h,z+.111*d*np.sin(t))) for t in angles])
        shoe=np.array(shoe)
        colors=np.tile(trim,shoe.shape[:2]+(1,))
        colors[3]=[.59,.62,.68]
        colors[8]=[.72,.74,.77]
        colors[9:]=dark
        patch(shoe,norm(np.cross(np.gradient(shoe,axis=0),np.roll(shoe,-1,1)-np.roll(shoe,1,1))),colors)
        for side in (-1,1):
            for dz in [-.018,0,.018]:
                cylinder(at(k,(side*.047,-.111,dz-.062)),at(k,(side*.041,-.061,dz-.031)),.005,dark)
        for z in [-.026,-.041,-.056]:
            cylinder(at(k,(-.024,-.034+z,z-.026)),at(k,(.024,-.034+z,z-.026)),.003,trim)
    filt,tip,light=[np.array(frame[k],float) for k in ('filter','tip','lighter')]
    joint=filt+.26*(tip-filt)
    cylinder(filt,joint,.0042,[.87,.55,.26])
    cylinder(joint,tip,.0041,[1.15,1.,.95])
    cylinder(tip,tip+norm(tip-filt)*.004,.0043,[1.7,.26,.04] if frame['ember']>.05 else [.45,.4,.36])
    tube([light+[0,y,0] for y in [-.065,-.063,-.012,-.01]],[.001,.015,.015,.012],[1,0,0],[.04,.45,.59],aspect=.65,steps=16)
    cylinder(light+[0,-.012,0],light,.011,[.76,.78,.79])
    if frame['flame']>.01:
        h=.022*frame['flame']
        tube([light+[0,y*h,0] for y in [0,.28,.66,1]],[.002,.005,.003,.0001],[1,0,0],[2.,.84,.22],steps=12)
    unit.write(np.vstack(chunks).tobytes())
    ibuf.write(np.concatenate(indices).astype('u4').tobytes())
    return sum(len(i) for i in indices)
def camera(i):
    if 54<=i<111: return (1070,.835,.082)
    u=np.clip((i-12)/32,0,1)
    u=u*u*(3-2*u)
    ppm=float(304+167*u)
    return (ppm,(H/2-51)/ppm,.018)

def project(v,cam):
    ppm,cy,cx=cam
    x,y,z=v
    return (W/2+ppm*((-x-1.05*z)/1.45-cx),H/2-ppm*(.9928*y-.12*(1.05*x-z)/1.45-cy))

def render(m,cam,idx,shadow):
    buf=fb[H]
    buf.use()
    buf.clear(0,0,0,0)
    ppm,cy,cx=cam
    for shader in [prog,fx]:
        shader['projection'].value=ppm*2/W,ppm*2/H,cy,cx
        shader['shadow'].value=int(shadow)
    for si,batches in draws:
        prog['b'].write(skin(si,m).transpose(0,2,1).astype('f4').tobytes().ljust(160*64,b'\0'))
        for vao,tex,tint in batches:
            tex.use()
            prog['tint'].value=tint
            vao.render()
    logo.use()
    cloth.render(vertices=idx)
    return Image.frombytes('RGBA',buf.size,buf.read(components=4)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((W,H),Image.Resampling.LANCZOS)

@lru_cache(40)
def background(cam):
    ppm,cy,cx=cam
    floor=int(H/2+ppm*(cy-.087))
    y,x=np.mgrid[:H,:W]
    u=x/W
    v=y/H
    rgb=np.array([32,44,65])+np.exp(-3*((u-.2)**2+(v-.41)**2))[:,:,None]*[42,67,75]
    rgb+=np.exp(-8*((u-.92)**2+(v-.26)**2))[:,:,None]*[68,32,28]
    rgb[y>=floor]=np.array([60,74,89])+(y[y>=floor,None]-floor)*.21
    bg=Image.fromarray(np.uint8(rgb))
    d=ImageDraw.Draw(bg)
    for k in range(-9,9):
        x=W/2+ppm*(.19+k*.36-cx)
        d.line((x,0,x,floor),fill='#27394b',width=2)
        d.line((x,floor,x+(x-W/2)*.28,H),fill='#344559')
        y=floor-ppm*(.19+k*.23)
        if y<floor: d.line((0,y,W,y),fill='#324658')
    d.rectangle((0,floor-12,W,floor),fill='#233144')
    for k in [0,1,2]:
        y=floor+ppm*(.033+.067*k)
        d.line((0,y,W,y),fill='#354658')
    glow=Image.new('RGB',(W,H))
    g=ImageDraw.Draw(glow)
    for x,col in [(W*.085,'#84eafa'),(W*.92,'#ffb48e')]:
        g.line((x,-4,x,floor-80),fill=col,width=5)
    from PIL import ImageChops
    return ImageChops.add(ImageChops.add(bg.filter(ImageFilter.GaussianBlur(2)),glow.filter(ImageFilter.GaussianBlur(8))),glow.filter(ImageFilter.GaussianBlur(2)))

def effects(bg,frames,i,cam):
    from PIL import ImageChops
    layer=Image.new('RGB',(W,H))
    draw=ImageDraw.Draw(layer)
    f=frames[i]
    ppm=cam[0]
    for name,power in [('tip',f['ember']),('lighter',f['flame'])]:
        if power>0:
            pt=np.array(f[name])
            if name=="lighter":pt[1]+=.012
            x,y=project(pt,cam)
            r=ppm*(.014 if name=='tip' else .032)
            draw.ellipse((x-r,y-r,x+r,y+r),fill=(int(power*154),int(power*55),int(power*12)))
    bg=ImageChops.add(bg,layer.filter(ImageFilter.GaussianBlur(ppm*.018)))
    for kind in ['ember','smoke']:
        cloud=Image.new('L',(W,H))
        dr=ImageDraw.Draw(cloud)
        for t in range(34,-1,-1):
            if i<t:continue
            u=t/24
            event=frames[i-t]
            strength=event[kind]
            if strength<.03: continue
            if kind=='smoke':
                head=globals_for(event)[bones['head']]
                pt=head[:3,3]+head[:3,:3]@np.array([0,-.003,-.087-.34*u])
                pt[1]+=.054*u**1.5
                rad=.006+.079*u
                alpha=174
            else:
                pt=np.array(event['tip'])+np.array([-.02*u,.17*u,-.042*u])
                rad=.002+.014*u
                alpha=116
            x,y=project(pt,cam)
            x+=ppm*(.016*np.sin(i*.22-t*.35)*u)
            if kind=='smoke':
                x+=ppm*.038*u
            r=rad*ppm
            dr.ellipse((x-r,y-r,x+r,y+r),fill=int(alpha*strength*(1-t/35)))
        bg.paste((225,236,242),(0,0,W,H),cloud.filter(ImageFilter.GaussianBlur((.009 if kind=='smoke' else .004)*ppm)))
    return bg

def stage(frames,i):
    frame=frames[i]
    cam=camera(i)
    ppm=cam[0]
    m=globals_for(frame)
    idx=clothing(m,frame)
    head=m[bones['head'],:3,3].copy()
    descendants=[bones['head']]
    for k in descendants: descendants.extend(nodes[k].get('children',[]))
    for k in descendants:
        m[k,:3,:3]*=.86
        m[k,:3,3]=head+.86*(m[k,:3,3]-head)
    verts=face.copy()
    verts[:,:3]+=blink*frame['blink']+rounding*(.5*frame['pucker'])
    facebuf.write(verts.tobytes())
    bg=background(cam).copy()
    if cam[0]<800:
        mask=render(m,cam,idx,True).getchannel('A').filter(ImageFilter.GaussianBlur(5)).point(lambda a:a*.64)
        bg.paste((13,19,30),(0,0,W,H),mask)
    if cam[0]<800:
        shade=Image.new('L',(W,H))
        pen=ImageDraw.Draw(shade)
        for side in ['left','right']:
            x,y=project(m[bones[side+'Foot'],:3,3]+[0,-.137,-.035],cam)
            pen.ellipse((x-ppm*.11,y-ppm*.022,x+ppm*.11,y+ppm*.022),fill=200)
        bg.paste((7,13,26),(0,0,W,H),shade.filter(ImageFilter.GaussianBlur(6)))
    body=render(m,cam,idx,False)
    bg.paste(body,mask=body.getchannel('A'))
    return effects(bg,frames,i,cam)

def compose(takes,i):
    out=Image.new('RGB',(W*2+2,H+54),'#121928')
    d=ImageDraw.Draw(out)
    for k,take in enumerate(takes):
        x=k*(W+2)
        d.text((x+18,13),['A    Without skill','B    With skill'][k],font=font(21),fill='#f2f6fa')
        d.text((x+W-17,18),f'{i/24:04.2f} s',anchor='ra',font=font(15),fill='#b5cddd')
        out.paste(stage(take,i),(x,54))
        d.rectangle((x,51,x+(W-1)*(i+1)/144,53),fill='#7ee0d1')
    return out

if __name__=='__main__':
    takes=[json.loads(Path(folder,'motion.json').read_text()) for folder in ('a','b')]
    init()
    Path('frames').mkdir(exist_ok=True)
    for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(144)):
        compose(takes,i).save(f'frames/{i:03}.png',compress_level=2)
