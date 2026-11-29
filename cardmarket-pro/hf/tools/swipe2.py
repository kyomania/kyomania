# Wisch-Bilder 283-290 aus sauberen Platten nachbauen (alter Bildschirm aus 270-282, neuer aus 291-331), Hand aus dem Original
import cv2,numpy as np
def skin(f):
    lab=cv2.cvtColor(f,cv2.COLOR_BGR2LAB).astype(np.float32)
    m=((lab[...,1]>131)|(lab[...,2]>132)|((lab[...,0]<120)&(lab[...,1]>130))).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((7,7),np.uint8));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    m[:500]=0;m[:,:285]=0          # Hand nur unten rechts (Kartenbilder sind auch roetlich)
    return cv2.dilate(m,np.ones((7,7),np.uint8))>0
def clean_plate(F,target,srcs,Wmap):
    h,w=F[target].shape[:2];acc=[];Wt=Wmap[target]
    for s in srcs:
        H=(Wt@np.linalg.inv(Wmap[s])).astype(np.float32)
        img=cv2.warpPerspective(F[s],H,(w,h),flags=cv2.INTER_LINEAR).astype(np.float32)
        sk=cv2.warpPerspective(skin(F[s]).astype(np.uint8),H,(w,h))>0
        img[sk]=np.nan;acc.append(img)
    st=np.stack(acc);med=np.nanmedian(st,0)
    hole=np.isnan(med);med[hole]=F[target].astype(np.float32)[hole]
    return med
def screen_mask(f,y_top):
    lab=cv2.cvtColor(f,cv2.COLOR_BGR2LAB).astype(np.float32)
    ui=((lab[...,0]>180)&(np.abs(lab[...,1]-128)<10)).astype(np.uint8)
    ui[:,:270]=0;ui[:,600:]=0;ui[:y_top]=0;ui[820:]=0
    n,lbl,st,_=cv2.connectedComponentsWithStats(ui);k=1+np.argmax(st[1:,cv2.CC_STAT_AREA])
    m=(lbl==k).astype(np.uint8);cnt,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    hull=cv2.convexHull(max(cnt,key=cv2.contourArea));out=np.zeros_like(m);cv2.fillPoly(out,[hull],1)
    return out.astype(np.float32)
def build(F,O,plate_old,mask_old,plate_new,mask_new,frames,o_off,n_off,o_dy,n_dy,phone,y_status):
    out={}
    prev_o=None;prev_n=None
    for i in frames:
        f=O[i].astype(np.float32);h,w=f.shape[:2]
        A=np.float32([[1,0,o_off[i]],[0,1,o_dy[i]]]);B=np.float32([[1,0,n_off[i]],[0,1,n_dy[i]]])
        lo=cv2.warpAffine(np.nan_to_num(plate_old,nan=245),A,(w,h));mo=cv2.warpAffine(cv2.erode(mask_old,np.ones((9,9),np.uint8)),A,(w,h))
        ln=cv2.warpAffine(np.nan_to_num(plate_new,nan=245),B,(w,h));mn=cv2.warpAffine(cv2.erode(mask_new,np.ones((9,9),np.uint8)),B,(w,h))
        # aktueller Bildschirmbereich = alter Bildschirmumriss mit Telefonbewegung
        P=np.float32([[1,0,phone[i][0]],[0,1,phone[i][1]]]);scr=cv2.warpAffine(mask_old,P,(w,h))
        scr[:int(y_status+phone[i][1])]=0
        scr=cv2.erode(scr,np.ones((7,7),np.uint8))
        inner=cv2.erode((scr>0.5).astype(np.uint8),np.ones((11,11),np.uint8));dark=cv2.dilate((cv2.cvtColor(O[i],cv2.COLOR_BGR2GRAY)<60).astype(np.uint8),np.ones((5,5),np.uint8))*(1-inner);scr=scr*(1-dark)
        comp=np.full_like(f,0.0)+np.float32([246,247,246])
        comp=comp*(1-mo[...,None])+lo*mo[...,None]
        comp=comp*(1-mn[...,None])+ln*mn[...,None]
        sp=abs((o_off[i]-(o_off.get(i-1,o_off[i])))) if i<=287 else abs(n_off[i]-n_off.get(i-1,n_off[i]))
        k=int(min(5,max(1,round(sp*0.25))))
        if k>1: comp=cv2.blur(comp,(k,1))
        scr=cv2.GaussianBlur(scr,(0,0),1.0)
        sk=cv2.GaussianBlur(skin(O[i]).astype(np.float32),(0,0),1.5)
        a=(scr*(1-sk))[...,None]
        out[i]=np.clip(f*(1-a)+comp*a,0,255).astype(np.uint8)
    return out
