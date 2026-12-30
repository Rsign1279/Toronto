"""Clay EXR -> PNG with a fixed neutral exposure."""
import json,glob,importlib.util,cv2,os,numpy as np
sp=importlib.util.spec_from_file_location('g','pipeline/30_grade.py'); g=importlib.util.module_from_spec(sp); sp.loader.exec_module(g); C=json.load(open('pipeline/cams.json'))
for p in glob.glob('renders/raw/clay/*.exr'):
    k=os.path.basename(p)[1:-4]; c=dict(C[k]); R,Z=g.read(p); a=R[...,3]>.5; m=np.median(R[a][:,:3].max(1)); c['grade']={'ev':float(np.log2(.22/m)),'vis':40000}; cv2.imwrite(p[:-3]+'png',cv2.bilateralFilter(g.grade(R,Z,c)[...,::-1].copy(),5,25,2))
