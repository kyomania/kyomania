import subprocess,sys
S='/tmp/claude-0/-home-user-kyomania/5ad058ef-4988-5e8f-8beb-41f6d96aa4d1/scratchpad'
F=S+'/sfx/'
# (file, src_start, src_end, place_at, gain_dB, fade_in, fade_out)
ev=[
 ('shimmer',0.0,2.4,0.1,+10,0.3,0.8),     # glow under bed
 ('shimmer',0.0,2.4,3.0,+14,0.05,0.8),    # finger touches card
 ('portal',0.1,2.2,4.8,-6,0.2,0.6),      # vortex pulls him in
 ('whoosh_fast',0.6,2.0,5.9,+6,0.05,0.4),# rush into the card
 ('wind_pass',3.0,7.0,6.6,-4,0.4,1.0),   # bursting into the sky
 ('flaps_fast',2.0,12.0,7.0,-1,0.6,0.8), # constant wing beats 7-17
 ('flap_single',3.0,4.4,8.4,0,0.02,0.3), # big flap at roll start
 ('wind_pass',3.0,7.0,9.4,-1,0.3,0.8),   # roll whoosh
 ('laugh',2.0,5.0,10.6,-9,0.1,0.6),      # boy laughs, legs in the air
 ('wind_pass',3.0,6.0,13.5,-2,0.3,0.6),  # into the lake shot
 ('splash',5.8,8.6,14.3,+6,0.05,0.8),    # claws through the water
 ('flap_single',12.1,13.4,16.9,-2,0.02,0.3), # dragon flares before landing
 ('thud',0.0,1.2,17.55,+3,0.0,0.5),      # landing impact
 ('whoosh_fast',0.6,2.0,17.5,+4,0.05,0.3), # boy flung toward camera
 ('laugh',5.3,6.3,17.8,-10,0.05,0.3),    # whoop while flying
 ('bodyfall',5.8,6.6,18.75,+10,0.0,0.3),  # lands on the rug
 ('bodyfall',11.4,12.1,19.25,+6,0.0,0.3), # roll
 ('books',0.0,0.65,19.45,+4,0.0,0.2),    # books topple
 ('door',0.0,1.4,19.6,+9,0.0,0.4),       # door opens
 ('cardflip',0.25,0.9,21.75,+20,0.0,0.2),# card flipped
 ('shimmer',0.0,2.6,21.95,+12,0.05,1.0),  # emblem reveal
]
inp=['-i',S+'/ins/score_v2.wav']; fl=[]
for i,(f,a,b,t,g,fi,fo) in enumerate(ev):
    inp+=['-i',F+f+'.mp3']; d=b-a
    fl.append(f"[{i+1}:a]aresample=48000,aformat=channel_layouts=stereo,atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d={fi},afade=t=out:st={max(d-fo,0):.2f}:d={fo},volume={g}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]")
n=len(ev)
fl.append("".join(f"[s{i}]" for i in range(n))+f"amix=inputs={n}:normalize=0:dropout_transition=0,volume=-3dB[fx]")
fl.append("[0:a]aresample=48000,volume=-2dB[mu]")
fl.append("[mu][fx]amix=inputs=2:normalize=0,apad=whole_dur=29,atrim=0:29[mix]")
out=sys.argv[1]
cmd=['ffmpeg','-v','error','-y']+inp+['-filter_complex',";".join(fl),'-map','[mix]','-c:a','pcm_s24le',out]
subprocess.run(cmd,check=True)
