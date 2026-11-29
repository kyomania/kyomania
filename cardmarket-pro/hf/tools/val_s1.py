import cv2,numpy as np,sys
a=291;ri=300
c=cv2.VideoCapture('../seller/raw.mp4');F=[]
while True:
    ok,f=c.read()
    if not ok:break
    F.append(f)
G=lambda f:cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(3,3),0).astype(np.float32)
R=G(F[ri])
VAL={'Foto-Symbol unten links':(296,588,338,642),'Button-Kante links':(268,700,330,772),'Karte rechts':(445,270,550,415)}
for name in sys.argv[1:]:
    W=np.load(name);out={}
    for k,(x0,y0,x1,y1) in VAL.items():
        res=[]
        for i,w in enumerate(W):
            g=G(F[a+i]);back=cv2.warpPerspective(g,np.linalg.inv(w),(g.shape[1],g.shape[0]),flags=cv2.INTER_CUBIC)
            A=R[y0:y1,x0:x1];B=back[y0:y1,x0:x1];win=cv2.createHanningWindow(A.shape[::-1],cv2.CV_32F)
            res.append(cv2.phaseCorrelate(A,B,win)[0])
        res=np.array(res);n=np.linalg.norm(res,axis=1);d2=np.linalg.norm(np.diff(res,2,axis=0),axis=1)
        out[k]='Versatz max %.2f mittel %.2f | Zittern max %.2f mittel %.2f'%(n.max(),n.mean(),d2.max(),d2.mean())
    print(name.split('/')[-1]);[print('  ',k,v) for k,v in out.items()]
