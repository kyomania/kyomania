import cv2,numpy as np,sys,json
cfg=json.load(open(sys.argv[1]))
raw,a,ri=cfg['raw'],cfg['a'],cfg['ri'];PAT=[tuple(p) for p in cfg['patches']]
c=cv2.VideoCapture(raw);F=[]
while True:
    ok,f=c.read()
    if not ok:break
    F.append(f)
W0=np.load(cfg['W0'])
G=lambda f:cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(3,3),0).astype(np.float32)
R=G(F[ri])
def meas(back,idx):
    pts=[];ds=[]
    for j in idx:
        x0,y0,x1,y1=PAT[j];A=R[y0:y1,x0:x1];B=back[y0:y1,x0:x1];win=cv2.createHanningWindow(A.shape[::-1],cv2.CV_32F)
        (dx,dy),resp=cv2.phaseCorrelate(A,B,win)
        occ=np.abs(A-B).mean()>18      # Finger/Verdeckung
        if resp>0.15 and not occ and abs(dx)<6 and abs(dy)<6: pts.append(((x0+x1)/2,(y0+y1)/2));ds.append((dx,dy))
    return np.array(pts),np.array(ds)
def refine(H,g,idx):
    for it in range(4):
        back=cv2.warpPerspective(g,np.linalg.inv(H),(g.shape[1],g.shape[0]),flags=cv2.INTER_CUBIC)
        p,d=meas(back,idx)
        if len(p)>=3:
            A,inl=cv2.estimateAffine2D(p.astype(np.float32),(p+d).astype(np.float32),method=cv2.RANSAC,ransacReprojThreshold=1.0)
            if A is None: A=np.float32([[1,0,d[:,0].mean()],[0,1,d[:,1].mean()]])
        elif len(p)>0: A=np.float32([[1,0,d[:,0].mean()],[0,1,d[:,1].mean()]])
        else: break
        H=(H@np.vstack([A,[0,0,1]])).astype(np.float32)
    return H
mode=sys.argv[2]
if mode=='build':
    Ws=[refine(w.astype(np.float32).copy(),G(F[a+i]),range(len(PAT))) for i,w in enumerate(W0)]
    np.save(cfg['out'],np.stack(Ws))
else:   # leave-one-out Validierung
    for j in range(len(PAT)):
        res=[]
        for i,w in enumerate(W0):
            g=G(F[a+i]);H=refine(w.astype(np.float32).copy(),g,[k for k in range(len(PAT)) if k!=j])
            back=cv2.warpPerspective(g,np.linalg.inv(H),(g.shape[1],g.shape[0]),flags=cv2.INTER_CUBIC)
            p,d=meas(back,[j]);res.append(d[0] if len(d) else (np.nan,np.nan))
        res=np.array(res,float);ok=~np.isnan(res[:,0]);n=np.linalg.norm(res[ok],axis=1)
        r2=res.copy();d2=np.linalg.norm(np.diff(r2,2,axis=0),axis=1);d2=d2[~np.isnan(d2)]
        print(cfg['names'][j],'(%d/%d Bilder sichtbar) Versatz max %.2f mittel %.2f | Zittern max %.2f mittel %.2f'%(ok.sum(),len(res),n.max(),n.mean(),d2.max() if len(d2) else 0,d2.mean() if len(d2) else 0),flush=True)
