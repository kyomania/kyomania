import cv2,numpy as np,sys
raw,a,b,ri,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
c=cv2.VideoCapture(raw);F=[]
while True:
    ok,f=c.read()
    if not ok:break
    F.append(f)
G=lambda f:cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
sift=cv2.SIFT_create(4000,contrastThreshold=0.02);R=G(F[ri])
m=np.zeros(R.shape,np.uint8);m[180:222,385:530]=255;m[180:222,300:345]=255   # Aussparung+Symbole, Rand links (ohne Uhr)
kr,dr=sift.detectAndCompute(R,m);bf=cv2.BFMatcher();Ws=[];prev=np.float32([[1,0,0],[0,1,0]])
for i in range(a,b):
    g=G(F[i]);kf,df=sift.detectAndCompute(g,None);A=None
    if df is not None:
        ms=[x for x,y in bf.knnMatch(dr,df,k=2) if x.distance<0.75*y.distance]
        if len(ms)>=6: A,_=cv2.estimateAffinePartial2D(np.float32([kr[x.queryIdx].pt for x in ms]),np.float32([kf[x.trainIdx].pt for x in ms]),method=cv2.RANSAC,ransacReprojThreshold=1.5)
    if A is None: A=prev
    Ws.append(np.vstack([A,[0,0,1]]).astype(np.float32));prev=A
np.save(out,np.stack(Ws))
C=np.array([cv2.perspectiveTransform(np.float32([[[365,201]]]),w).ravel() for w in Ws])
print('Uhr-Mitte Bahn (alle 4):',[(a+i,*C[i].round(1)) for i in range(0,len(C),4)])
print('Zittern max %.2f'%np.linalg.norm(np.diff(C,2,axis=0),axis=1).max())
