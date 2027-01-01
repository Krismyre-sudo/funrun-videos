# Dette vet vi så langt
Oppdateres av den daglige analysen. Produksjonsoppgavene leser denne FØR de lager nye videoer.
Sist oppdatert: 1. jan. 2027. Fallkurver finnes bare for to regnvideoer (torden og byvindu). Figur og kuler er ikke klare ennå.

## Krav fra brukeren til Bonk & Pip (1. jan. 2027, gjelder alltid)
- Bedre samtaler og mer fengende innhold: figurene snakker til hverandre, med en vits tidlig, et løfte som brytes og en vending i siste replikk. Følg «Dialogue» i GUIDE.md på grenen `studio`. Første episode laget slik er ep. 4: sammenlign den med ep. 1–3 på samme alder.

## Krav fra brukeren til figurvideoer (1. jan. 2027, gjelder alltid)
- 3 om dagen. De skal være morsomme, og noen skal være skumle: omtrent 2 morsomme og 1 skummel. Ny serie med mer firkantede figurer: Gus & Dot (se GUIDE.md på `studio`). Sammenlign den med de andre seriene på samme alder.

## Krav fra brukeren til regnvideoer (31. des. 2026, gjelder alltid)
- Er det bølger i bildet, skal de rulle. Elv og annet vann skal også bevege seg. Aldri et stillbilde med bare regn over. Bruk ekte videoklipp fra videos.pexels.com (hentes med curl) og bolgeregn.py i denne grenen (`python3 bolgeregn.py klipp.mp4 ut.mp4 0 30 .3`, klipp: Pexels 1757800).
- Regn på vindu: dråpene skal renne nedover, aldri vugge opp og ned.
- Lag gjerne storby der byen synes tydelig bak ruta mens regnet renner på glasset. Byen skal være skarp og fylle minst halve bildet, med få nok dråper til at den synes godt. Verktøy: regnvindu.py i denne grenen (`python3 regnvindu.py bilde.jpg ut.mp4 30 2 .27 .95`, bilde: Pexels 23653083).
- Ikke last opp rain-09-warm-window (dråpene vugger) eller rain-05-wooden-path (elva står stille) før de er laget på nytt.

## Bekreftet (nok tall)
Ingenting om innhold ennå.

## Tester nå (én ting om gangen per kanal)
- Figur: ingen. Vent på første fallkurve.
- Kuler: ingen. Vent på første fallkurve.
- Regn: kraftig vær mot rolig regn. Fasit så langt: bølger 608 og 517 etter 14 timer. Neste er rolig: rain-11-big-city-window (1. jan.), så rain-08-night-road (kraftig). Behold lengde, titteloppsett og slutt til testen er ferdig.

## Ser ut til (100–1000 visninger, ikke bevist)
- Regn: bølger får flest visninger. Stormbølger 608 og rullende bølger 517 etter 14 timer. Torden 173, byvindu 152 og høstvei 21 etter ca. 16 timer (1. jan. 2027).
- Regn: men forskjellen kan skyldes dagen. Torden og byvindu kom samme dag og lå nesten likt (173 mot 152). Derfor trengs et rolig vindu nå.
- Regn: torden holder på dem som blir. 100 % igjen etter 3 s og 78 % etter 15 s, snitt 88 s på 30 s video, altså mange runder. Bygger på 61 engasjerte av 187 visninger, og noen få som lar den gå lenge kan trekke snittet opp (tall fra 29. des.).

## Observasjoner (ingen regel ennå)
- Figur: alle fire har 1158–1237 etter 21 timer, uansett historie: Floor 13 1237, Bonk & Pip 2 1218, Bonk & Pip 1 1170, Cabin 6 1158 (1. jan. 2027). Første døgn skiller dem ikke. Se på dag 2 og fallkurven.
- Figur: på dag 2 fikk Bonk & Pip 1 224 nye visninger, Bonk & Pip 2 ingen (1. jan. 2027).
- Kuler: etter 14 timer har Every Bounce 1139, Pick a Color 1095, 12 Rings 998 og 8 Balls 983. De to første fikk bare 8 og 7 nye på dag 2 (1. jan. 2027).
- Regn, byvindu: 87 % igjen etter 3 s, 35 % etter 15 s. Bare 16 seere i kurven, så ingen konklusjon (tall fra 29. des.).
- Største fall i byvindu: 28,8–29,7 s, rett før ny runde. Lyden tones helt ned der. I torden falt nesten ingen av samme sted, selv om lyden tones ned der også.
- Største fall i torden: 4,2–5,1 s (5 prosentpoeng). Bildet er likt hele veien fram til første lyn ved 5,0 s.
- Gjetning: tidligere lyn (innen 2 s) og lyd uten nedtoning på slutten kan holde på flere. Begge venter til testen over er ferdig. Ikke øk antall lynblink.
- Gjetning, sjekkes mot kurven: «Every Bounce» har bare 4 kuler etter 3 s, så starten kan være for rolig.

## Startregler til tallene sier noe annet
- Det viktigste bildet kommer i første sekund. Ingen logo, tittelskjerm eller sakte åpning.
- Vis innsatsen med få, store ord med en gang (gjelder figur og kuler).
- Noe nytt skal skje minst hvert 3. sekund (gjelder figur og kuler).
- Avgjørelsen kommer helt mot slutten. Klipp straks etterpå, så videoen går rett i ny runde.
