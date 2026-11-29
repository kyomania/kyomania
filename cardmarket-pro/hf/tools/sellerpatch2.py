# wie sellerpatch.py, aber s1 (Handy in der Hand): jede Zeile folgt ihrer eigenen Originalzeile
import cv2,numpy as np,sys,json,subprocess
sys.path.insert(0,'.');import sellerpatch as SP;from screenpatch import render_patch,apply
KEYS=['h','sub','pl','pv','ship','i1','i2','btn']
def smooth_fill(r):
    r=r.copy();n=len(r);idx=np.arange(n)
    for c in range(2):
        ok=~np.isnan(r[:,c])
        r[:,c]=np.interp(idx,idx[ok],r[ok,c]) if ok.any() else 0
    s=r.copy()
    for i in range(1,n-1): s[i]=r[i-1]/8+r[i]*6/8+r[i+1]/8
    return s
from PIL import Image,ImageDraw,ImageFont
def button(seg,Wk,ref,text,rect=(298,718,492,759),rot=3,size=9.5,SS=6):
    h,w=ref.shape[:2]
    # Textmaske in Referenz-Koordinaten (Mitte des Buttons)
    cx,cy=(rect[0]+rect[2])/2,(rect[1]+rect[3])/2-0.5
    f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',int(size*SS))
    im=Image.new('L',(w*SS//4,h*SS//4),0);d=ImageDraw.Draw(im)
    big=Image.new('L',(400*SS//2,60*SS//2),0);db=ImageDraw.Draw(big);db.text((big.width/2,big.height/2),text,font=f,fill=255,anchor='mm')
    big=big.rotate(-rot,resample=Image.BICUBIC,center=(big.width/2,big.height/2))
    A=np.asarray(big).astype(np.float32)/255;A=cv2.GaussianBlur(A,(0,0),SS*0.4)
    Mx=np.float32([[1/SS,0,cx-big.width/SS/2],[0,1/SS,cy-big.height/SS/2]])
    TA=cv2.warpAffine(A,Mx,(w,h),flags=cv2.INTER_LINEAR)
    RM=np.zeros((h,w),np.float32);x0,y0,x1,y1=rect;RM[y0:y1,x0:x1]=1;RM=cv2.GaussianBlur(RM,(0,0),2)
    out=[]
    for f0,Wm in zip(seg,Wk):
        fr=f0.astype(np.float32);Rm=cv2.warpPerspective(RM,Wm,(w,h));Ta=cv2.warpPerspective(TA,Wm,(w,h))
        lab=cv2.cvtColor(f0,cv2.COLOR_BGR2LAB).astype(np.float32)
        teal=(lab[...,1]<118)&(Rm>0.5)                     # tuerkise Pixel im Button (ohne Finger/Weiss)
        if teal.sum()<50: out.append(f0);continue
        col=np.median(fr[teal],axis=0)
        # Button-Flaeche = alles im Rechteck, das nicht Finger ist (Finger: rotlich, a>135)
        finger=cv2.dilate(((lab[...,1]>134)).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32)
        finger=cv2.GaussianBlur(finger,(0,0),1.5)
        zone=cv2.dilate((Rm>0.05).astype(np.uint8),np.ones((9,9),np.uint8))
        tl=((lab[...,1]<118)&(zone>0)).astype(np.uint8)
        pill=cv2.morphologyEx(tl,cv2.MORPH_CLOSE,np.ones((13,13),np.uint8))&zone
        pill=cv2.erode(pill,np.ones((3,3),np.uint8)).astype(np.float32)   # Kante des Buttons unberuehrt lassen
        pill=cv2.GaussianBlur(pill,(0,0),0.8)
        a=(pill*(1-finger))[...,None]
        base=fr*(1-a)+col*a
        ta=(Ta*(1-finger))[...,None]*0.97
        base=base*(1-ta)+np.float32([250,252,250])*ta
        out.append(np.clip(base,0,255).astype(np.uint8))
    return out
if __name__=='__main__':
    raw,T,out,Wd=sys.argv[1],json.loads(sys.argv[2]),sys.argv[3],sys.argv[4]
    cap=cv2.VideoCapture(raw);F=[]
    while True:
        ok,f=cap.read()
        if not ok:break
        F.append(f)
    # s1 pro Zeile
    a,b,ri=291,332,300
    W=np.load(f'{Wd}/W_s1R.npy');BS=np.load(f'{Wd}/bs_s1.npy',allow_pickle=True).item()
    boxes=SP.bx('s1',T);ref=F[ri];seg=F[a:b]
    for k,bxd in zip(KEYS,boxes):
        if k=='btn':
            sh=smooth_fill(BS[k]);Wk=[(w@np.float32([[1,0,s[0]],[0,1,s[1]],[0,0,1]])).astype(np.float32) for w,s in zip(W,sh)]
            seg=button(seg,Wk,ref,T['btn']);continue
        sh=smooth_fill(BS[k])
        Wk=[(w@np.float32([[1,0,s[0]],[0,1,s[1]],[0,0,1]])).astype(np.float32) for w,s in zip(W,sh)]
        P,M=render_patch(ref,[bxd]);seg=apply(seg,Wk,ref,P,M,adapt=(k=='btn'))
    F[a:b]=seg
    for k,(a2,b2,ri2) in SP.SEG.items():
        if k=='s1': continue
        Wl=list(np.load(f'{Wd}/W_{k}.npy'));ref=F[ri2];P,M=render_patch(ref,SP.bx(k,T));F[a2:b2]=apply(F[a2:b2],Wl,ref,P,M)
    h,w=F[0].shape[:2]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','24','-i','-','-i',raw,'-map','0:v','-map','1:a','-c:v','libx264','-crf','12','-preset','medium','-pix_fmt','yuv420p','-c:a','copy',out],stdin=subprocess.PIPE)
    for f in F: p.stdin.write(f.tobytes())
    p.stdin.close();p.wait()
