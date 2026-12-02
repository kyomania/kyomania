import cv2,numpy as np,subprocess,math,sys
from scipy.ndimage import gaussian_filter1d as gf
FPS=25;W,H=1248,1664;LW,LH=1400,380
name,settle,whiteout=sys.argv[1],int(sys.argv[2]),sys.argv[3]=='1'
Q=np.load(f'{name}_Q.npy').astype(float);F=list(np.load(f'{name}_F.npy'))
i0=int(np.argmin(np.abs(np.array(F)-(settle-6))));Q[i0:]=gf(Q[i0:],4,axis=0,mode='nearest')
LASER0=(settle+3)/FPS;LDUR=0.75;FREEZE=40
logo=cv2.imread('/home/user/kyomania/cardmarket-pro/prompts/schulhof-ref/logo_ref.png',cv2.IMREAD_UNCHANGED)
lh=int(LH*0.58);lw=int(logo.shape[1]*lh/logo.shape[0])
if lw>LW*0.86: lw=int(LW*0.86);lh=int(logo.shape[0]*lw/logo.shape[1])
lg=cv2.resize(logo,(lw,lh),interpolation=cv2.INTER_AREA).astype(np.float32)
ink=np.ones((LH,LW,3),np.float32)*255;ox=(LW-lw)//2;oy=(LH-lh)//2
a=lg[...,3:4]/255.0;ink[oy:oy+lh,ox:ox+lw]=ink[oy:oy+lh,ox:ox+lw]*(1-a)+lg[...,:3]*a
inkmask=(255-ink.min(axis=2))/255.0
uu=np.tile(np.linspace(0,1,LW,dtype=np.float32),(LH,1))
TEAL=np.array([212,234,94],np.float32);rng=np.random.default_rng(7);sparks=[]
def quad(fi):
    fi=min(max(fi,F[0]),F[-1]);j=int(np.argmin(np.abs(np.array(F)-fi)));return Q[j].astype(np.float32)
def warp(img,q):
    T=cv2.getPerspectiveTransform(np.float32([[0,0],[LW,0],[LW,LH],[0,LH]]),q);return cv2.warpPerspective(img,T,(W,H),flags=cv2.INTER_LINEAR,borderValue=0)
def ease(x): x=min(max(x,0),1);return x*x*(3-2*x)
labwhite=None
def frame_fx(f,t,q):
    global labwhite
    out=f.astype(np.float32);tt=t-LASER0
    if tt<-0.2: return f
    if labwhite is None:
        m=warp(np.ones((LH,LW),np.float32),q)>0.5;labwhite=np.median(out[m],axis=0)
    p=ease(tt/LDUR) if tt>=0 else -1
    if p>0:
        reveal=(uu<p).astype(np.float32)
        if whiteout:
            q2=q.copy();q2[0,1]-=12;q2[1,1]-=12;q2[0,0]-=6
            left=np.clip((0.32-uu)/0.04,0,1)
            wo=warp(cv2.GaussianBlur(reveal*left,(0,0),3),q2)
            k=wo[...,None];out=out*(1-k)+labwhite*k
        age=np.clip((p-uu)/0.10,0,1);done=max(0,tt-LDUR)
        glowamt=(1-age)*0.9+max(0,0.6-done)*0.6
        a_=inkmask*reveal;lab=np.ones((LH,LW,3),np.float32)*(1-a_[...,None])+(ink/255.0)*a_[...,None]
        Wm=warp(lab,q);Wmask=warp(np.ones((LH,LW),np.float32),q);Wm=np.where(Wmask[...,None]>0.5,Wm,1.0);out=out*Wm
        g=inkmask*reveal*np.clip(glowamt,0,1);gw=warp(g,q);gb=cv2.GaussianBlur(gw,(0,0),6)
        out+=(gw[...,None]*0.8+gb[...,None]*1.6)*TEAL*0.9
        if p<1 or tt<LDUR+0.08:
            beam=np.exp(-((uu-p)*LW/6.0)**2);bw=warp(beam,q);bb=cv2.GaussianBlur(bw,(0,0),14)
            out+=bw[...,None]*255*1.2+bb[...,None]*TEAL*2.2
            xt=q[0]+(q[1]-q[0])*p;xb=q[3]+(q[2]-q[3])*p
            for _ in range(10):
                s=rng.random();pos=xt+(xb-xt)*s;ang=rng.uniform(-math.pi,math.pi);sp=rng.uniform(4,14)
                sparks.append([pos[0],pos[1],math.cos(ang)*sp,math.sin(ang)*sp-3,rng.uniform(0.25,0.5),0.0])
    lay=np.zeros((H,W),np.float32);keep=[]
    for s in sparks:
        s[5]+=1/FPS
        if s[5]>s[4]: continue
        x0,y0=s[0],s[1];s[0]+=s[2];s[1]+=s[3];s[3]+=1.2
        cv2.line(lay,(int(x0),int(y0)),(int(s[0]),int(s[1])),float(1-s[5]/s[4]),2,cv2.LINE_AA);keep.append(s)
    sparks[:]=keep
    if lay.max()>0: out+=lay[...,None]*np.array([235,255,255],np.float32)+cv2.GaussianBlur(lay,(0,0),3)[...,None]*TEAL*1.5
    yy,xx=np.mgrid[0:H,0:W]
    if LDUR<=tt<LDUR+0.35:
        k=1-(tt-LDUR)/0.35;c=q.mean(0);d=np.sqrt(((xx-c[0])/500)**2+((yy-c[1])/420)**2);out+=(np.clip(1-d,0,1)**2*k*90)[...,None]
    if LDUR+0.3<=tt<LDUR+0.9:
        k=(tt-LDUR-0.3)/0.6;band=np.exp(-(((xx+yy*0.6)-(-300+k*2400))/70.0)**2)
        sl=np.zeros((H,W),np.float32);x0=int(q[:,0].min())-40;x1=int(q[:,0].max())+40;y0=int(q[:,1].min())-30
        sl[y0:y0+780,x0:x1]=1;out+=(band*cv2.GaussianBlur(sl,(0,0),12)*70)[...,None]
    return np.clip(out,0,255).astype(np.uint8)
c=cv2.VideoCapture(f'{name}.mp4');fr=[]
while True:
    ok,f=c.read()
    if not ok:break
    fr.append(f)
fr+=[fr[-1]]*FREEZE
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','25','-i','-','-vf','crop=1248:1560:0:52,scale=1080:1350:flags=lanczos','-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p',f'{name}_v.mp4'],stdin=subprocess.PIPE)
for k,f in enumerate(fr):
    o=frame_fx(f,k/FPS,quad(k));p.stdin.write(o.tobytes())
    if k==len(fr)-1: cv2.imwrite(f'{name}_end.png',o)
p.stdin.close();p.wait()
T=len(fr)/FPS;L=LASER0
fl=[f"[0:a]aresample=48000,apad=whole_dur={T},atrim=0:{T},aformat=channel_layouts=stereo[b]",
f"aevalsrc='0.22*sin(2*PI*(2600-1900*t/0.75)*t)*min(1,t*20)*max(0,1-t/0.8)+0.12*(random(0)-0.5)*max(0,1-t/0.8)':s=48000:d=0.85,highpass=f=500,adelay={int(L*1000)}|{int(L*1000)},aformat=channel_layouts=stereo[l]",
f"aevalsrc='0.9*sin(2*PI*46*t)*exp(-2.5*t)+0.45*sin(2*PI*92*t)*exp(-5*t)+0.25*(random(0)-0.5)*exp(-18*t)':s=48000:d=2.2,adelay={int((L+LDUR)*1000)}|{int((L+LDUR)*1000)},aformat=channel_layouts=stereo[m]",
f"aevalsrc='0.10*(sin(2*PI*3520*t)+sin(2*PI*4186*t)+sin(2*PI*5274*t))*exp(-3*t)*(0.6+0.4*sin(2*PI*18*t))':s=48000:d=1.2,adelay={int((L+LDUR+0.3)*1000)}|{int((L+LDUR+0.3)*1000)},aformat=channel_layouts=stereo[h]",
f"[b][l][m][h]amix=4:normalize=0,atrim=0:{T},afade=t=out:st={T-0.5}:d=0.5,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[o]"]
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{name}.mp4','-filter_complex',';'.join(fl),'-map','[o]','-ac','2',f'{name}_a.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{name}_v.mp4','-i',f'{name}_a.wav','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-shortest','-movflags','+faststart',f'{name}_final.mp4'],check=True)
qs=Q[int(np.argmin(np.abs(np.array(F)-settle))):];acc=np.abs(qs[2:]-2*qs[1:-1]+qs[:-2]).max()
print(name,'Dauer',T,'Laser ab',round(L,2),'Zittern Etikett max',round(float(acc),2))
