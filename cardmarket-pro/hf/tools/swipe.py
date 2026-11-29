# Wisch-Bilder: jede alte Zeile direkt im Bild suchen (auch grosse Verschiebung), dort ersetzen, mit Bewegungsunschaerfe
import cv2,numpy as np
from screenpatch import render_patch
G=lambda f:cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(3,3),0).astype(np.float32)
def find_line(ref,frame,box,prev=None,search=70):
    x0,y0,x1,y1=box;T=G(ref)[y0-3:y1+3,x0-3:x1+3];g=G(frame)
    cx,cy=(prev if prev is not None else (0,0))
    X0=int(max(0,x0-3-search+cx));X1=int(min(g.shape[1],x1+3+search+cx));Y0=int(max(0,y0-3-12+cy));Y1=int(min(g.shape[0],y1+3+12+cy))
    best=(-1,0,0)
    for k in (1,5,9,13):     # waagerechte Unschaerfe des Musters ausprobieren
        Tk=cv2.blur(T,(k,1)) if k>1 else T
        if Tk.shape[0]>Y1-Y0 or Tk.shape[1]>X1-X0: continue
        r=cv2.matchTemplate(g[Y0:Y1,X0:X1],Tk,cv2.TM_CCOEFF_NORMED);_,mx,_,ml=cv2.minMaxLoc(r)
        if mx>best[0]: best=(mx,X0+ml[0]-(x0-3),Y0+ml[1]-(y0-3),k)
    return best
def patch_swipe(frames,idx,ref,boxes,thr=0.55):
    out=[f.copy() for f in frames];prevs={}
    rows=[]
    for bi,bx in enumerate(boxes):
        P,M=render_patch(ref,[bx]);D=P-ref.astype(np.float32);last=None
        for j,f in enumerate(frames):
            sc,dx,dy,k=find_line(ref,f,bx['box'],prev=last)
            if sc<thr: rows.append((idx[j],bi,round(sc,2),'-'));continue
            last=(dx,dy);rows.append((idx[j],bi,round(sc,2),(dx,dy,k)))
            A=np.float32([[1,0,dx],[0,1,dy]]);h,w=ref.shape[:2]
            Dw=cv2.warpAffine(D,A,(w,h));Mw=cv2.warpAffine(M,A,(w,h))
            if k>1: Dw=cv2.blur(Dw,(k,1));Mw=cv2.blur(Mw,(k,1))
            Rw=cv2.warpAffine(ref.astype(np.float32),A,(w,h))
            if k>1: Rw=cv2.blur(Rw,(k,1))
            fl=cv2.cvtColor(f,cv2.COLOR_BGR2LAB).astype(np.float32);rl=cv2.cvtColor(np.clip(Rw,0,255).astype(np.uint8),cv2.COLOR_BGR2LAB).astype(np.float32)
            ch=np.abs(fl[:,:,1:]-rl[:,:,1:]).max(2);o=np.clip((cv2.blur(ch,(15,15))-8)/6,0,1);o=cv2.GaussianBlur(cv2.dilate(o,np.ones((5,5))),(7,7),2)
            a=(Mw*(1-o))[:,:,None]
            out[j]=np.clip(out[j].astype(np.float32)+Dw*a,0,255).astype(np.uint8)
    return out,rows
