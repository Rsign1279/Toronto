"""usage: grid.py frame renderdir out.png  frame over render, x5, with a pixel grid"""
import cv2,sys,numpy as np
o=[]
for p in(f'reference/frames/t{sys.argv[1]}.png',f'{sys.argv[2]}/t{sys.argv[1]}.png'):
    c=cv2.resize(cv2.resize(cv2.imread(p),(960,540),interpolation=cv2.INTER_CUBIC),(1280,720),interpolation=cv2.INTER_CUBIC)
    for i in range(0,320,20): cv2.putText(c,str(i),(i*4,12),0,.4,(0,0,255),1); cv2.line(c,(i*4,14),(i*4,720),(0,0,255) if i%100==0 else (90,90,200),1)
    for j in range(20,180,20): cv2.putText(c,str(j),(0,j*4+4),0,.4,(255,0,0),1)
    o.append(c)
cv2.imwrite(sys.argv[3],np.vstack(o))
