# Kartenrueckseite: Karte als Viereck finden, altes Emblem entfernen, echtes Emblem perspektivisch einsetzen
import cv2,numpy as np
EMB=cv2.imread('/home/user/kyomania/cardmarket-pro/assets/icon-c-clean.png',cv2.IMREAD_UNCHANGED)
CW,CH=600,840   # kanonische Karte
def card_mask(f):
    hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
    m=((hsv[...,0]>=78)&(hsv[...,0]<=105)&(hsv[...,1]>=70)&(hsv[...,2]>=25)&(hsv[...,2]<=150)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
    n,l,st,_=cv2.connectedComponentsWithStats(m)
    if n<2: return None
    k=1+np.argmax(st[1:,cv2.CC_STAT_AREA]);return (l==k).astype(np.uint8)
def lines_fit(pts):
    vx,vy,x0,y0=cv2.fitLine(pts.astype(np.float32),cv2.DIST_HUBER,0,0.01,0.01).ravel();return np.array([vx,vy]),np.array([x0,y0])
def isect(l1,l2):
    (d1,p1),(d2,p2)=l1,l2;A=np.array([d1,-d2]).T
    t=np.linalg.solve(A,p2-p1);return p1+t[0]*d1
def quad(m):
    cnt,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=max(cnt,key=cv2.contourArea).reshape(-1,2).astype(float)
    hull=cv2.convexHull(c.astype(np.float32)).reshape(-1,2)
    x,y,w,h=cv2.boundingRect(c.astype(np.int32))
    if w<20 or h<40: return None
    # Kanten: Punkte nahe der jeweiligen Seite (ohne Ecken), oben/links/rechts aus Kontur, unten aus Huelle (Finger)
    top=c[(c[:,1]<y+0.12*h)&(c[:,0]>x+0.15*w)&(c[:,0]<x+0.85*w)]
    left=c[(c[:,0]<x+0.12*w)&(c[:,1]>y+0.15*h)&(c[:,1]<y+0.7*h)]
    right=c[(c[:,0]>x+0.88*w)&(c[:,1]>y+0.15*h)&(c[:,1]<y+0.7*h)]
    bot=hull[hull[:,1]>y+0.9*h]
    if min(len(top),len(left),len(right))<8: return None
    T,Lf,R=lines_fit(top),lines_fit(left),lines_fit(right)
    if len(bot)>=2: B=lines_fit(bot)
    else: B=(T[0],np.array([x,y+h],float))
    return np.float32([isect(T,Lf),isect(T,R),isect(B,R),isect(B,Lf)])
def emblem_canvas():
    e=EMB;h,w=e.shape[:2];sc=0.46*CW/w
    e=cv2.resize(e,(int(w*sc),int(h*sc)),interpolation=cv2.INTER_AREA)
    C=np.zeros((CH,CW,4),np.uint8);cy=int(0.47*CH);cx=CW//2
    y0,x0=cy-e.shape[0]//2,cx-e.shape[1]//2;C[y0:y0+e.shape[0],x0:x0+e.shape[1]]=e
    return C
CANV=emblem_canvas()
def process(f,prevq=None):
    m=card_mask(f)
    if m is None: return f,prevq,None
    q=quad(m)
    if q is None: return f,prevq,None
    if prevq is not None and np.abs(q-prevq).max()<1.2: q=0.5*q+0.5*prevq
    H=cv2.getPerspectiveTransform(np.float32([[0,0],[CW,0],[CW,CH],[0,CH]]),q)
    h,w=f.shape[:2]
    # altes Emblem: helle Pixel innerhalb der Karte (mittlerer Bereich)
    inner=cv2.warpPerspective(np.pad(np.ones((CH-200,CW-160),np.uint8),((100,100),(80,80))),H,(w,h))
    hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
    old=((hsv[...,2]>110)&(inner>0)).astype(np.uint8)
    old=cv2.dilate(old,np.ones((9,9),np.uint8))
    out=cv2.inpaint(f,old,7,cv2.INPAINT_TELEA) if old.any() else f.copy()
    # Kartenfarbe glatt nachziehen (Inpaint-Spuren)
    cardpix=f[(m>0)&(old==0)]
    E=cv2.warpPerspective(CANV,H,(w,h),flags=cv2.INTER_LINEAR)
    a=cv2.GaussianBlur(E[...,3].astype(np.float32)/255,(0,0),0.7)[...,None]
    col=cv2.GaussianBlur(E[...,:3].astype(np.float32),(0,0),0.7)
    # Licht der Karte uebernehmen
    L=cv2.GaussianBlur(cv2.cvtColor(out,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),25)
    ref=np.median(cardpix.mean(1)) if len(cardpix) else 60
    shade=np.clip(L/max(ref,1),0.75,1.15)[...,None]
    col=np.clip(col*shade*0.93,0,255)
    # Finger vor dem Emblem behalten
    lab=cv2.cvtColor(f,cv2.COLOR_BGR2LAB).astype(np.int16)
    skin=cv2.GaussianBlur(((lab[...,1]>136)&(lab[...,0]>60)).astype(np.float32),(0,0),2)[...,None]
    a=a*(1-skin)
    res=out.astype(np.float32)*(1-a)+col*a
    return np.clip(res,0,255).astype(np.uint8),q,old
