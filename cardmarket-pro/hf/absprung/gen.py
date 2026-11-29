import json,sys,subprocess
L=sys.argv[1]
d=json.load(open('../../prompts/absprung-vo.json'))
O={'DE':(["Deine Kartenbörse geht unter?","Schaff den Absprung.","Festes Land.","Wir kämpfen für dein Geld.","Spring rüber!"],["Geld erst bei Ankunft","Jedes Konto geprüft","Derzeit 0 % Provision"],"Willkommen an Land."),
'EN':(["Your card marketplace going under?","Make the jump.","Solid ground.","We fight for your money.","Jump."],["Paid only on arrival","Every account verified","0 % commission, currently"],"Welcome ashore."),
'ES':(["¿Tu plataforma de cartas se hunde?","Da el salto.","Tierra firme.","Luchamos por tu dinero.","Salta."],["Pago solo a la llegada","Cada cuenta verificada","0 % de comisión, por ahora"],"Bienvenido a tierra firme."),
'FR':(["Ta plateforme de cartes coule ?","Fais le saut.","La terre ferme.","On se bat pour ton argent.","Saute."],["Payé seulement à l'arrivée","Chaque compte vérifié","0 % de commission, actuellement"],"Bienvenue à terre."),
'IT':(["La tua piattaforma di carte affonda?","Fai il salto.","Terraferma.","Lottiamo per i tuoi soldi.","Salta."],["Pagamento solo all'arrivo","Ogni account verificato","0 % di commissione, per ora"],"Benvenuto a terra."),
'NL':(["Je kaartenplatform gaat ten onder?","Maak de sprong.","Vaste grond.","Wij vechten voor je geld.","Waag de sprong."],["Pas betaald bij aankomst","Elk account gecontroleerd","Momenteel 0 % provisie"],"Welkom aan land.")}
pills,facts,welcome=O[L]
dur=lambda f:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
vo=[];e=0
for i,t in enumerate(d['t']):
    f=f'{L}-{i}.mp3';s=max(t,e+0.12);D=dur('assets/vo/'+f);vo.append((f,s,D));e=s+D
cs=e+0.35;cd=dur(f'assets/vo/claim-{L}.mp3');vo.append((f'claim-{L}.mp3',cs,cd))
s7,d7=vo[7][1],vo[7][2]
FT=[s7+0.1,s7+0.5*d7,s7+d7-0.2];W=cs
END=round(max(cs+cd+1.0,W+2.6,FT[2]+3.0),2)
esc=lambda s:s.replace('&','&amp;')
aud=''.join(f'<audio id="vo{i}" src="assets/vo/{f}" data-start="{s:.2f}" data-duration="{D:.2f}" data-track-index="{10+i}" data-volume="1"></audio>\n' for i,(f,s,D) in enumerate(vo))
fx=''.join(f'<div class="fact" id="f{i}"><svg class="ck" viewBox="0 0 24 24"><circle cx="12" cy="12" r="11"/><path class="ckp" d="M7 12.5l3.2 3.2L17.2 8.6"/></svg><span>{esc(t)}</span></div>' for i,t in enumerate(facts))
# Musikbett: Rohton 0-20 s, danach Rohton ab 14 s leiser, weich ueberblendet
subprocess.run(['ffmpeg','-v','error','-y','-i','raw.mp4','-i','raw.mp4','-filter_complex',
 f'[0:a]atrim=0:20.0,asetpts=N/SR/TB[a];[1:a]atrim=9.0,asetpts=N/SR/TB,volume=0.55[b];[a][b]acrossfade=d=1.0,apad=whole_dur={END},atrim=0:{END},afade=t=out:st={END-0.8}:d=0.8,aresample=48000[o]',
 '-map','[o]','-ac','2',f'assets/music-{L}.wav'],check=True)
h=open('tpl/absprung.tpl').read().replace('<html lang="%%LANG%%"','<html lang="%s"'%L.lower())
for k,v in dict(DUR=f'{END:.2f}',HOLD=f'{END-20.0:.2f}',LANG=L,AUDIO=aud,FACTS=fx,F0=f'{FT[0]:.2f}',FD=f'{END-FT[0]:.2f}',W=f'{W:.2f}',WD=f'{END-W:.2f}',WELCOME=esc(welcome),FADE=f'{END-0.4:.2f}',FT=','.join(f'{x:.2f}' for x in FT)).items(): h=h.replace('%%'+k+'%%',v)
import sys as _s;_s.path.insert(0,'../tools');from pills import inject
PT=[(0.4,3.0),(3.1,5.7),(7.2,9.8),(9.9,12.6),(12.9,15.3)]
pl=[(f'p{i}',a,b,80,'',esc(t),'') for i,(t,(a,b)) in enumerate(zip(pills,PT))]
h=inject(h,pl,(16,14,36,0,34,23))
h=h.replace('<div class="ib"></div>','')
import re as _re
h='\n'.join(l for l in h.split('\n') if ' .ib"' not in l)
open('index.html','w').write(h);print(L,END,[(f,round(s,2),round(D,2)) for f,s,D in vo])
