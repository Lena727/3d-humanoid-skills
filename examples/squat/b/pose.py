from pathlib import Path
import numpy as np, json, struct
from scipy.spatial.transform import Rotation as R
with open('actor.vrm','rb') as f:
    f.seek(12)
    length, fmt=struct.unpack('<II',f.read(8))
    doc=json.loads(f.read(length))
nodes=doc['nodes']
index={b['bone']:b['node'] for b in doc['extensions']['VRM']['humanoid']['humanBones']}
V=np.array
norm=np.linalg.norm
def unit(a):return a/norm(a)
def rotate(axis,d):return R.from_euler(axis,d,degrees=True)
def X(d):return rotate('x',d)
def Y(d):return rotate('y',d)
def Z(d):return rotate('z',d)
def cross(a,b):return np.cross(a,b)
def frame(a,b):
    e=unit(a); n=unit(cross(a,b))
    return R.from_matrix(np.stack([e,cross(n,e),n],1))
def arc(a,b):
    n=cross(a,b)
    return R.from_quat([*n,norm(a)*norm(b)+a@b])
def solve(a,b,destination,pole):
    u=unit(destination)
    projection=(a@a-b@b+destination@destination)/(2*norm(destination))
    assert a@a>projection**2, norm(destination)
    return projection*u+np.sqrt(a@a-projection**2)*unit(pole-u*(pole@u))
def blend(a,b,t):return (1-t)*a+t*b
def ease(t,a,b):
    v=np.clip((t-a)/(b-a),0,1)
    return v*v*(3-2*v)
offset={k:V(nodes[i]['translation']) for k,i in index.items()}
front=V([0,0,-1])
up=V([0,1,0])
out=[]
stats={}
def check(k,n):stats.setdefault(k,[]).append(n)
def pose(f):
    def E(a,b):return ease(f,a,b)
    def pulse(a,b,c,d):return E(a,b)-E(c,d)
    down=E(5,36)+.019*pulse(28,36,36,44)
    lean=E(1,30)+.11*pulse(16,31,31,47)
    focus=pulse(41,63,79,98)
    inhale=pulse(76,99,110,137)
    smoke=pulse(115,121,135,143)
    take=E(29,55)
    release=E(98,119)
    raise_l=pulse(48,68,79,101)
    flame=pulse(68,70,77,79)
    ember=E(71,77)*(.26+.74*pulse(71,85,99,112))
    blink=max(pulse(t,t+2,t+2,t+6) for t in (8,39,76,108,137))
    pucker=.65*pulse(50,56,99,105)+.9*pulse(111,118,134,143)
    P={};W={};Q={}
    def setbone(k,p,r,world=False):
        if p:
            P[k]=P[p]+W[p].apply(offset[k])
            if world:r=W[p].inv()*r
            W[k]=W[p]*r
        else:W[k]=r
        Q[k]=r.as_quat().tolist()
        return k
    sway=.011*np.sin(.048*f)
    P['hips']=V([sway,.925-.529*down+.004*inhale,.010+.118*lean+.011*down])
    p=setbone('hips',None,X(-11*lean))
    for side,s in [('left',-1),('right',1)]:
        a,b,c=[side+i for i in ('UpperLeg','LowerLeg','Foot')]
        dest=V([s*.228,.13727,.022+s*.017])
        h=P[p]+W[p].apply(offset[a])
        d=dest-h
        pole=Y(-s*49).apply(front)
        v=solve(offset[b],offset[c],d,pole)
        w=d-v
        setbone(a,p,frame(v,-w)*frame(offset[b],front).inv(),True)
        setbone(b,a,frame(w,v)*frame(offset[c],front).inv(),True)
        setbone(c,b,Y(-s*40),True)
        check('ankle_error',norm(P[c]-dest))
        check('knee_bend',np.degrees(np.arccos(unit(v)@unit(w))))
        check('ankle_bend',np.degrees((W[c].inv()*W[b]).magnitude()))
    for name,k in [('spine',.36),('chest',.36),('upperChest',.28)]:
        p=setbone(name,p,Y((-3+5*focus)*k)*X(k*(-20*lean-5*focus+3*inhale+np.sin(.12*f)))*Z(k*(-3*release+1.5*down)))
    yaw=-9+16*focus+20*release
    pitch=-3-6*pulse(0,14,30,44)-11*focus+9*release-4*E(124,143)
    head=Y(yaw)*X(pitch)*Z(-4*focus+4*release)
    neck=setbone('neck',p,R.from_rotvec(.47*(W[p].inv()*head).as_rotvec()))
    setbone('head',neck,head,True)
    lip=P['head']+head.apply([0,-.003,-.087])
    for side,s in [('left',-1),('right',1)]:
        setbone(side+'Eye','head',Y(4*s*focus-6*release)*X(-16*focus-7*pulse(1,4,34,41)))
    def arm(side,s,target,hand,amount):
        clav,a,b,c=[side+i for i in ('Shoulder','UpperArm','LowerArm','Hand')]
        setbone(clav,p,Y(s*(7+4*amount))*Z(s*(4*inhale-2)))
        h=P[clav]+W[clav].apply(offset[a])
        d=target-h
        pole=V([s*(.55-.075*down),-1,.24-.85*down])
        v=solve(offset[b],offset[c],d,pole)
        w=d-v
        setbone(a,clav,frame(v,w)*frame(offset[b],front).inv(),True)
        lower=arc(hand.apply(offset[c]),w)*hand
        setbone(b,a,lower,True)
        setbone(c,b,hand,True)
        check('wrist_error',norm(P[c]-target))
        check(side+' flex',np.degrees(np.arccos(unit(v)@unit(w))))
        check(side+' wrist',np.degrees((lower.inv()*hand).magnitude()))
        check(side+' forearm',np.degrees((W[a].inv()*lower).magnitude()))
        knee=P[side+'LowerLeg']
        check(side+' knee_elbow',norm(P[b]-knee))
    # Cigarette axis through the index/middle web, directed from palm toward dorsum.
    r_hand=Y(11+4*focus-26*release-40*(1-take))*X(-8-8*focus+5*release-12*(1-take))*Z(140-29*release-26*(1-take))*X(-90)
    axis=r_hand.apply(up)
    grip=V([.106,-.003,-.0175])
    start=P['upperChest']+V([.218,.01+.083*lean,-.234-.045*lean])
    finish=P['upperChest']+V([.293,.119,-.265])
    wrist=blend(blend(start,lip+.027*axis-r_hand.apply(grip),take),finish,release)
    wrist+=V([.036,0,-.079])*(np.sin(np.pi*take)+np.sin(np.pi*release))
    arm('right',1,wrist,r_hand,take-release)
    base=P['rightHand']+r_hand.apply(grip)-.027*axis
    tip=base+.09*axis
    if 55<=f<=98:check('lip_error',norm(base-lip))
    # Vertical lighter.
    l_hand=frame([-0.5,0,.866],[-.866,0,-.5])*Z(12*raise_l)*Y(-16-8*raise_l)
    nozzle_local=V([-.054,-.020,0])+l_hand.inv().apply(up*.038)
    rest=P['upperChest']+V([-.197+.063*down,-.047+.132*lean,-.228-.051*lean])
    rest=blend(rest,P['upperChest']+V([-.108,.018,-.300]),E(81,105))
    wrist=blend(rest,tip-.017*up-l_hand.apply(nozzle_local),raise_l)
    wrist+=V([0,0,-.049])*np.sin(np.pi*raise_l)
    arm('left',-1,wrist,l_hand,raise_l)
    lighter=P['leftHand']+l_hand.apply(nozzle_local)
    if flame:check('flame_error',norm(lighter+.017*up-tip))
    for side,s,curls in [('right',1,[(11,9,6),(13,8,7),(30,40,25),(43,46,22)]),('left',-1,[(69,76,42),(72,79,44),(73,78,43),(77,75,46)])]:
        for digit,angles in zip(('Index','Middle','Ring','Little'),curls):
            last=side+'Hand'
            for part,angle in zip(('Proximal','Intermediate','Distal'),angles):
                last=setbone(side+digit+part,last,Z(-s*angle))
        last=side+'Hand'
        for part,r in zip(('Proximal','Intermediate','Distal'),([Z(-10)*X(-23)*Y(-28),Y(-51),Y(-19)] if s==1 else [X(-32)*Y(-9),Z(8)*Y(101+6*pulse(66,69,79,85)),Y(17)])):
            last=setbone(side+'Thumb'+part,last,r)
    fingers=[i for i in P if i.endswith(("Intermediate","Distal"))]
    check("interhands",min(norm(P[i]-P[j]) for i in fingers if i.startswith("left") for j in fingers if j.startswith("right")))
    check("flame_gap",min(norm(P[i]-tip) for i in fingers))
    check("tip_to_lips",norm(tip-lip))
    check("pad_to_lips",min(norm(P[i]-lip) for i in fingers))
    check("lighter_to_filter",norm(lighter-base))
    check("shaft_length",norm(base-tip))
    check("hip_height",P["hips"][1])
    out.append(dict(hips=P['hips'].tolist(),rotations=Q,filter=base.tolist(),tip=tip.tolist(),lighter=lighter.tolist(),flame=flame,ember=ember,smoke=smoke,blink=blink,pucker=pucker))
for f in range(144):pose(f)
for k,x in stats.items():print(k,min(x),max(x),np.argmax(x))
for k in out[0]['rotations']:
    r=R.from_quat([o['rotations'][k] for o in out])
    delta=np.degrees((r[:-1].inv()*r[1:]).magnitude())
    check("peak_step",max(delta))
Path(__file__).with_name('motion.json').write_text(json.dumps(out,allow_nan=False))
cache=json.loads(Path(__file__).with_name('motion.json').read_text())
assert len(cache)==144
assert max(stats['peak_step'])<10
assert all(abs(norm(q)-1)<1e-10 for sample in cache for q in sample['rotations'].values())
assert all(max(stats[k])<1e-8 for k in ['ankle_error','wrist_error','lip_error','flame_error'])
print("Peak angular step in degrees",max(stats['peak_step']))
