"""Measure the animation targets before visual effects or rendering."""
from render import globals_for,bones
import numpy as np
from pathlib import Path
import json

for folder in ('a','b'):
    frames=json.loads(Path(folder,'motion.json').read_text())
    assert len(frames)==144
    assert all(abs(np.linalg.norm(q)-1)<1e-5 for frame in frames for q in frame['rotations'].values())
    m=np.stack([globals_for(f) for f in frames])
    assert np.isfinite(m).all()
    def points(k):
        return np.array([f[k] for f in frames])
    tip,base,nozzle=map(points,['tip','filter','lighter'])
    assert np.allclose(np.linalg.norm(tip-base,axis=1),.09,atol=.00001)
    head=m[:,bones['head']]
    lip=head[:,:3,3]+head[:,:3,:3]@np.array([0,-.003,-.087])
    gap=np.linalg.norm(lip-base,axis=1)
    contact=np.where(gap<.001)[0]
    print(folder,'lip marker within 1 mm',contact.min(),contact.max(),len(contact),'frames')
    fire=points('flame')>.9
    d=(tip-nozzle)[fire]
    print('flame frames',np.flatnonzero(fire)[[0,-1]],'vertical gap mm',d[:,1].min()*1000,d[:,1].max()*1000,'horizontal distance mm',1000*np.max(np.linalg.norm(d[:,[0,2]],axis=1)))
    for side in ['left','right']:
        foot=m[:,bones[side+'Foot'],:3,3]
        print(side,'ankle drift mm',1000*np.linalg.norm(foot-foot[0],axis=1).max())
    print('hips y',points('hips')[:,1].min())
    # Right hand in this T pose has the back facing up.
    # Measure grip orientation relative to the head during the lip contact.
    back=m[contact,bones['rightHand'],:3,1]
    forward=-head[contact,:3,2]
    cosine=np.sum(back*forward,axis=1)
    print('median dorsal alignment',np.median(cosine))
