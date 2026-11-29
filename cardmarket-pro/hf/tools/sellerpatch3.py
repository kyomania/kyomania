# SELLER Handy komplett: Bildschirm vor dem Wischen (pre), nach dem Wischen (s1, zeilenweise), Uhr ueberall, s2/s3 statisch
import cv2,numpy as np,sys,json,subprocess
sys.path.insert(0,'.');import sellerpatch as SP;from screenpatch import render_patch,apply
from sellerpatch2 import smooth_fill,button
D=(38,38,40);G=(130,130,135);CLK=(30,30,32)
G2=lambda f:cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(3,3),0).astype(np.float32)
def refine(F,W0,a,ri,mask_rect,holes,cor):
    R=G2(F[ri]);m=np.zeros(R.shape,np.uint8);x0,y0,x1,y1=mask_rect;m[y0:y1,x0:x1]=255
    for (a0,b0,a1,b1) in holes: m[b0:b1,a0:a1]=0
    crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,400,1e-7);Ws=[]
    for i,w in enumerate(W0):
        g=G2(F[a+i]);H=w.astype(np.float32).copy()
        try: _,H=cv2.findTransformECC(R,g,H,cv2.MOTION_HOMOGRAPHY,crit,m,1)
        except cv2.error: pass
        for it in range(3):
            back=cv2.warpPerspective(g,np.linalg.inv(H),(g.shape[1],g.shape[0]),flags=cv2.INTER_CUBIC);o=[]
            for (c0,d0,c1,d1) in cor:
                A=R[d0:d1,c0:c1];B=back[d0:d1,c0:c1];win=cv2.createHanningWindow(A.shape[::-1],cv2.CV_32F);o.append(cv2.phaseCorrelate(A,B,win)[0])
            d=np.mean(o,0);H=(H@np.float32([[1,0,d[0]],[0,1,d[1]],[0,0,1]])).astype(np.float32)
        Ws.append(H)
    return Ws
def lineshift(F,W,a,ri,box):
    R=G2(F[ri]);x0,y0,x1,y1=box;x0-=8;y0-=6;x1+=8;y1+=6;res=[]
    for i,w in enumerate(W):
        g=G2(F[a+i]);back=cv2.warpPerspective(g,np.linalg.inv(w),(g.shape[1],g.shape[0]),flags=cv2.INTER_CUBIC)
        A=R[y0:y1,x0:x1];B=back[y0:y1,x0:x1];win=cv2.createHanningWindow(A.shape[::-1],cv2.CV_32F)
        (dx,dy),_=cv2.phaseCorrelate(A,B,win);res.append((dx,dy) if np.abs(A-B).mean()<18 and abs(dx)<4 and abs(dy)<4 else (np.nan,np.nan))
    return smooth_fill(np.array(res,float))
def per_line(F,seg,W,a,ri,boxes,btn=None):
    ref=F[ri]
    for bx in boxes:
        sh=lineshift(F,W,a,ri,bx['box'])
        Wk=[(w@np.float32([[1,0,s[0]],[0,1,s[1]],[0,0,1]])).astype(np.float32) for w,s in zip(W,sh)]
        P,M=render_patch(ref,[bx]);seg=apply(seg,Wk,ref,P,M)
    if btn:
        text,rect,box=btn;sh=lineshift(F,W,a,ri,box)
        Wk=[(w@np.float32([[1,0,s[0]],[0,1,s[1]],[0,0,1]])).astype(np.float32) for w,s in zip(W,sh)]
        seg=button(seg,Wk,ref,text,rect=rect)
    return seg
PRE=[dict(box=(314,455,345,468),text='Match found',f='b',size=9.5,color=D,w=110,rot=2),
     dict(box=(316,479,357,493),text='Near Mint',f='r',size=8.5,color=(95,95,100),w=80,rot=2),
     dict(box=(309,507,371,523),text='Ungraded',f='r',size=8,color=(95,95,100),w=80,rot=2),
     dict(box=(307,544,404,562),text='1st Edition · EN',f='r',size=8.5,color=(95,95,100),w=110,rot=2),
     dict(box=(312,608,334,621),text='Photo',f='r',size=6.2,color=G,align='c',rot=3),
     dict(box=(368,614,390,627),text='Grade',f='r',size=6.2,color=G,align='c',rot=3),
     dict(box=(423,619,448,633),text='Set',f='r',size=6.2,color=G,align='c',rot=3),
     dict(box=(302,663,328,677),text='Price',f='r',size=6.2,color=G,align='c',rot=4),
     dict(box=(362,671,383,683),text='Ship',f='r',size=6.2,color=G,align='c',rot=4),
     dict(box=(417,677,440,691),text='Wallet',f='r',size=6.2,color=G,align='c',rot=4),
     dict(box=(473,682,499,697),text='Share',f='r',size=6.2,color=G,align='c',rot=4)]
S1CLK=dict(box=(345,194,380,209),text='19:31',f='s',size=13.5,color=CLK,w=60,rot=3)
S3CLK=dict(box=(132,350,164,364),text='19:31',f='s',size=12.5,color=CLK,w=60)
if __name__=='__main__':
    raw,T,out,Wd=sys.argv[1],json.loads(sys.argv[2]),sys.argv[3],sys.argv[4]
    cap=cv2.VideoCapture(raw);F=[]
    while True:
        ok,f=cap.read()
        if not ok:break
        F.append(f)
    O=[f.copy() for f in F]
    # pre: 269-282
    a,b,ri=269,283,276
    Wp=refine(O,np.load(f'{Wd}/W_pre0.npy')[1:15],a,ri,(300,240,560,780),[(300,450,410,565),(295,600,510,700),(360,720,430,752)],[(330,270,440,400),(445,270,550,410)])
    F[a:b]=per_line(O,F[a:b],Wp,a,ri,PRE,btn=('Confirm',(300,715,490,757),(365,727,420,747)))
    # s1: 291-331 zeilenweise
    a,b,ri=291,332,300
    W=list(np.load(f'{Wd}/W_s1R.npy'))
    F[a:b]=per_line(O,F[a:b],W,a,ri,SP.bx('s1',T)[:-1],btn=(T['btn'],(298,718,492,759),(352,727,438,751)))
    # Wischen 283-290: aus sauberen Platten nachbauen
    import swipe2
    Wmap={269+i:w for i,w in enumerate(Wp)};Wmap.update({291+i:w for i,w in enumerate(W)})
    po=swipe2.clean_plate(F,282,list(range(272,283)),Wmap);pn=swipe2.clean_plate(F,291,list(range(291,332,2)),Wmap)
    mo=swipe2.screen_mask(F[282],218);mn=swipe2.screen_mask(F[291],218)
    o={283:-6,284:-26,285:-67,286:-122,287:-165};n={287:103,288:16,289:8,290:3}
    for i in (283,284,285,286): n[i]=o[i]+268
    for i in (288,289,290): o[i]=-2000
    od={283:-1,284:-3,285:-6,286:-10,287:-13,288:-13,289:-13,290:-13};nd={283:7,284:7,285:7,286:7,287:7,288:1,289:0,290:-1}
    ck=np.load(f'{Wd}/clk.npy')[:,:2];c282=ck[282-268]
    ph={i:tuple(ck[i-268]-c282) for i in range(283,291)}
    res=swipe2.build(F,O,po,mo,pn,mn,range(283,291),o,n,od,nd,ph,218)
    for i,f in res.items(): F[i]=f
    cv2.imwrite(f'{Wd}/plate_old.png',np.nan_to_num(po,nan=0).astype(np.uint8));cv2.imwrite(f'{Wd}/plate_new.png',np.nan_to_num(pn,nan=0).astype(np.uint8))
    # Uhr 270-331: folgt der alten Uhrzeit selbst (Statusleiste wandert beim Wischen nicht mit)
    ck=np.load(f'{Wd}/clk.npy');pos=ck[2:,:2].copy()
    sm=pos.copy()
    for i in range(1,len(pos)-1): sm[i]=pos[i-1]/8+pos[i]*6/8+pos[i+1]/8
    a,b,ri=270,332,276
    Wc=[np.float32([[1,0,x],[0,1,y],[0,0,1]]) for x,y in sm]
    P,M=render_patch(O[ri],[dict(box=(348,193,384,209),text='19:31',f='s',size=13.5,color=CLK,w=60,rot=3)])
    F[a:b]=apply(F[a:b],Wc,O[ri],P,M)
    # s2 statisch
    for k in ('s2','s3'):
        a2,b2,ri2=SP.SEG[k];Wl=list(np.load(f'{Wd}/W_{k}.npy'));ref=O[ri2]
        bxs=SP.bx(k,T)+([S3CLK] if k=='s3' else [])
        P,M=render_patch(ref,bxs);F[a2:b2]=apply(F[a2:b2],Wl,ref,P,M)
    h,w=F[0].shape[:2]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','24','-i','-','-i',raw,'-map','0:v','-map','1:a','-c:v','libx264','-crf','12','-preset','medium','-pix_fmt','yuv420p','-c:a','copy',out],stdin=subprocess.PIPE)
    for f in F: p.stdin.write(f.tobytes())
    p.stdin.close();p.wait()
