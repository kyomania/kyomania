# Regeln für Claude in diesem Projekt

## Kostenregel (IMMER, ohne Ausnahme)

Gib niemals ungefragt Credits, Tokens oder Geld bei kostenpflichtigen Diensten aus.
Das gilt für Higgsfield, ManyMotions, Creative Claw, HeyGen und jeden anderen Dienst,
der pro Generierung, Upload-Verarbeitung oder GPU-Zeit abrechnet.

Vor JEDER kostenpflichtigen Aktion (Bild, Video, Audio, 3D, Upscale, Preset, GPU usw.):
1. Sag genau, was du starten willst (Modell, Anzahl, Länge, Auflösung).
2. Nenne die Kosten in Credits (vorher mit dem Schätz-Tool abfragen; Schätzen ist kostenlos).
3. Warte auf ein ausdrückliches „Ja“ des Nutzers für genau diese Aktion.

Eine frühere Zustimmung gilt nicht für weitere Generierungen.
Formulierungen wie „mach das“, „erstell vergleichbare Videos“ oder „nutze alle Skills“
sind KEINE Freigabe für Kosten. Im Zweifel: Prompt schreiben und fragen.

Ausnahme (vom Nutzer freigegeben, 27.11.2026): Higgsfield-AUDIO (Sprachaufnahmen mit
ElevenLabs v4 über generate_audio / generate_audio_batch) darf ohne Rückfrage erzeugt werden.
Kosten trotzdem im Ergebnis nennen. Gilt ausschließlich für Audio – Bilder, Videos, Upscales,
3D, GPU usw. weiterhin nur nach ausdrücklichem „Ja“.

Ohne Rückfrage erlaubt: Prompts und Pläne schreiben, vom Nutzer gelieferte Dateien
lokal schneiden und bearbeiten, Dateien im Repo ändern, Kosten schätzen.

## Handy-Screens in Videos (IMMER dieses Verfahren)

Grüne Handy-Bildschirme werden IMMER mit `cardmarket-pro/tools-screen-tracking.py` ersetzt:
- Kanten-Fit: Konturpunkte je Bildschirmseite (ohne runde Ecken) → Geraden → Schnittpunkte = echte 4 Ecken inkl. Perspektive. Nie einzelne Eckpunkte suchen, nie ein gerades Rechteck auflegen.
- Glättung pro Bild adaptiv: liegt das Handy ruhig (Mitte < 6 px/Bild) 7-Tap-Glättung, bei Bewegung keine – auch innerhalb derselben Szene.
- Obere Kante (Notch/kleine Ecken) aus stabilen Seitenkanten + fester Bildschirmhöhe ableiten; Kanten per RANSAC auf der Außenkontur (Finger/Notch ignorieren).
- Oberfläche mit Kamera-Aussparung (Dynamic Island) zeichnen, Logo mit Abstand zur Aussparung.
- Grünen/türkisen Lichtschein um das Handy (60 px) und farbiges Bildschirmlicht auf Gesichtern zu neutralem Weiß umfärben.
- Vor dem Senden messen und nennen: Fit-Fehler und Versatz Oberfläche↔Bildschirm (Ziel ≤ 1,5 px), plus Standbilder in voller Größe prüfen.
- Bilder, in denen das Handy noch grün am Bildrand hereinschwenkt, herausschneiden; danach auf 0 grüne Pixel prüfen.
- Export immer H.264 yuv420p, AAC Stereo 48 kHz.

## Prüfpflicht vor JEDEM Senden (IMMER)

Bevor ein Ergebnis an den Nutzer geht, wird es auf Zielerreichung geprüft:
- Ziel des Auftrags in einem Satz festhalten und am fertigen Ergebnis abhaken.
- Bewegte Einblendungen (Texte, Logos, Oberflächen): Ruhe MESSEN (Zittern = 2. Ableitung der Position, Ziel < 0,5 px/Bild) und ALLE betroffenen Bilder ansehen, nicht nur Stichproben.
- Standbilder aus dem fertigen Export in voller Größe prüfen (nicht aus Zwischendateien).
- Ton: alle Sätze hörbar, Format: H.264 yuv420p, Stereo.
- Erst senden, wenn alles erfüllt ist; offene Mängel ehrlich nennen.

## Stimmen / Voiceover (IMMER)

Sprachaufnahmen IMMER mit ElevenLabs v4 erzeugen (Higgsfield-Modell `elevenlabs_v4`),
nie mit Seed Audio oder anderen Engines. Texte sind deutsch und müssen akzentfrei
deutsch klingen. Die Kostenregel oben gilt trotzdem: vorher Kosten nennen und Ja abwarten.

## Claim / Endsatz (IMMER)
Letzter Satz jeder Vertonung immer in der Sprache der Fassung: EN "We love cards.", DE "Wir lieben Karten.", ES "Amamos las cartas.", FR "On aime les cartes.", IT "Amiamo le carte.", NL "Wij houden van kaarten." Fertige Aufnahmen: cardmarket-pro/audio/claim/claim-<LANG>.mp3

## Mitbewerber (IMMER)
Nie „.com“, „punkt com“ oder cardmarket.com in Texten, Sprechertexten oder Einblendungen erwähnen.
Andere Börsen nur allgemein ansprechen (z. B. „deine Kartenbörse“), nie namentlich.

## Prompts (IMMER)
Prompts immer vollständig in einem Stück liefern, fertig zum Kopieren. Nie nur geänderte Absätze
oder „ersetze X durch Y“ – der Nutzer will nichts selbst zusammensuchen.
Bei Video-Analysen immer Hände, Finger und Gliedmaßen zählen und prüfen.
