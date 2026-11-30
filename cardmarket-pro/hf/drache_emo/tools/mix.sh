set -e
cd /home/user/kyomania/cardmarket-pro/hf/drache_emo
F=../../videos/Final4_5/DE/FEED_12_DE.mp4
M=../../audio/drachen/score_v1.mp3
ffmpeg -v error -y -i ../drache/raw.mp4 -i $F -i $M -filter_complex "
[0:a]aresample=48000,atrim=0:20.24,asetpts=PTS-STARTPTS,afade=t=out:st=19.9:d=0.34,apad=whole_dur=26.6[o];
[1:a]aresample=48000,atrim=13.30:14.00,asetpts=PTS-STARTPTS,afade=t=in:d=0.1,afade=t=out:st=0.45:d=0.25,volume=1.2,adelay=19840|19840,apad=whole_dur=26.6[b];
[2:a]aresample=48000,atrim=23.8:30,asetpts=PTS-STARTPTS,afade=t=in:d=0.5,afade=t=out:st=5.4:d=0.8,volume=0.9,adelay=20240|20240,apad=whole_dur=26.6[m];
[o][b][m]amix=3:normalize=0,atrim=0:26.6,aformat=channel_layouts=stereo[x]" -map "[x]" -ar 48000 assets/bed.wav
V=assets/vo2
ffmpeg -v error -y -i $V/F-0.mp3 -i $V/F-1.mp3 -i $V/F-2.mp3 -i $V/F-3.mp3 -i $V/F-4.mp3 -i $V/F-5.mp3 -i assets/vo/E-5.mp3 -i assets/vo/E-6.mp3 -filter_complex "
[0]adelay=400:all=1[v0];[1]adelay=3050:all=1[v1];[2]adelay=7900:all=1[v2];[3]adelay=11300:all=1[v3];[4]adelay=17000:all=1[v4];[5]adelay=19200:all=1[v5];[6]adelay=22550:all=1[v6];[7]adelay=24500:all=1[v7];
[v0][v1][v2][v3][v4][v5][v6][v7]amix=8:normalize=0,apad=whole_dur=26.6,atrim=0:26.6,aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=11[vo]" -map "[vo]" -ac 2 assets/vo.wav
ffmpeg -v error -y -i assets/bed.wav -i assets/vo.wav -filter_complex "[0]volume=0.7[b];[1]asplit[v1][v2];[b][v1]sidechaincompress=threshold=0.04:ratio=5:attack=30:release=500[bd];[bd][v2]amix=2:normalize=0,alimiter=limit=0.95[o]" -map "[o]" -ac 2 -ar 48000 assets/mix.wav
