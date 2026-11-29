import cv2,numpy as np,sys
a=291;ri=300
c=cv2.VideoCapture('../seller/raw.mp4');F=[]
while True:
    ok,f=c.read()
    if not ok:break
    F.append(f)
W0=np.load(sys.argv[1])
G=lambda f:cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(3,3),0).astype(np.float32)
R=G(F[ri])
m=np.zeros(R.shape,np.uint8);m[262:545,300:560]=255
for (x0,y0,x1,y1) in [(301,430,405,480),(300,486,365,526)]: m[y0:y1,x0:x1]=0   # Textzeilen raus
COR=[(330,270,440,415),(480,500,540,540)]   # linke Karte, Schalter
def resid(back):
    o=[]
    for x0,y0,x1,y1 in COR:
        A=R[y0:y1,x0:x1];B=back[y0:y1,x0:x1];win=cv2.createHanningWindow(A.shape[::-1],cv2.CV_32F)
        o.append(cv2.phaseCorrelate(A,B,win)[0])
    return np.mean(o,0)
crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,400,1e-7);Ws=[]
for i,w in enumerate(W0):
    g=G(F[a+i]);H=w.astype(np.float32).copy()
    try: _,H=cv2.findTransformECC(R,g,H,cv2.MOTION_HOMOGRAPHY,crit,m,1)
    except cv2.error: pass
    for it in range(3):
        back=cv2.warpPerspective(g,np.linalg.inv(H),(g.shape[1],g.shape[0]),flags=cv2.INTER_CUBIC)
        d=resid(back);H=(H@np.float32([[1,0,d[0]],[0,1,d[1]],[0,0,1]])).astype(np.float32)
    Ws.append(H)
Ws=np.stack(Ws);np.save(sys.argv[2],Ws)
pts=np.float32([[300,430],[440,430],[440,760],[300,760]]).reshape(-1,1,2)
C=np.stack([cv2.perspectiveTransform(pts,w).reshape(-1) for w in Ws]);Cs=C.copy()
for i in range(1,len(C)-1): Cs[i]=C[i-1]/8+C[i]*6/8+C[i+1]/8
np.save(sys.argv[2].replace('.npy','_161.npy'),np.stack([cv2.getPerspectiveTransform(pts.reshape(4,2),s.reshape(4,2).astype(np.float32)) for s in Cs]))
