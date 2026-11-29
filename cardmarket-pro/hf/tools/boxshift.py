import cv2,numpy as np,sys
a,b,ri=291,332,300
c=cv2.VideoCapture('../seller/raw.mp4');F=[]
while True:
    ok,f=c.read()
    if not ok:break
    F.append(f)
W=np.load(sys.argv[1])
G=lambda f:cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(3,3),0).astype(np.float32)
R=G(F[ri])
B={'h':(314,433,372,449),'sub':(311,460,400,477),'pl':(308,489,346,503),'pv':(305,506,361,523),'ship':(301,554,392,572),'i1':(303,621,339,634),'i2':(377,625,401,639),'btn':(352,727,438,751)}
out={}
for k,(x0,y0,x1,y1) in B.items():
    x0-=8;y0-=6;x1+=8;y1+=6;res=[];occ=[]
    for i,w in enumerate(W):
        g=G(F[a+i]);back=cv2.warpPerspective(g,np.linalg.inv(w),(g.shape[1],g.shape[0]),flags=cv2.INTER_CUBIC)
        A=R[y0:y1,x0:x1];Bk=back[y0:y1,x0:x1];win=cv2.createHanningWindow(A.shape[::-1],cv2.CV_32F)
        (dx,dy),resp=cv2.phaseCorrelate(A,Bk,win);o=np.abs(A-Bk).mean()>18
        res.append((dx,dy) if not o else (np.nan,np.nan))
    res=np.array(res);out[k]=res
    ok=~np.isnan(res[:,0]);n=np.linalg.norm(res[ok],axis=1);d2=np.linalg.norm(np.diff(res,2,axis=0),axis=1);d2=d2[~np.isnan(d2)]
    print(k,'(%d sichtbar) Zeile vs. Tracking: Versatz max %.2f mittel %.2f | Zittern max %.2f mittel %.2f'%(ok.sum(),n.max(),n.mean(),d2.max(),d2.mean()))
np.save(sys.argv[2],out,allow_pickle=True)
