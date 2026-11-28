import cv2,numpy as np,sys
W=np.load(sys.argv[1]);a=248;ri=264
c=cv2.VideoCapture('../buy1/raw.mp4');F=[]
while True:
    ok,f=c.read()
    if not ok:break
    F.append(f)
ref=cv2.cvtColor(F[ri],cv2.COLOR_BGR2GRAY).astype(np.float32)
x0,y0,x1,y1=160,350,260,395   # header bar incl. old text + shield icon
res=[];ctr=[]
for i,w in enumerate(W):
    f=cv2.cvtColor(F[a+i],cv2.COLOR_BGR2GRAY).astype(np.float32)
    # bring frame back into ref coords with W^-1; residual shift = misregistration
    back=cv2.warpPerspective(f,np.linalg.inv(w),(f.shape[1],f.shape[0]))
    A=ref[y0:y1,x0:x1];B=back[y0:y1,x0:x1]
    win=cv2.createHanningWindow(A.shape[::-1],cv2.CV_32F)
    (dx,dy),_=cv2.phaseCorrelate(A,B,win)
    res.append((dx,dy));ctr.append(cv2.perspectiveTransform(np.float32([[[210,375]]]),w).ravel())
res=np.array(res);ctr=np.array(ctr)
print('residual |err| max %.2f mean %.2f'%(np.linalg.norm(res,axis=1).max(),np.linalg.norm(res,axis=1).mean()))
d2=np.linalg.norm(np.diff(res,2,axis=0),axis=1);print('residual jitter (2nd deriv) max %.2f mean %.2f'%(d2.max(),d2.mean()))
v=np.linalg.norm(np.diff(ctr,axis=0),axis=1);print('phone speed px/frame max %.1f'%v.max())
for i in range(len(res)): 
    if np.linalg.norm(res[i])>0.8: print(a+i,res[i].round(2))
