import numpy as np,cv2,subprocess,sys
sys.path.insert(0,'/home/user/kyomania/cardmarket-pro/hf/table2');from lap_texts import run
P='/home/user/kyomania/cardmarket-pro/'
EN=P+'videos/Final4_5/EN/TABLE2_EN.mp4';RAW=P+'videos/originale/TABLE2_Original_hf_20261125_213722.mp4'
c=cv2.VideoCapture(EN);F=[]
while True:
    ok,f=c.read()
    if not ok:break
    F.append(f)
F=np.stack(F);DUR=len(F)/24
E="-c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart".split()
for L in sys.argv[1:]:
    r=run(F,L);vo=P+f'audio/vo-collector/TABLE2-{L}.mp3'
    ad=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',vo]))
    dl=int((DUR-ad-0.4)*1000);tmp=f'/tmp/claude-0/-home-user-kyomania/5ad058ef-4988-5e8f-8beb-41f6d96aa4d1/scratchpad/c19/T2_{L}_3x4.mp4'
    fc=f'[1:a]volume=0.7,apad=whole_dur={DUR},aformat=channel_layouts=stereo[bg];[2:a]adelay={dl}|{dl},apad=whole_dur={DUR},aformat=channel_layouts=stereo[vo];[vo][bg]amix=inputs=2:normalize=0,alimiter=limit=0.95,afade=t=out:st={DUR-0.3}:d=0.3[au]'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','834x1112','-r','24','-i','-','-i',RAW,'-i',vo,'-filter_complex',fc,'-map','0:v','-map','[au]','-t',str(DUR),'-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-ac','2','-b:a','192k',tmp],stdin=subprocess.PIPE)
    for f in r: p.stdin.write(f.tobytes())
    p.stdin.close();p.wait()
    D=P+f'videos/Final4_5/{L}/'
    subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-vf','crop=834:1042:0:35,scale=1080:1350:flags=lanczos']+E+[D+f'TABLE2_{L}_4x5.mp4'],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-filter_complex','[0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.12[bg];[0]scale=1080:1440:flags=lanczos[fg];[bg][fg]overlay=0:240']+E+[D+f'TABLE2_{L}_9x16.mp4'],check=True)
    print(L,'fertig',flush=True)
