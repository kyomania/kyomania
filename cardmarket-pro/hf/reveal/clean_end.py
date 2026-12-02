import cv2,numpy as np
c=cv2.VideoCapture('c.mp4');W,H=int(c.get(3)),int(c.get(4))
out=cv2.VideoWriter('c_end.avi',cv2.VideoWriter_fourcc(*'FFV1'),25,(W,H));i=0;done=[]
START=150  # nur Schlussszene (Hülle auf dem Podest)
while True:
    ok,f=c.read()
    if not ok:break
    if i>=START:
        hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
        white=((hsv[...,2]>185)&(hsv[...,1]<45)).astype(np.uint8)
        white=cv2.morphologyEx(white,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
        n,lab,st,_=cv2.connectedComponentsWithStats(white)
        cand=[k for k in range(1,n) if st[k,4]>8000 and st[k,1]<900 and 2.3<st[k,2]/max(1,st[k,3])<7.5 and st[k,4]/(st[k,2]*st[k,3])>0.6]
        if cand:
            k=max(cand,key=lambda k:st[k,4]);comp=(lab==k).astype(np.uint8)
            cs,_=cv2.findContours(comp,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
            hull=cv2.convexHull(max(cs,key=cv2.contourArea)).reshape(-1,2).astype(np.float32)
            x,y,w,h=cv2.boundingRect(hull)
            # linker Etikettbereich (dort sitzt das alte Emblem) mit Etikett-Weiss fuellen
            hm=np.zeros((H,W),np.uint8);cv2.fillConvexPoly(hm,hull.astype(np.int32),1);hm=cv2.erode(hm,np.ones((7,7),np.uint8))
            left=np.zeros((H,W),np.uint8);left[:,x:x+int(w*0.30)]=1
            wm=(hm&left).astype(np.float32)
            col=np.median(f[comp>0],axis=0)
            a=cv2.GaussianBlur(wm,(0,0),4)[...,None]
            f=(f*(1-a)+col*a).astype(np.uint8);done.append(i)
    out.write(f);i+=1
out.release();print('bearbeitet',len(done),'Bilder',done[:3],'...',done[-3:])
