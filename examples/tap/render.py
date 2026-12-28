"""Comparison renderer for the pinned HairSample_Male asset, native VRM 0 coordinates."""
import io, json, struct, os, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import moderngl as gl

f = open('dancer.vrm','rb')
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

def check(frames):
    assert len(frames)==121
    attrs = doc['meshes'][1]['primitives'][0]['attributes']
    idx = np.unique(np.concatenate([read(p['indices']).ravel() for p in doc['meshes'][1]['primitives'] if p['material']==12]))
    p,j,w = [read(attrs[k])[idx] for k in ('POSITION','JOINTS_0','WEIGHTS_0')]
    lows = []
    for frame in frames:
        assert all(abs(np.linalg.norm(q)-1)<1e-4 for q in frame['rotations'].values())
        m = skin(1,globals_for(frame))[j]
        y = np.einsum('ij,ijk,ik->i',w,m[:,:,1,:],np.c_[p,np.ones(len(p))])
        lows.append([y[p[:,0]<0].min(),y[p[:,0]>0].min()])
    low = np.min(lows[:-1],axis=1)*1000
    print('lowest shoe vertex in mm (min / median / max)',np.round([low.min(),np.median(low),low.max()],2))
    print('endpoint error',np.max(abs(globals_for(frames[0])-globals_for(frames[-1]))))

W,H = 416,436
Z = 204
S = 2
def init():
    global ctx,prog,draws,fb
    ctx = gl.create_standalone_context(backend='egl')
    prog = ctx.program(vertex_shader="""#version 330
    in vec3 p,n; in vec2 uv; in vec4 joints,weights;
    uniform mat4 b[91];
    uniform vec4 projection;
    uniform int shadow;
    out vec2 tex; out vec3 norm;
    void main(){
      mat4 m=mat4(0.);
      for(int k=0;k<4;k++) m+=b[int(joints[k])]*weights[k];
      vec3 a=(m*vec4(p,1.)).xyz;
      if(shadow==1) a=vec3(a.x-.42*a.y,0.,a.z+.39*a.y);
      vec3 forward=normalize(vec3(.48,0.,-1.));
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
      float rim=1.-abs(dot(N,normalize(vec3(.48,.12,-1.))));
      vec3 shaded=c.rgb*tint*mix(vec3(.72,.74,.84),vec3(1.05,1.025,1.),smoothstep(-.35,.35,d));
      color=vec4(shaded+.056*rim*rim+.012,1.);
    }""")
    fb = {h:ctx.simple_framebuffer((W*S,h*S),components=4) for h in [H,Z]}
    draws = []
    for node in nodes:
        if 'mesh' not in node: continue
        parts = doc['meshes'][node['mesh']]['primitives']
        attr = parts[0]['attributes']
        vb = ctx.buffer(np.hstack([read(attr[k]) for k in ['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0']]).astype('f4'))
        batches = []
        for mi in sorted(set(p['material'] for p in parts)):
            ids = np.concatenate([read(p['indices']).ravel() for p in parts if p['material']==mi])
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

def render(mats,h,shadow):
    buf=fb[h]
    buf.use()
    buf.clear(0,0,0,0)
    ppm,center = (210,.895) if h==H else (396,.174)
    prog['projection'].value=(ppm*2/W,ppm*2/h,center,0. if h==H else .045)
    prog['shadow'].value=int(shadow)
    for si,batches in draws:
        prog['b'].write(skin(si,mats).transpose(0,2,1).astype('f4').tobytes())
        for vao,tex,tint in batches:
            tex.use()
            prog['tint'].value=tint
            vao.render()
    return Image.frombytes('RGBA',buf.size,buf.read(components=4)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((W,h),Image.Resampling.LANCZOS)
def stage(m,h):
    floor=(H//2+188) if h==H else Z//2+69
    y,x=np.mgrid[:h,:W]
    d=(x-W/2)**2/W**2 + (y/h-.37)**2
    rgb=np.array([240,243,247])-d[:,:,None]*20
    rgb[y>floor-28]=np.array([214,222,230])
    bg=Image.fromarray(rgb.astype('uint8'))
    draw=ImageDraw.Draw(bg)
    for dy in [-18,0,24]:
        draw.line((0,floor+dy,W,floor+dy),fill='#c7d2df')
    for dx in range(-4,5):
        draw.line((W/2+dx*74,floor-28,W/2+dx*95,h),fill='#c7d2df')
    mask=render(m,h,True).getchannel('A').filter(ImageFilter.GaussianBlur(3 if h==H else 5)).point(lambda a:a*.26)
    bg.paste((54,69,92),(0,0,W,h),mask)
    body=render(m,h,False)
    bg.paste(body,mask=body.getchannel('A'))
    return bg
def font(size):
    return ImageFont.truetype(os.getenv('FONT','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),size)
def compose(poses,index):
    out=Image.new('RGB',(W*2+2,H+Z+64),'#172637')
    d=ImageDraw.Draw(out)
    for i,pose in enumerate(poses):
        x=i*(W+2)
        d.text((x+20,15),['A    Without skill','B    With skill'][i],font=font(21),fill='#ffffff')
        for k in range(8):
            d.rounded_rectangle((x+W-133+k*14,24,x+W-124+k*14,32),radius=4,fill='#6de0cd' if k==index//15 else '#516174')
        mat=globals_for(pose)
        out.paste(stage(mat,H),(x,56))
        out.paste(stage(mat,Z),(x,58+H))
        d.rectangle((x,58+H,x+W-1,58+H+24),fill='#314257')
        d.text((x+13,H+61),'FOOTWORK    /    1.9×',font=font(12),fill='white')
    return out
if __name__=='__main__':
    if 'preview' in sys.argv:
        init()
        p={'hips':nodes[bones['hips']]['translation'],'rotations':{}}
        compose([p,p],0).save('sample.png')
    else:
        takes=[json.loads(Path(folder,'motion.json').read_text()) for folder in ('a','b')]
        for take in takes: check(take)
        init()
        Path('frames').mkdir(exist_ok=True)
        for i in range(120):
            compose([t[i] for t in takes],i).save(f'frames/{i:03}.png',compress_level=2)
