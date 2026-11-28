import cv2,numpy as np,sys
a=248;ri=264
c=cv2.VideoCapture('../buy1/raw.mp4');F=[]
while True:
    ok,f=c.read()
    if not ok:break
    F.append(f)
W0=np.load(sys.argv[1])
G=lambda f:cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(3,3),0).astype(np.float32)
R=G(F[ri])
m=np.zeros(R.shape,np.uint8);m[335:400,150:300]=255;m[361:391,176:248]=0
REG=[(150,336,300,361),(150,361,178,398)]  # stable: island+status row ; shield icon column
def resid(Rr,back):
    out=[]
    for x0,y0,x1,y1 in REG:
        A=Rr[y0:y1,x0:x1];B=back[y0:y1,x0:x1];win=cv2.createHanningWindow(A.shape[::-1],cv2.CV_32F)
        (dx,dy),r=cv2.phaseCorrelate(A,B,win);out.append((dx,dy))
    return np.mean(out,0)
crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,400,1e-7)
Ws=[];res=[]
for i,w in enumerate(W0):
    g=G(F[a+i]);H=w.astype(np.float32).copy()
    try: _,H=cv2.findTransformECC(R,g,H,cv2.MOTION_HOMOGRAPHY,crit,m,1)
    except cv2.error: pass
    for it in range(3):   # residual translation correction in ref space
        back=cv2.warpPerspective(g,np.linalg.inv(H),(g.shape[1],g.shape[0]),flags=cv2.INTER_CUBIC)
        d=resid(R,back)
        H=(H@np.float32([[1,0,d[0]],[0,1,d[1]],[0,0,1]])).astype(np.float32)
    back=cv2.warpPerspective(g,np.linalg.inv(H),(g.shape[1],g.shape[0]),flags=cv2.INTER_CUBIC)
    res.append(resid(R,back));Ws.append(H)
res=np.array(res);n=np.linalg.norm(res,axis=1)
print('stable-feature residual max %.2f mean %.2f'%(n.max(),n.mean()))
d2=np.linalg.norm(np.diff(res,2,axis=0),axis=1);print('residual jitter max %.2f mean %.2f'%(d2.max(),d2.mean()))
pts=np.float32([[[210,375]]]);C=np.array([cv2.perspectiveTransform(pts,w).ravel() for w in Ws])
print('header path 2nd-deriv max %.2f'%np.linalg.norm(np.diff(C,2,axis=0),axis=1).max())
np.save(sys.argv[2],np.stack(Ws))
