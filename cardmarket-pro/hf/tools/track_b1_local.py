import cv2,numpy as np,sys
from scipy.signal import savgol_filter
W0=np.load(sys.argv[1]);a=248;ri=264
c=cv2.VideoCapture('../buy1/raw.mp4');F=[]
while True:
    ok,f=c.read()
    if not ok:break
    F.append(f)
G=lambda f:cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(3,3),0).astype(np.float32)
R=G(F[ri]);m=np.zeros(R.shape,np.uint8)
m[335:400,150:300]=255; m[361:391,176:248]=0   # header bar, text excluded
crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,300,1e-6)
Ws=[]
for i,w in enumerate(W0):
    H=w.astype(np.float32).copy()
    try: _,H=cv2.findTransformECC(R,G(F[a+i]),H,cv2.MOTION_HOMOGRAPHY,crit,m,1)
    except cv2.error: pass
    Ws.append(H)
# smooth box-corner trajectories (Savitzky-Golay keeps real motion, removes noise)
pts=np.float32([[170,355],[260,355],[260,395],[170,395]]).reshape(-1,1,2)
C=np.stack([cv2.perspectiveTransform(pts,w).reshape(-1) for w in Ws])
Cs=savgol_filter(C,int(sys.argv[3]),2,axis=0)
Wsm=np.stack([cv2.getPerspectiveTransform(pts.reshape(4,2),s.reshape(4,2).astype(np.float32)) for s in Cs])
np.save(sys.argv[2],Wsm)
