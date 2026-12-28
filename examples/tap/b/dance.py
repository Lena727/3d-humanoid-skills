"""Brass & Buckles. Eight counts of tap at 120 beats per minute."""
import json
import struct
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import CubicSpline, PchipInterpolator

with open('dancer.vrm','rb') as f:
    f.seek(12)
    size, tag = struct.unpack('<II', f.read(8))
    model = json.loads(f.read(size))
    f.read(8)
    data = f.read()
nodes = model['nodes']
rig = {b['bone']:b['node'] for b in model['extensions']['VRM']['humanoid']['humanBones']}
offset = {b:np.array(nodes[i]['translation']) for b,i in rig.items()}

def positions(primitive):
    acc = model['accessors'][primitive['attributes']['POSITION']]
    view = model['bufferViews'][acc['bufferView']]
    return np.frombuffer(data,'<f4',3*acc['count'],view.get('byteOffset',0)+acc.get('byteOffset',0)).reshape(-1,3)

# Positions use the file's native frame (Y up, -Z forward, metres).
sides = [('right',1),('left',-1)]
X,Y,Z = [lambda a,axis=axis: R.from_euler(axis,a,degrees=True) for axis in 'xyz']
norm = np.linalg.norm

def track(keys, smooth=False):
    arr = np.array(keys,float)
    if smooth:
        return CubicSpline(arr[:,0],arr[:,1:],bc_type='periodic')
    return PchipInterpolator(arr[:,0],arr[:,1:])

# Each foot takes the lead twice. Coordinates describe the projected flat
# footprint, even if the shoe rocks up onto its heel or front edge.
# Local frame, distance from centre, forward travel, gap (cm), pitch, turnout.
home = (9,0,0,0,9)
shuffle = [
    (-10,*home),(-7,10,-1,0,-13,9),(-4,12,-10,7,-31,13),
    (0,15,7,0,-13,15), (4,18,25,8,-2,16),
    (8,13,6,0,-12,11), (11,10,-10,8,-34,9),
    (15,9,0,0,-13,9),(19,*home)]
breaks = [
    [(-10,*home),(-6,10,0,0,-12,9),(-3,16,14,7,-6,16),
     (0,21,23,0,17,21),(1,21,23,0,13,21),(5,17,8,4,-10,17),
     (8,13,-12,0,-24,14),(11,12,-7,4,-21,10),
     (15,9,0,0,-10,9),(18,*home)],
    [(-10,*home),(-7,10,0,0,-14,9),(-4,17,17,10,-4,18),
     (0,23,24,0,16,23),(1,23,24,0,12,23),(5,27,16,5,-7,26),
     (8,26,2,0,-13,23),(11,17,-2,4,-17,16),
     (15,*home),(19,*home)]]
feet = [track(shuffle+[(t+60,*k) for t,*k in seq]+[(110,*home)]) for seq in breaks]
mesh = positions(model['meshes'][1]['primitives'][-1])
soles = []
for side,sign in sides:
    ankle = offset['hips'] + sum(offset[side+b] for b in ('UpperLeg','LowerLeg','Foot'))
    soles.append(mesh[(mesh[:,1]<0.065)&(sign*mesh[:,0]>0)] - ankle)

def foot(i,frame):
    sign = sides[i][1]
    width, forward, gap, pitch, turn = feet[i]((frame-30*i+10)%120-10)
    yaw, roll = Y(-sign*turn), X(pitch)
    sole = soles[i]
    # The contact envelope is sampled from this model's outsole. Keep
    # the shoe rigid and pivot about the edge in contact with the stage.
    pivot = np.array([0,sole[:,1].min(),sole[:,2].min() if pitch<0 else sole[:,2].max()])
    position = np.array([sign*width/100, gap/100-roll.apply(sole)[:,1].min(), .032-forward/100])
    slide = yaw.apply(pivot-roll.apply(pivot))
    position[[0,2]] += slide[[0,2]]
    return position,yaw*roll,yaw

def basis(v,normal):
    y = -v/norm(v)
    z = np.cross(normal,y)
    z /= norm(z)
    return R.from_matrix(np.column_stack((np.cross(y,z),y,z)))

def leg(side,head,target,yaw):
    # Analytic two-link IK. Calibrate the frame to each non-vertical
    # bind vector so that only the hip and ankle take the turnout.
    a,b = offset[side+'LowerLeg'],offset[side+'Foot']
    A,B = norm(a),norm(b)
    v = target-head
    d = norm(v)
    assert abs(A-B)<d<A+B, d
    u = v/d
    axis = np.cross(u,yaw.apply([0,0,-1]))
    axis /= norm(axis)
    along = (A*A-B*B+d*d)/(2*d)
    first = u*along + np.cross(axis,u)*np.sqrt(A*A-along*along)
    return basis(first,axis)*basis(a,[1,0,0]).inv(),basis(v-first,axis)*basis(b,[1,0,0]).inv()

# Lateral load, hip yaw, chest yaw, gaze, lift bias. The second four
# counts open into a fan and gather into a low accent before repeating.
body = track([
 (0,-8,-7,8,-8,0),(6,-8,-8,10,-9,0),(12,-6,-2,2,0,0),
 (18,1,4,-6,7,0),(25,7,6,-9,10,0),(30,8,7,-8,8,0),
 (36,8,8,-10,9,0),(42,6,2,-2,0,0),(48,-1,-4,6,-7,0),
 (55,-7,-7,10,-14,-1),(60,-7,-10,9,-14,-1.7),
 (68,-7,4,-6,3,0),(75,0,1,-1,6,0),(83,7,7,-7,11,0),
 (90,7,10,-9,14,-2.5),(98,6,6,-2,8,0),(105,0,0,0,0,-2),
 (112,-6,-3,5,-4,0),(120,-8,-7,8,-8,0)],True)

# Shoulder sweep, openness, elbow, forearm roll, wrist.
arms = track([
 (0,-18,30,29,23,-7),(6,-23,41,20,34,-12),(13,1,24,57,13,4),
 (19,17,17,69,-7,8),(26,16,21,52,5,0),(30,15,19,59,1,-2),
 (36,22,18,64,3,2),(43,-3,26,43,18,-6),(50,-17,33,23,26,-9),
 (56,-19,42,19,38,-13),(60,-20,51,14,43,-17),
 (67,16,23,67,0,4),(75,5,17,74,-8,6),(81,-6,30,50,21,-4),
 (90,-12,70,19,45,-15),(97,-6,61,15,37,-11),(105,3,20,35,13,3),
 (111,7,19,46,9,4),(120,-18,30,29,23,-7)],True)
other = track([(0,*arms(30)),(6,*arms(36)),(13,*arms(43)),(20,*arms(50)),
               (30,*arms(0)),(36,*arms(6)),(43,*arms(13)),(49,*arms(19)),
               (60,22,21,59,6,-3),(68,-20,42,20,35,-8),(75,-10,24,42,15,-2),
               (82,9,29,54,18,1),(90,13,54,29,34,-11),(98,-8,71,16,43,-16),
               (105,-11,32,28,30,-4),(113,7,22,44,10,1),(120,*arms(30))],True)

def pose(f):
    shift,turn,twist,gaze,bias = body(f)
    beat = 2*np.pi*(f-1.6)/15
    down = np.cos(beat)
    sway = shift/8
    hip = np.array([shift/100,.966-.016*down+bias/100,.059+.010*down])
    pelvis = Y(turn)*Z(-3*sway)*X(-4)
    chest = Y(twist)*Z(-5*sway)*X(-9-3*down+bias)
    head = Y(gaze)*Z(3*sway)*X(-2-3*np.cos(beat-.8))
    rotations = {'hips':pelvis}
    for bone,share in zip(('spine','chest','upperChest'),(.38,.34,.28)):
        rotations[bone] = (pelvis.inv()*chest)**share
    for bone,share in zip(('neck','head'),(.55,.45)):
        rotations[bone] = (chest.inv()*head)**share
    for i,(side,sign) in enumerate(sides):
        target,shoe,yaw = foot(i,f)
        socket = hip+pelvis.apply(offset[side+'UpperLeg'])
        thigh,calf = leg(side,socket,target,yaw)
        rotations[side+'UpperLeg'] = pelvis.inv()*thigh
        rotations[side+'LowerLeg'] = thigh.inv()*calf
        rotations[side+'Foot'] = calf.inv()*shoe
        curve = (arms,other)[i]
        sweep,spread,_,_,_ = curve(f)
        bend,roll = curve((f-1.25)%120)[2:4]
        wrist = curve((f-2.25)%120)[4]
        shrug = (spread-23)*.16+1.6*np.cos(beat-.65)
        rotations[side+'Shoulder'] = Y(sign*sweep*.17)*Z(sign*shrug)
        rotations[side+'UpperArm'] = X(sweep)*Z(-sign*(90-spread+shrug))
        rotations[side+'LowerArm'] = Y(sign*bend)*X(sign*roll)
        rotations[side+'Hand'] = Z(-sign*wrist)*Y(sign*(3+5*np.sin(beat-.8)))
        for j,name in enumerate(('Index','Middle','Ring','Little')):
            curl = (11+4*j)*(1.15-spread/105)
            for part,k in zip(('Proximal','Intermediate','Distal'),(1,1.3,.55)):
                rotations[side+name+part] = Z(-sign*curl*k)
        rotations[side+'ThumbProximal'] = Z(-sign*15)
        rotations[side+'ThumbIntermediate'] = Y(-sign*10)
    return {'hips':hip.tolist(),'rotations':{k:v.as_quat(canonical=True).tolist() for k,v in rotations.items()}}

if __name__ == '__main__':
    frames = [pose(f%120) for f in range(121)]
    assert frames[0]==frames[-1]
    Path(__file__).with_name('motion.json').write_text(json.dumps(frames,separators=(',',':')))
