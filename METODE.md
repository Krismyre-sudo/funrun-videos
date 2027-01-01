# Daglig analyse – metode

Tilkoblinger i Zapier YouTube (selected_api YouTubeV4CLIAPI, handling `_zap_raw_request`, tool_name youtube_make_api_get_request):
- FunRun (figur): 02d0a947-221b-8ef9-abd5-2a81fca29b4d, liste UUdcKPM7O3c3IAXYv91PALLg
- Kuler: 02f698ba-f601-8a1a-976d-f23d64d59423, liste UU25PmipflsMMiYiFwIyn4OQ
- Regn: 0283a20b-2199-8cd4-addd-d5db82c560e1, liste UUi-HfyYALrB-Bjhkb1N7BQA

Ferske visninger: https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails&id=...
Analyse (url https://youtubeanalytics.googleapis.com/v2/reports, ids=channel==MINE, startDate, endDate):
- Per video: metrics=views,engagedViews,averageViewDuration,averageViewPercentage,subscribersGained  dimensions=video  sort=-views  maxResults=50
- Hvor folk faller fra: metrics=audienceWatchRatio,relativeRetentionPerformance  dimensions=elapsedVideoTimeRatio  filters=video==ID
  (én video per kall, 100 punkter; punkt × videolengde = sekund)
Tallene er 2–3 dager forsinket. Tomt svar betyr «ikke klart ennå», ikke null.

## Slik leses tallene
1. Sammenlign bare videoer på samme kanal og på samme alder (visninger etter 2, 4 og 7 dager).
2. Åpning: hvor mange er igjen etter 1 og 3 sekunder? Stort fall her betyr svak åpning.
3. Finn de tre bratteste fallene. Se på bildet i videoen akkurat der (hent mp4 fra grenen `videos`, ta ut bildet med ffmpeg)
   og skriv konkret hva som skjer: død tid, uklar tekst, for tidlig avgjørelse, sluttplakat.
4. Topper over nivået før betyr at folk spoler tilbake eller ser igjen. Lag mer av det.
5. Høyt snitt i seertid (over 80–100 %) med få visninger: innholdet holder, test ny tittel eller åpning på NESTE video.

## Krav til bevis
- Under 100 visninger: skriv det opp, men trekk ingen konklusjon.
- 100–1000: «ser ut til», bruk som test.
- Over 1000, eller samme mønster i minst 3 videoer: flytt til «Bekreftet».
- Endre én ting om gangen per kanal, ellers vet vi ikke hva som virket.

## Fordelingen i plan.json
- Fra 1. jan. 2027 har brukeren valgt 3 figur, 1 kule og 1 regn. Foreslå gjerne endringer etter reglene under, men endre ikke uten et ja fra brukeren.
- Rør den ikke før hver type har minst 6 videoer som er 4 dager eller eldre.
- Deretter: flytt høyst 1 video per dag mellom typene, høyst én gang i uka, mot den som gir flest visninger og abonnenter per video.
- Summen er alltid 5 (maks per døgn). Hver type beholder minst 1, så vi fortsatt lærer.

## Grenser
- En publisert video kan ikke byttes ut. Læringen brukes i de neste. Ikke slett eller last opp samme video på nytt.
- Titler på publiserte videoer kan endres høyst én gang, og bare hvis videoen er 4+ dager gammel med under 100 visninger.
- Ærlige titler: det tittelen lover, må skje i videoen. Ingen kjøpte visninger, bedt-om-klikk eller kopiering av andres videoer.
