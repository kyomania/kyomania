# Ersetzt die englischen Laptop-Texte in TABLE2 (Bilder 23-37) durch eine Sprache.
import numpy as np,cv2,sys,json
from PIL import Image,ImageDraw,ImageFont
F='/usr/share/fonts/opentype/inter/Inter-%s.otf'
T={
 'DE':dict(nav='Start     Tables     Events     Profil',search='Karten suchen …',menu='Offene Tables',cards='3 Karten ausgewählt',s1='Live-Tables',s2='Tauschverlauf',s3='Sammlung',s4='Wunschliste',s5='Events',s6='Einstellungen',btn='Verbinden'),
 'ES':dict(nav='Inicio     Tables     Eventos     Perfil',search='Buscar cartas …',menu='Tables abiertas',cards='3 cartas elegidas',s1='Tables en vivo',s2='Mis cambios',s3='Colección',s4='Deseos',s5='Eventos',s6='Ajustes',btn='Conectar'),
 'FR':dict(nav='Accueil     Tables     Événements     Profil',search='Chercher des cartes …',menu='Tables ouvertes',cards='3 cartes choisies',s1='Tables en direct',s2='Mes échanges',s3='Collection',s4='Souhaits',s5='Événements',s6='Réglages',btn='Connecter'),
 'IT':dict(nav='Home     Tables     Eventi     Profilo',search='Cerca carte …',menu='Tables aperte',cards='3 carte scelte',s1='Tables live',s2='I miei scambi',s3='Collezione',s4='Desideri',s5='Eventi',s6='Impostazioni',btn='Connetti'),
 'NL':dict(nav='Home     Tables     Events     Profiel',search='Kaarten zoeken …',menu='Open tables',cards='3 kaarten gekozen',s1='Live tables',s2='Mijn ruilen',s3='Collectie',s4='Verlanglijst',s5='Events',s6='Instellingen',btn='Verbinden')}
EN=dict(nav='Home     Tables     Events     Profile',search='Search cards …',menu='Open tables',cards='3 cards selected',s1='Live Tables',s2='My Trades',s3='Collection',s4='Wishlist',s5='Events',s6='Settings',btn='Connect')
E=[('nav','m',(312,152,462,172),'light','Medium',9,(200,200,200),(318,162,'lm')),
   ('search','m',(322,241,395,258),'dark','Regular',10,(150,152,155),(329,249,'lm')),
   ('menu','m',(316,287,370,304),'dark','SemiBold',10,(95,95,100),(320,295,'lm')),
   ('cards','m',(313,326,376,344),'dark','Regular',10,(150,152,155),(317,335,'lm')),
   ('s1','m',(90,318,156,338),'dark','Medium',12,(28,80,72),(94,328,'lm')),
   ('s2','m',(80,364,130,385),'dark','Medium',12,(28,80,72),(84,374,'lm')),
   ('s3','m',(68,414,138,437),'dark','Medium',12,(28,80,72),(72,425,'lm')),
   ('s4','m',(59,460,128,483),'dark','Medium',12,(28,80,72),(63,471,'lm')),
   ('s5','37',(49,506,94,528),'dark','Medium',12,(28,80,72),(53,517,'lm')),
   ('s6','37',(37,554,76,573),'dark','Medium',12,(28,80,72),(41,563,'lm')),
   ('btn','30',(243,806,322,837),'light','SemiBold',13,(235,245,240),(282,821,'mm'))]
def run(fr,L):
    tr=T[L];med=np.median(fr[23:38],0).astype(np.uint8);src={'m':med,'37':fr[37],'30':fr[30]}
    P={}
    for k,s,(x0,y0,x1,y1),mode,w,sz,col,(tx,ty,an) in E:
        im=src[s].copy();fn=ImageFont.truetype(F%w,sz)
        d0=ImageDraw.Draw(Image.new('RGB',(10,10)));eb=d0.textbbox((tx,ty),EN[k],font=fn,anchor=an)
        X0,Y0,X1,Y1=min(x0,eb[0]-2),min(y0,eb[1]-2),max(x1,eb[2]+2),max(y1,eb[3]+2)
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(int);reg=g[Y0:Y1,X0:X1];bg=np.median(reg)
        mm=(reg<bg-25) if mode=='dark' else (np.abs(reg-bg)>25)
        m=np.zeros(g.shape,np.uint8);m[Y0:Y1,X0:X1]=mm*255;m=cv2.dilate(m,np.ones((5,5),np.uint8))
        cl=cv2.inpaint(im,m,6,cv2.INPAINT_TELEA)
        pi=Image.fromarray(cl[...,::-1].copy());dr=ImageDraw.Draw(pi);dr.text((tx,ty),tr[k],font=fn,fill=col,anchor=an)
        bb=dr.textbbox((tx,ty),tr[k],font=fn,anchor=an)
        P[k]=(s,(min(X0,bb[0])-3,min(Y0,bb[1])-3,max(X1,bb[2])+3,max(Y1,bb[3])+3),np.asarray(pi)[...,::-1].astype(np.float32))
    out=fr.copy()
    for i in range(23,38):
        o=fr[i].astype(np.float32)
        for k,(s,(x0,y0,x1,y1),pt) in P.items():
            a=o[y0:y1,x0:x1];ref=src[s][y0:y1,x0:x1].astype(np.float32)
            d=(np.abs(a-ref).max(2)>40).astype(np.uint8);d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));d=cv2.dilate(d,np.ones((7,7),np.uint8)).astype(np.float32)
            d=cv2.GaussianBlur(d,(0,0),1.5);al=(1-d)[...,None]
            o[y0:y1,x0:x1]=a*(1-al)+pt[y0:y1,x0:x1]*al
        out[i]=np.clip(o,0,255).astype(np.uint8)
    return out
if __name__=='__main__':
    fr=np.load(sys.argv[1]);L=sys.argv[2];r=run(fr,L);np.save(sys.argv[3],r)
    ims=[]
    for i in (24,30,37):
        ims.append(cv2.resize(r[i][100:860,0:500],(375,570)))
    cv2.imwrite(sys.argv[3]+'.png',np.hstack(ims))
