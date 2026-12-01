from pathlib import Path
import cv2
import numpy as np
from PIL import Image

root=Path(__file__).resolve().parents[1]
src=root/'artwork/charlestech-smart-key-fob.webp'
im=np.array(Image.open(src).convert('RGB'))
h,w=im.shape[:2]
# GrabCut uses a central foreground region and background margins.
mask=np.full((h,w),cv2.GC_PR_BGD,np.uint8)
mask[:max(1,int(h*.012)),:]=cv2.GC_BGD
mask[-max(1,int(h*.012)):,:]=cv2.GC_BGD
mask[:,:max(1,int(w*.08))]=cv2.GC_BGD
mask[:,-max(1,int(w*.08)):]=cv2.GC_BGD
# The dark touchscreen is definite foreground; chrome edges remain probable.
mask[int(h*.37):int(h*.77),int(w*.34):int(w*.65)]=cv2.GC_FGD
bg=np.zeros((1,65),np.float64)
fg=np.zeros((1,65),np.float64)
cv2.grabCut(cv2.cvtColor(im,cv2.COLOR_RGB2BGR),mask,None,bg,fg,6,cv2.GC_INIT_WITH_MASK)
alpha=np.where((mask==cv2.GC_FGD)|(mask==cv2.GC_PR_FGD),255,0).astype(np.uint8)
n,labels,stats,_=cv2.connectedComponentsWithStats(alpha)
if n<2: raise RuntimeError('No foreground found')
alpha=np.where(labels==1+np.argmax(stats[1:,cv2.CC_STAT_AREA]),255,0).astype(np.uint8)
# Fill enclosed gaps to preserve the reflective metal and display.
contours,_=cv2.findContours(alpha,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
cv2.drawContours(alpha,contours,-1,255,cv2.FILLED)
coverage=np.count_nonzero(alpha)/alpha.size
if not .15<coverage<.75: raise RuntimeError(f'Unexpected foreground coverage {coverage}')
alpha=cv2.GaussianBlur(alpha,(3,3),.6)
out=Image.fromarray(np.dstack([im,alpha]))
out.save(root/'artwork/charlestech-smart-key-fob-transparent.webp',quality=92,method=6)
print(f'Transparent image generated, foreground coverage {coverage:.2%}')
