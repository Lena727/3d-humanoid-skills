"""Generate the six-second take in the VRM's native coordinates."""
from pathlib import Path
import struct,json
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.interpolate import PchipInterpolator
from functools import lru_cache

here=Path(__file__).resolve().parent
with open(here.parent/'actor.vrm','rb') as f:
    f.seek(12)
    size=struct.unpack('<I',f.read(4))[0]
    f.read(4)
    model=json.loads(f.read(size))
v=np.array
offset={b['bone']:v(model['nodes'][b['node']]['translation']) for b in model['extensions']['VRM']['humanoid']['humanBones']}
X,Y,Z=np.eye(3)
def rot(axis,a):
    return Rotation.from_rotvec(axis*np.radians(a)).as_matrix()
def unit(a):
    return a/np.linalg.norm(a)
def basis(axis,guide):
    u=unit(axis)
    w=unit(np.cross(u,guide))
    return np.column_stack((u,np.cross(w,u),w))
def align(a,b,c,d):
    return basis(c,d)@basis(a,b).T
@lru_cache(None)
def track(keys):
    return PchipInterpolator(*zip(*keys))
def solve(start,end,pole,a,b):
    D=end-start
    length=np.linalg.norm(D)
    direction=D/length
    A,B=np.linalg.norm(a),np.linalg.norm(b)
    if length>A+B+1e-6: raise ValueError((length,A+B))
    h=(length**2+A*A-B*B)/(2*length)
    return start+h*direction+np.sqrt(max(A*A-h*h,0))*basis(direction,pole)[:,1]

def pose(t,debug=False):
    def curve(*keys):
        return float(track(keys)(np.clip(t,keys[0][0],keys[-1][0])))
    def ramp(a,b):
        u=np.clip((t-a)/(b-a),0,1)
        return float(u*u*(3-2*u))
    depth=curve((0,0),(6,.01),(13,.18),(23,.70),(32,1),(39,.976),(52,.989),(86,.986),(108,.978),(143,.99))
    lean=curve((0,2),(5,5),(16,28),(27,35),(35,30),(44,27),(68,33),(80,32),(98,26),(115,24),(143,28))
    draw=ramp(38,59)-ramp(101,119)
    spark=ramp(48,70)-ramp(81,100)
    shift=curve((0,.011),(12,-.008),(34,.002),(60,-.01),(86,-.008),(110,.012),(143,.01))
    hips=v([shift,.927-.535*depth,.008+.106*depth+.023*np.sin(depth*np.pi)])
    R={}
    def add(name,parent,world):
        R[name]=Rotation.from_matrix(parent.T@world).as_quat().tolist()
        return world
    pelvis=add('hips',np.eye(3),rot(X,-lean*.43))
    back=pelvis
    p=hips
    twist=curve((0,-6),(19,3),(44,-4),(72,4),(97,1),(120,-7),(143,-5))
    for part,k in [('spine',.68),('chest',.89),('upperChest',1)]:
        p=p+back@offset[part]
        back=add(part,back,rot(Y,k*twist)@rot(Z,-shift*150*k)@rot(X,-lean*k))
    pitch=curve((0,-1),(8,-9),(23,-17),(40,-8),(54,-11),(72,-20),(81,-16),(97,-2),(109,5),(122,9),(143,1))
    turn=curve((0,-12),(19,0),(39,-9),(57,-2),(72,4),(92,-3),(117,-21),(143,-17))
    neck=add('neck',back,rot(Y,(turn+twist)/2)@rot(X,(pitch-lean)/2))
    head=add('head',neck,rot(Y,turn)@rot(X,pitch)@rot(Z,-3+5*spark))
    lip=p+back@offset['neck']+neck@offset['head']+head@v([0,-.003,-.087])
    for side,s in [('left',-1),('right',1)]:
        add(side+'Eye',head,head@rot(X,-6-15*spark+5*ramp(99,114))@rot(Y,4*s*spark))
        a,b,c=[side+n for n in ('UpperLeg','LowerLeg','Foot')]
        hip=hips+pelvis@offset[a]
        foot=v([s*.181,.137,.005+s*.016])
        yaw=rot(Y,-s*(26+11*depth))
        knee=solve(hip,foot,yaw@(-Z),offset[b],offset[c])
        thigh=add(a,pelvis,align(offset[b],s*X,knee-hip,yaw@(s*X)))
        shin=add(b,thigh,align(offset[c],s*X,foot-knee,yaw@(s*X)))
        add(c,shin,rot(Y,-s*31))
        if debug and s==1: print('knee',knee)
    # Pinch line is halfway between index and middle distal joints.
    headGrip=lip+rot(Y,turn)@rot(X,pitch*.45-3)@(-Z)*.028
    ready=ramp(4,31)
    out=ramp(101,119)
    grip=p+v([.179-.081*ready+.065*out,-.261+.319*ready-.018*out,-.164-.206*ready+.016*out])
    grip=(1-draw)*grip+draw*headGrip
    right=rot(Y,-64+19*ready+66*draw-6*out)@rot(X,11-13*draw)@rot(Z,38-68*ready-9*draw)@rot(Y,180)@rot(X,84)
    axis=unit((1-draw)*right@Y+draw*rot(Y,turn)@rot(X,pitch*.45-3)@(-Z))
    filt=grip-.028*axis
    tip=grip+.062*axis
    nozzle=p+v([-.157+.095*ready,-.223+.199*ready-.032*ramp(83,103),-.158-.158*ready])
    nozzle=(1-spark)*nozzle+spark*(tip-.016*Y)+Y*.012*ramp(56,63)*(1-ramp(63,70))
    left=rot(Y,61-13*ready-30*spark)@rot(Z,154+54*ready)@rot(X,180)@rot(X,88)
    for side,s,H,contact,anchor in [('right',1,right,grip,v([.117,-.011,-.017])),('left',-1,left,nozzle,v([-.059,-.023,-.038]))]:
        a,b,c,d=[side+n for n in ('Shoulder','UpperArm','LowerArm','Hand')]
        clavicle=add(a,back,back@rot(Y,s*(8+9*ready))@rot(Z,s*(-6+9*ready)))
        shoulder=p+back@offset[a]+clavicle@offset[b]
        wrist=contact-H@anchor
        D=wrist-shoulder
        pole=v([s*(.08-.138*ready+.104*(draw if s==1 else spark)),D[2],-D[1]])
        elbow=solve(shoulder,wrist,pole,offset[c],offset[d])
        normal=unit(s*np.cross(elbow-shoulder,wrist-elbow))
        upper=add(b,clavicle,align(offset[c],Y,elbow-shoulder,normal))
        fore=add(c,upper,align(offset[d],Y,wrist-elbow,normal+H@Y*.65))
        add(d,fore,H)
        if debug: print(side,shoulder,elbow,wrist,contact)
        fingers=[(10,16,7),(14,18,9),(43,59,25),(53,65,33)] if s==1 else [(62,86,52),(66,86,56),(71,87,56),(73,90,58)]
        for finger,angles in zip(['Index','Middle','Ring','Little'],fingers):
            for joint,angle in zip(['Proximal','Intermediate','Distal'],angles):
                add(side+finger+joint,np.eye(3),rot(Z,-s*angle))
        press=ramp(61,65)-ramp(80,84)
        thumb=[(28,9),(16,18),(0,21)] if s==1 else [(19+10*press,22),(11,19),(5,28+16*press)]
        for joint,(bend,oppose) in zip(['Proximal','Intermediate','Distal'],thumb):
            add(side+'Thumb'+joint,np.eye(3),rot(Z,-s*bend)@rot(Y,-s*oppose))
    return dict(hips=hips.tolist(),rotations=R,filter=filt.tolist(),tip=tip.tolist(),lighter=nozzle.tolist(),
        flame=(ramp(64,66)-ramp(80,82))*(.95+.05*np.sin(t*2.7)),
        ember=curve((0,0),(69,0),(74,.63),(84,.79),(96,1),(103,.76),(116,.35),(143,.21)),
        smoke=curve((0,0),(112,0),(120,.92),(128,.8),(141,0)),
        blink=max(ramp(k-2,k)-ramp(k,k+3) for k in (14,48,79,103,136)),
        pucker=curve((0,0),(53,0),(60,.48),(77,.6),(96,.85),(104,.2),(110,.1),(118,.95),(130,.71),(143,.08)))
if __name__=='__main__':
    frames=[]
    np.set_printoptions(precision=3)
    for t in range(144):
        try: frames.append(pose(t,t in (0,20,34,58,74,96,125)))
        except Exception:
            print(t)
            raise
    for t,frame in enumerate(frames):
        q=frame['rotations']
        assert all(abs(np.linalg.norm(x)-1)<1e-8 for x in q.values())
        def marker(chain,end):
            p=v(frame['hips'])
            r=Rotation.from_quat(q['hips']).as_matrix()
            for name in chain:
                p=p+r@offset[name]
                r=r@Rotation.from_quat(q[name]).as_matrix()
            return p+r@end
        for side,sign in [('right',1),('left',-1)]:
            ankle=marker([side+n for n in ('UpperLeg','LowerLeg','Foot')],v([0,0,0]))
            assert np.linalg.norm(ankle-v([sign*.181,.137,.005+sign*.016]))<1e-7
        lip=marker(['spine','chest','upperChest','neck','head'],v([0,-.003,-.087]))
        if 59<=t<=101: assert np.linalg.norm(lip-frame['filter'])<1e-7
        if 70<=t<=80: assert np.linalg.norm(v(frame['lighter'])+.016*Y-frame['tip'])<1e-7
        assert abs(np.linalg.norm(v(frame['filter'])-frame['tip'])-.09)<1e-7
    (here/'motion.json').write_text(json.dumps(frames,allow_nan=False))
    print("Validated all 144 poses.")
