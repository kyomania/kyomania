# Schreibt die Tonspur jedes fertigen Videos ab und vergleicht sie mit dem Sprechertext.
import json,subprocess,re,sys,difflib,numpy as np
from faster_whisper import WhisperModel
P='/home/user/kyomania/cardmarket-pro/'
d=json.load(open(P+'prompts/buy1-app-seller-vo.json'))
T2={'DE':"Keine Messe in der Nähe? Hol dir die Messe nach Hause. Öffne Table, wähl deine Karten und tausch live mit Sammlern überall. cardmarket punkt pro. Wir lieben Karten.",
'EN':"No convention nearby? Bring the convention home. Open Table, pick your cards, and trade live with collectors anywhere. cardmarket dot pro. We love cards.",
'ES':"¿No hay ninguna convención cerca? Tráela a casa. Abre Table, elige tus cartas e intercambia en vivo con coleccionistas de todas partes. cardmarket punto pro. Amamos las cartas.",
'FR':"Pas de convention près de chez toi ? Fais venir la convention à la maison. Ouvre Table, choisis tes cartes et échange en direct avec des collectionneurs du monde entier. cardmarket point pro. On aime les cartes.",
'IT':"Nessuna fiera vicino a te? Porta la fiera a casa. Apri Table, scegli le tue carte e scambia dal vivo con collezionisti ovunque. cardmarket punto pro. Amiamo le carte.",
'NL':"Geen beurs in de buurt? Haal de beurs naar huis. Open Table, kies je kaarten en ruil live met verzamelaars overal. cardmarket punt pro. Wij houden van kaarten."}
DEX={'SELLER':"Die Sammlung wächst, der Aufwand auch. Erfassen, sortieren, Preise suchen, geht das nicht einfacher? Doch, mit dem Seller Center von cardmarket punkt pro. Karte scannen, Treffer bestätigen. Zustand wählen, fertig ist das Angebot. Aktuell null Prozent Verkaufsprovision. Keine Einstellgebühr, Live-Verkauf und Tables inklusive. cardmarket punkt pro. Wir lieben Karten.",
     'APP':"Du willst einfach nur mit deinen Karten handeln und nix geht mehr? Die alten Plattformen? Eingeschlafen. Zeit für etwas Neues. cardmarket punkt pro. Die neue App für Sammler. Mit einem Ziel. Die Beste zu werden. Kaufen. Sammeln. Tables. Verkaufen. Alles in einer App. cardmarket punkt pro. Wir lieben Karten."}
def expected(v,L):
    if v=='TABLE2': return T2[L]
    if L=='DE' and v in DEX: return DEX[v]
    x=d[v][L] if L!='DE' else {'vo':d[v]['DE']}
    return ' '.join(x['vo'] if isinstance(x,dict) else x)
FILES={'BUY1':'COLLECTOR_BUY_1_{L}_9x16.mp4','APP':'APP_LAUNCH_1_{L}_9x16.mp4','SELLER':'SELLER_CENTER_1_{L}_9x16.mp4','TABLE2':'TABLE2_{L}_9x16.mp4'}
norm=lambda s:[w for w in re.sub(r"[^\w%]+"," ",s.lower().replace('cardmarket','card market').replace('.pro',' pro')).split() if w]
m=WhisperModel('small',compute_type='int8')
bad=0
for v,pat in FILES.items():
    for L in ['DE','EN','ES','FR','IT','NL']:
        f=P+'videos/Final4_5/'+L+'/'+pat.format(L=L)
        a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
        segs,_=m.transcribe(a,language=L.lower(),word_timestamps=True);segs=list(segs)
        hyp=' '.join(s.text for s in segs);words=[w for s in segs for w in s.words]
        e,h=norm(expected(v,L)),norm(hyp);r=difflib.SequenceMatcher(None,e,h).ratio()
        last=words[-1].end if words else 0;dur=len(a)/16000
        flag='OK' if r>0.8 and last<dur-0.15 else 'PRÜFEN'
        if flag!='OK': bad+=1
        print(f'{flag:6} {v:7} {L}  Übereinstimmung {r:.2f}  letztes Wort endet {last:.1f}s von {dur:.1f}s')
        print('        gehört:',hyp.strip()[:260],flush=True)
print('Auffällig:',bad)
