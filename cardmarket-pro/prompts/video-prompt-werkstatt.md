# Video-Prompt-Werkstatt (cardmarket.pro)

Zusammengeführt aus den Skills: ai-video (BRIEF), scripting-and-storyboarding (SCENE),
motion-fabrik (Interview), kling (CUTS), veo-3, luma (DREAM), runway (SHOT)
und dem Higgsfield-Modellkatalog (Stand 29.11.2026).

## 1. Interview (vor jedem Prompt)
1. Worum geht es? (Funktion von cardmarket.pro, Botschaft in einem Satz)
2. Ziel und Zielgruppe (Sammler, Händler, Wechsler von anderen Börsen …)
3. Länge (15 / 20 / 30 s)
4. Format: wir generieren 3:4 (834×1112) und schneiden daraus 4:5 und 9:16
5. Look: Markenfarben Türkis/Teal, Dunkelschiefer, Fast-Schwarz; Maskottchen? Gegenstände?
6. Referenz, die gefällt (Video/Bild + was genau daran)
7. Ton: Stimme kommt IMMER später (Arthur, ElevenLabs v4) → im Clip nur Atmo/Musik
8. Wann ist es gut? Ein messbarer Satz

## 2. Portabler Brief (ohne Modellname)
```
JOB: generative Szenen (B-Roll/Werbespot)
BOTSCHAFT: <ein Satz>
SZENEN (je Szene): Subjekt · Handlung · Ort · Licht/Stimmung · Kamera (Einstellung + EINE Bewegung) · Dauer
TON: Atmo/Musik nativ, Sprecher später in der Nachbearbeitung
MARKE: Türkis/Teal + Dunkelschiefer, Kartenbilder ohne echte Marken/Figuren
ENDE: letzte 2 s ruhig, Platz für Logo/Wortmarke
OFFENLEGUNG: KI-Kennzeichnung je Plattform
```

## 3. Drehbuch in zwei Spalten (Bild | Ton), Szene für Szene
- Jede Szene ändert alle 2–3 s das Bild; nie zweimal dieselbe Einstellung hintereinander.
- Sprechertext-Budget: ca. 2,4 Wörter/s (DE), Endkarte für Fakten 5–7 s einplanen.
- Jede Szene = ein Shot-Brief für das Modell.

## 4. Regeln für den Prompt selbst
- Wie ein Regisseur schreiben: Subjekt, Handlung, Ort, Licht, Kamera, Stil, Ton, Zeit. Kein „4k, amazing, masterpiece“.
- Eine klare Bewegung pro Shot; Kamerabewegung ausdrücklich benennen (dolly in, orbit, push, crane).
- Zeitmarken im Prompt (0–3 s, 3–6 s …) für Mehrszenen-Clips.
- Text im Bild vermeiden (KI schreibt Kauderwelsch). Bildschirme von Handy/Laptop **grün (Chroma-Grün #00FF00)**
  anlegen, damit wir die echte Oberfläche per Tracking einsetzen können.
- Hände/Menschenmengen klein halten (max. ~5 Personen im Fokus), Physik von Flüssigkeiten prüfen.
- Keine echten Personen, keine geschützten Figuren/Karten (Pokémon, Magic …): eigene Fantasy-Karten.
- Nie Mitbewerber nennen oder zeigen (kein .com).
- Letzte 2 s: ruhige Einstellung oder klare Fläche für Logo/Wortmarke.
- Mit Referenzbildern arbeiten (Startbild, Maskottchen, Logo) statt auf Glück zu hoffen.

## 5. Modellwahl auf Higgsfield
| Modell | Wofür | Hinweis |
|---|---|---|
| Seedance 2.5 (Standard) | Mehrszenen-Werbespots bis 30 s, Referenzbilder/-videos, Verlängern | Entwurf (480p) zuerst, dann finalisieren |
| Seedance 2.0 | echtes 4K, starke Identitäts-Treue mit Referenzen | nur wenn 4K nötig |
| Cinema Studio Video 3.0 | höchste Filmqualität, Genre-Hinweis | 4–15 s |
| Kling (über Higgsfield) | Mehrfach-Schnitt in einem Clip, Bewegungsübertragung | Ton nur Platzhalter |
| MAGI-2 | günstiger mit nativem Ton, Start-/Endbild | langsamer |
| Genjutsu | Bewegung aus Referenzvideo auf Figuren übertragen | nur mit eigenen/einverstandenen Vorlagen |

Ablauf: Entwurf billig → bestes Ergebnis finalisieren. Vor jeder Generierung Kosten schätzen und
auf „Ja“ warten (Kostenregel). Mit ca. 3 Versuchen pro brauchbarem Clip rechnen.

## 6. Prompt-Vorlage (Seedance 2.5, Mehrszenen)
```
<Länge> s, <Format>, 24 fps. Werbespot für <Funktion> von cardmarket.pro.
Konzept: <ein Satz>.
Farben: Türkis/Teal, Dunkelschiefer, Fast-Schwarz für Plattform und Effekte.
0–<x> s — <Szenenname>: <Subjekt, Handlung, Ort, Licht>. Kamera: <Einstellung + Bewegung>.
<x>–<y> s — …
Letzte 2 s: ruhige Einstellung, freie Fläche in der Bildmitte für das Logo.
Bildschirme sind einfarbig chroma-grün, ohne Text. Keine echten Marken, Personen oder bekannten Kartenfiguren.
Ton: nur Atmo und Musik, keine Sprache.
```

## 7. Prüfen vor dem Einsatz
Kurz-Check je Clip: Anatomie/Hände, Text-Artefakte, Physik, grüne Bildschirme sauber,
Ende ruhig genug für Logo. Dann Bearbeitung (Tracking, Einblendungen, Stimme) in HyperFrames.
