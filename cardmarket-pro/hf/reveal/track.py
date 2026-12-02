import cv2,numpy as np,sys
fn=sys.argv[1];c=cv2.VideoCapture(fn);i=0;Q=[];F=[]
while True:
    ok,f=c.read()
    if not ok:break
    if i>=150:
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);m=(g>int(sys.argv[2])).astype(np.uint8)
        m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
        n,lab,st,cen=cv2.connectedComponentsWithStats(m)
        cand=[(st[k,4],k) for k in range(1,n) if st[k,1]<800 and st[k,4]>12000]
        if not cand: i+=1;continue
        k=max(cand)[1];cnt,_=cv2.findContours((lab==k).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
        cn=max(cnt,key=cv2.contourArea);x,y,w,h=cv2.boundingRect(cn);P=cn.reshape(-1,2).astype(float)
        Q.append([P[np.argmin(((P-np.array(t))**2).sum(1))] for t in [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]]);F.append(i)
    i+=1
Q=np.array(Q);d=np.abs(np.diff(Q,axis=0)).max(axis=(1,2))
print(fn,'Bilder',F[0],F[-1],'letztes Quad',Q[-1].round(0).tolist());print('Sprung',d.round(0).astype(int).tolist())
np.save(fn.replace('.mp4','_Q.npy'),Q);np.save(fn.replace('.mp4','_F.npy'),np.array(F))
