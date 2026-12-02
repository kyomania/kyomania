import cv2,numpy as np,subprocess,math
FPS=25;W,H=1248,1664
def frames(fn,t0,dur):
    c=cv2.VideoCapture(fn);c.set(cv2.CAP_PROP_POS_FRAMES,round(t0*FPS));out=[]
    for _ in range(round(dur*FPS)):
        ok,f=c.read()
        if not ok:break
        out.append(f)
    return out
SEG=[('a.mp4',0.05,0.45),('b.mp4',0.05,0.45),('c.mp4',0.05,0.45),('b.mp4',0.8,0.6),('c.mp4',1.55,0.6),('c.mp4',2.45,0.7),
     ('a.mp4',3.0,0.5),('b.mp4',3.45,0.5),('c.mp4',3.95,0.5),('b.mp4',4.7,0.45),('b.mp4',5.25,0.6),('a.mp4',6.4,0.4),('c.mp4',6.4,0.4)]
# --- Logo-Etikett vorbereiten (Etikettebene 1400x380) ---
LW,LH=1400,380
logo=cv2.imread('/home/user/kyomania/cardmarket-pro/prompts/schulhof-ref/logo_ref.png',cv2.IMREAD_UNCHANGED)
lh=int(LH*0.58);lw=int(logo.shape[1]*lh/logo.shape[0])
if lw>LW*0.86: lw=int(LW*0.86);lh=int(logo.shape[0]*lw/logo.shape[1])
lg=cv2.resize(logo,(lw,lh),interpolation=cv2.INTER_AREA).astype(np.float32)
ink=np.ones((LH,LW,3),np.float32)*255  # multiplikativ: weiss = neutral
ox=(LW-lw)//2;oy=(LH-lh)//2
a=lg[...,3:4]/255.0;ink[oy:oy+lh,ox:ox+lw]=ink[oy:oy+lh,ox:ox+lw]*(1-a)+lg[...,:3]*a
inkmask=(255-ink.min(axis=2))/255.0  # wo Logo ist
uu=np.tile(np.linspace(0,1,LW,dtype=np.float32),(LH,1))
TEAL=np.array([212,234,94],np.float32)  # BGR von #5eead4
# --- Etikett-Quads ---
Q=np.load('labelQs.npy');Fi=list(np.load('labelF.npy'))
HERO0=172;HERO_N=201-HERO0+1;FREEZE=45
rng=np.random.default_rng(7);sparks=[]
def quad_for(fidx):
    k=Fi.index(min(fidx,201));return Q[k].astype(np.float32)
def warp(img,q,flags=cv2.INTER_LINEAR):
    T=cv2.getPerspectiveTransform(np.float32([[0,0],[LW,0],[LW,LH],[0,LH]]),q)
    return cv2.warpPerspective(img,T,(W,H),flags=flags,borderValue=0)
def ease(x): x=min(max(x,0),1);return x*x*(3-2*x)
def hero_frame(f,t,q):
    # t: Sekunden ab Hero-Start
    out=f.astype(np.float32)
    L0=0.30;L1=1.05   # Laser-Fahrt
    p=ease((t-L0)/(L1-L0)) if t>=L0 else -1
    if p>0:
        reveal=(uu<p).astype(np.float32)
        age=np.clip((p-uu)/0.10,0,1)  # frisch eingebrannt -> gluehend
        done=max(0,t-L1)
        glowamt=(1-age)*0.9+max(0,0.6-done)*0.6
        lab=np.ones((LH,LW,3),np.float32)
        a_=inkmask*reveal
        lab=lab*(1-a_[...,None])+(ink/255.0)*a_[...,None]
        Wm=warp(lab,q);Wmask=warp(np.ones((LH,LW),np.float32),q)
        Wm=np.where(Wmask[...,None]>0.5,Wm,1.0)
        out=out*Wm
        # Gluehen der frischen Gravur
        g=(inkmask*reveal*np.clip(glowamt,0,1))
        gw=warp(g,q);gb=cv2.GaussianBlur(gw,(0,0),6)
        out+= (gw[...,None]*0.8+gb[...,None]*1.6)*TEAL*0.9
        # Laserstrahl
        if p<1 or t<L1+0.08:
            beam=np.exp(-((uu-p)*LW/6.0)**2)
            bw=warp(beam,q);bb=cv2.GaussianBlur(bw,(0,0),14)
            out+= bw[...,None]*np.array([255,255,255],np.float32)*1.2 + bb[...,None]*TEAL*2.2
            # Funken am Strahl
            x_top=q[0]+(q[1]-q[0])*p;x_bot=q[3]+(q[2]-q[3])*p
            for _ in range(10):
                s=rng.random();pos=x_top+(x_bot-x_top)*s
                ang=rng.uniform(-math.pi,0) if rng.random()<0.5 else rng.uniform(0,math.pi)
                sp=rng.uniform(4,14);sparks.append([pos[0],pos[1],math.cos(ang)*sp,math.sin(ang)*sp-3,rng.uniform(0.25,0.5),0.0])
    # Funken zeichnen/bewegen
    sp_layer=np.zeros((H,W),np.float32)
    keep=[]
    for s in sparks:
        s[5]+=1/FPS
        if s[5]>s[4]: continue
        x0,y0=s[0],s[1];s[0]+=s[2];s[1]+=s[3];s[3]+=1.2
        life=1-s[5]/s[4]
        cv2.line(sp_layer,(int(x0),int(y0)),(int(s[0]),int(s[1])),float(life),2,cv2.LINE_AA)
        keep.append(s)
    sparks[:]=keep
    if sp_layer.max()>0:
        sb=cv2.GaussianBlur(sp_layer,(0,0),3)
        out+=sp_layer[...,None]*np.array([235,255,255],np.float32)+sb[...,None]*TEAL*1.5
    # Blitz-Puls beim Abschluss + Glanzstreif ueber die Huelle
    if L1<=t<L1+0.35:
        k=1-(t-L1)/0.35
        c=q.mean(0);yy,xx=np.mgrid[0:H,0:W]
        d=np.sqrt(((xx-c[0])/500)**2+((yy-c[1])/420)**2);out+=(np.clip(1-d,0,1)**2*k*90)[...,None]*np.array([1,1.05,0.9])
    if 1.35<=t<1.95:
        k=(t-1.35)/0.6;yy,xx=np.mgrid[0:H,0:W]
        band=np.exp(-(((xx+yy*0.6)-(-300+k*2400))/70.0)**2)
        slab=np.zeros((H,W),np.float32);x0=int(q[:,0].min())-30;x1=int(q[:,0].max())+30;y0=int(q[:,1].min())-30
        slab[y0:y0+760,x0:x1]=1;slab=cv2.GaussianBlur(slab,(0,0),12)
        out+=(band*slab*70)[...,None]
    return np.clip(out,0,255).astype(np.uint8)
# --- Schreiben (4:5 Zuschnitt) ---
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','25','-i','-','-vf','crop=1248:1560:0:52,scale=1080:1350:flags=lanczos','-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p','video_only.mp4'],stdin=subprocess.PIPE)
n=0
for fn,t0,d in SEG:
    for f in frames(fn,t0,d): p.stdin.write(f.tobytes());n+=1
hero=frames('b.mp4',HERO0/FPS,HERO_N/FPS)
hero+= [hero[-1]]*FREEZE
for k,f in enumerate(hero):
    q=quad_for(HERO0+k);p.stdin.write(hero_frame(f,k/FPS,q).tobytes());n+=1
    if k in (12,20,28,45): cv2.imwrite(f'hero_{k}.png',hero_frame(f,k/FPS,q))
p.stdin.close();p.wait();print('Bilder',n,'Dauer',n/FPS)
