import cv2,numpy as np,sys
raw,a,b,ri,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
c=cv2.VideoCapture(raw);F=[]
while True:
    ok,f=c.read()
    if not ok:break
    F.append(f)
G=lambda f:cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(3,3),0).astype(np.float32)
x0,y0,x1,y1=344,190,388,212;T=G(F[ri])[y0:y1,x0:x1]
pos=[];sc=[]
for i in range(a,b):
    g=G(F[i]);r=cv2.matchTemplate(g[150:260,250:480],T,cv2.TM_CCOEFF_NORMED);_,mx,_,ml=cv2.minMaxLoc(r)
    px,py=ml
    # Subpixel per Parabel
    if 0<px<r.shape[1]-1: px=px+0.5*(r[py,px-1]-r[py,px+1])/(r[py,px-1]-2*r[py,px]+r[py,px+1])
    if 0<py<r.shape[0]-1: py=py+0.5*(r[py-1,ml[0]]-r[py+1,ml[0]])/(r[py-1,ml[0]]-2*r[py,ml[0]]+r[py+1,ml[0]])
    pos.append((250+px-x0,150+py-y0));sc.append(mx)
pos=np.array(pos);sc=np.array(sc)
print('Treffergüte min %.2f'%sc.min(),' schwach:',[a+i for i in np.where(sc<0.6)[0]])
d2=np.linalg.norm(np.diff(pos,2,axis=0),axis=1);print('Bahn-Zittern max %.2f mittel %.2f'%(d2.max(),d2.mean()))
np.save(out,np.c_[pos,sc])
