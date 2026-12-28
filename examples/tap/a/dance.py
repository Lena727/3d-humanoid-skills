"""Eight counts of tap at 120 BPM. Run from the directory containing dancer.vrm."""
import json
import struct
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R

PERIOD = 120
SIDES = ((1, 'right'), (-1, 'left'))


def rig():
    with open('dancer.vrm', 'rb') as f:
        f.seek(12)
        length, tag = struct.unpack('<I4s', f.read(8))
        assert tag == b'JSON'
        model = json.loads(f.read(length))
    bones = model['extensions']['VRM']['humanoid']['humanBones']
    return {b['bone']: np.array(model['nodes'][b['node']]['translation'])
            for b in bones}


def track(keys):
    """Periodic, shape-preserving Hermite curves with no overshoot at strikes."""
    values = np.asarray(keys, float)
    time = values[:, 0]
    return PchipInterpolator(np.r_[time-PERIOD, time, time+PERIOD],
                             np.tile(values[:, 1:], (3, 1)))


# Shoe channels in centimetres and degrees, relative to the flat ankle.
# Frame, lateral distance, forward travel, sole clearance, toe up, turnout.
# Each shuffle brushes past the support foot in both directions, then
# transfers weight in two sounds, ball followed by heel.
shuffle = [
    (0, 12, 6, 0, -17, 12),
    (4, 17, 31, 8, 8, 16),
    (8, 12, 5, 0, -19, 12),
    (12, 11, -16, 8, -34, 8),
    (15, 10, 0, 0, -14, 9),
    (19, 10, 0, 0, 0, 9),
]
dig = [
    (0, 19, 26, 0, 26, 18),
    (2, 19, 26, 0, 26, 18),
    (5, 14, 13, 7, -4, 14),
    (7, 10, 0, 0, -10, 9),
    (10, 10, 0, 0, 0, 9),
]


def shift(keys, offset):
    return [(t+offset, *v) for t, *v in keys]


def flat(t, pitch=0):
    return (t, 10, 0, 0, pitch, 9)


right = track(shuffle + [
    flat(24), flat(29, -9), flat(33), flat(39, -8), flat(43),
    flat(51), (55, 11, -4, 12, -20, 10)
] + shift(dig, 60) + [
    flat(83), (87, 14, -18, 12, -32, 13),
    (90, 21, 1, 0, -17, 22), (94, 31, 27, 16, -3, 24),
    (98, 26, 46, 26, 12, 16), (102, 14, 24, 16, -12, 11),
    flat(105, -15), flat(108), flat(112), (116, 10, -18, 10, -37, 8),
])
left = track([
    flat(0, -8), flat(3), flat(9, -9), flat(13), flat(21),
    (26, 10, -18, 10, -37, 8)
] + shift(shuffle, 30) + [
    flat(54), flat(56, -6), flat(60), flat(68),
    (71, 12, -4, 13, -20, 11),
] + shift(dig, 75) + [
    flat(91), flat(98, -14), flat(105), flat(111, -10), flat(115),
])

# The support leg compresses just after each transfer. Sink deeper for
# the heel digs, then rise onto the ball of the foot for the big kick.
body = track([
    # frame, x, height, forward, pelvic yaw, shoulder yaw, gaze
    (1,-8,94,0, 6,-10,-9), (6,-8,98,1, 8,-11,-10),
    (10,-7,96,0, 0,-3,-5), (13,-5,97,-1, -6,5,0),
    (17,0,93,0, -2,4,4), (23,7,96,1, 3,-4,9),
    (27,8,98,0, 8,-9,12), (31,8,94,0,-6,10,9),
    (36,8,98,1,-8,11,10), (40,7,96,0, 0,3,5),
    (43,5,97,-1,6,-5,0), (47,0,93,0,2,-4,-4),
    (53,-7,96,1,-3,4,-9), (57,-8,97,1,6,-5,-12),
    (61,-6,91.5,1,9,-12,-12), (65,-2,96,1,3,-6,-3),
    (69,4,93,0,-4,3,6), (72,7,97,1,-7,7,9),
    (76,6,91.5,1,-9,12,12), (80,2,96,1,-3,6,3),
    (84,-4,93,0,-2,4,-3), (87,-7,97,-1,-6,7,-10),
    (91,-9,93,0,2,-4,-15), (98,-8,101,0,13,-16,-10),
    (101,-6,99,0,10,-10,-6), (107,0,92,0,0,0,0),
    (111,-3,96,1,-3,4,2), (116,-8,98,0,-8,9,0)
])

# Counter-swing on the shuffles. Open the arms into a broad accent.
# Values describe elevation down from the T pose, swing, elbow and roll.
arms = track([
    (0, 48,-35,26,10,  63,12,69,21),
    (5, 42,-40,24,7,   58,21,75,25),
    (13,67,13,64,28,   50,-31,30,8),
    (19,58,-4,54,24,   54,-14,44,12),
    (23,50,-31,30,8,   67,13,64,28),
    (30,63,12,69,21,   48,-35,26,10),
    (35,58,21,75,25,   42,-40,24,7),
    (43,50,-31,30,8,   67,13,64,28),
    (49,54,-14,44,12,  58,-4,54,24),
    (56,42,-20,38,10,  62,1,70,30),
    (61,24,-33,17,5,   52,22,82,32),
    (68,61,-5,61,24,   61,-5,61,24),
    (76,52,22,82,32,   24,-33,17,5),
    (84,61,10,69,28,   54,-6,52,14),
    (90,49,-17,40,18,  62,6,76,25),
    (98,13,-23,14,9,   -9,14,22,25),
    (101,12,-21,14,8,  -11,9,23,26),
    (108,55,-12,42,18, 43,-2,46,16),
    (113,65,13,65,29,  54,-29,30,12),
])


def axis(label, angle):
    return R.from_euler(label, angle, degrees=True)


def shoe(bones, side, sign, channels):
    x, forward, lift, pitch, turnout = channels
    height = sum(bones[name][1] for name in
                 ('hips', side+'UpperLeg', side+'LowerLeg', side+'Foot'))
    yaw = axis('y', -sign*turnout)
    tilt = axis('x', pitch)
    # Sole extremities measured relative to this model's ankle.
    pivot = np.array([0, -height, -.210 if pitch < 0 else .056])
    ankle = np.array([sign*x/100, height+lift/100, .035-forward/100])
    return ankle + yaw.apply(pivot - tilt.apply(pivot)), yaw*tilt


def unit(v):
    return v / np.linalg.norm(v)


def align(a, b):
    return R.from_quat(np.r_[np.cross(a, b), np.linalg.norm(a)*np.linalg.norm(b)+a@b])


def leg(rot, bones, side, sign, hips, channels):
    upper, lower, foot = (side+n for n in ('UpperLeg', 'LowerLeg', 'Foot'))
    ankle, pose = shoe(bones, side, sign, channels)
    origin = hips + rot['hips'].apply(bones[upper])
    ray = ankle-origin
    a, b, d = map(np.linalg.norm, (bones[lower], bones[foot], ray))
    assert abs(a-b) < d < a+b, (side, d, a+b)
    along = (a*a+d*d-b*b)/(2*d)
    pole = np.array([sign*(.16+channels[4]*.009), 0, -1])
    direction = unit(ray)
    bend = unit(pole-direction*(direction@pole))
    thigh = direction*along + bend*np.sqrt(a*a-along*along)
    yaw = axis('y', -sign*(6+.55*channels[4]))
    thigh_pose = align(yaw.apply(bones[lower]), thigh)*yaw
    shin_pose = align(yaw.apply(bones[foot]), ray-thigh)*yaw
    rot[upper] = rot['hips'].inv()*thigh_pose
    rot[lower] = thigh_pose.inv()*shin_pose
    rot[foot] = shin_pose.inv()*pose


def frame(t, bones):
    x, y, forward, turn, shoulders, gaze = body(t)
    hips = np.array([x,y,-forward])/100
    pulse = np.cos(2*np.pi*(t-2)/15)
    lean = x*.46
    pitch = -6 - 2*pulse + 9*np.exp(-(((t-98+60)%120-60)/5)**2)
    rot = {'hips': axis('y',turn)*axis('z',-.25*x)}
    torso = R.from_euler('YXZ', [shoulders,pitch,lean],degrees=True)
    for name, weight in [('spine',.42),('chest',.36),('upperChest',.22)]:
        rot[name] = (rot['hips'].inv()*torso)**weight
    face = R.from_euler('YXZ', [gaze,1-3*pulse,lean*.6+2*np.sin(t*np.pi/30)],degrees=True)
    rot['neck'] = (torso.inv()*face)**.55
    rot['head'] = (torso.inv()*face)**.45
    for i, (sign, side) in enumerate(SIDES):
        leg(rot,bones,side,sign,hips,(right,left)[i](t))
        down, swing, elbow, roll = arms(t)[4*i:4*i+4]
        rot[side+'Shoulder'] = axis('z',sign*(5-.13*down+1.6*pulse))
        rot[side+'UpperArm'] = R.from_euler('ZYX',[-sign*down,sign*swing,roll], degrees=True)
        rot[side+'LowerArm'] = axis('y',sign*elbow)
        rot[side+'Hand'] = axis('z',-sign*(9+6*np.sin((t-3)*np.pi/15)))
        for j, finger in enumerate(['Index','Middle','Ring','Little']):
            curl = (10+j*3)*(0.35+down/80)
            for joint, factor in [('Proximal',1),('Intermediate',1.25),('Distal',.65)]:
                rot[side+finger+joint] = axis('z',-sign*curl*factor)
        rot[side+'ThumbProximal'] = axis('z',-sign*17)
    return dict(hips=hips.tolist(), rotations={k:v.as_quat().tolist() for k,v in rot.items()})


if __name__ == '__main__':
    bones = rig()
    frames = [frame(t % PERIOD, bones) for t in range(PERIOD+1)]
    assert frames[0] == frames[-1]
    for bone in frames[0]['rotations']:
        q = np.array([f['rotations'][bone] for f in frames])
        assert np.allclose(np.linalg.norm(q,axis=1),1)
        assert np.all(np.sum(q[1:]*q[:-1],axis=1)>0)
    Path(__file__).with_name('motion.json').write_text(json.dumps(frames, allow_nan=False))
