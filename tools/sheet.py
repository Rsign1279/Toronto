"""side-by-side sheets: sheet.py renders_dir out.png frame,frame.."""
import sys,cv2,numpy as np
R=[]
for k in sys.argv[3].split(','):
    a=cv2.imread(f'{sys.argv[1]}/t{k}.png'); b=cv2.imread(f'reference/frames/t{k}.png')
    if a is None: continue
    R.append(np.hstack([cv2.resize(b,(640,360),interpolation=cv2.INTER_CUBIC),cv2.resize(a,(640,360),interpolation=cv2.INTER_AREA)]))
cv2.imwrite(sys.argv[2],np.vstack(R))
