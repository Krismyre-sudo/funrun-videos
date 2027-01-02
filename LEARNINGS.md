# Dette vet vi så langt
Oppdateres av den daglige analysen. Produksjonsoppgavene leser denne FØR de lager nye videoer.
Sist oppdatert: 2. jan. 2027. Fallkurver finnes for sju videoer fra 29.–30. des.: to figur, to kuler og tre regn.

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
- Alle typer: et fall kommer mellom 4 og 6 s i alle sju videoene med kurve, uansett innhold: 8–24 % av dem som er igjen ved 4 s (tall 29.–30. des.). Årsaken er IKKE kjent. Plasseringen mot lignende videoer endrer seg nesten ikke der, så mye av fallet er trolig vanlig på YouTube. Ikke skyld på ett bestemt bilde. Mål: lavere fall enn 8 % for figur og 14 % for kuler.

## Tester nå (én ting om gangen per kanal)
- Figur: noe uventet skal skje mellom 4 og 6 s, ikke opptelling eller gjentakelse. Gjelder neste NYE episode som lages (ferdige episoder endres ikke). Fasit: fall fra 4 til 6 s. Ep. 1 hadde 8 %, ep. 2 hadde 24 %.
- Kuler: kulene skal være i bevegelse og lyden høres fra aller første bilde, med «Pick a color» synlig samtidig. Gjelder fra neste opplasting. For ferdige filer: klipp bort den stille starten med ffmpeg (ball-06 1,2 s, ball-08 0,8 s, ball-09 0,9 s), og se og lytt etterpå. Fasit: andel igjen etter 1 og 3 s. «Pick a Color» hadde 93 % og 87 %.
- Regn: kraftig vær mot rolig regn. Etter 14 timer: bølger 608 og 517, rolig storbyvindu 415 (2. jan.). Kraftig leder, men det er bare én rolig video. Neste er rain-08-night-road (kraftig). Behold lengde, titteloppsett og slutt til testen er ferdig.

## Ser ut til (ikke bevist)
- Figur, ep. 2: 24 % faller fra mellom 4 og 6 s. Der klippes det fra slikkevitsen til dinomoren som teller «One. Two. Three.» mens eggene settes fram. I ep. 1 faller bare 8 % i samme tid. Opptelling som årsak er gjetning.
- Figur, ep. 1: holder best av alle med 1000+ visninger. 91 % igjen etter 3 s, 69 % etter 15 s, snitt 42 s på 19 s video (448 engasjerte). Én vits, så egget som sprekker, så mammaen bak. Ep. 2: 86 %, 46 % og 19 s.
- Kuler, slutten: folk går når det er avgjort. «Pick a Color»: halvparten av de gjenværende går fra 24,3 s, da YELLOW WINS kommer, og det er 1,9 s igjen. «Every Bounce»: en tredjedel går fra 21,4 s, etter eksplosjonen, mens 2 s med fallende streker gjenstår. Ferdige ball-06, 08 og 09 har også 1–2 s etter avgjørelsen. Dette er neste test: høyst 0,5 s etter avgjørelsen.
- Kuler, starten: «Pick a Color» står helt stille og uten lyd i 1,0 s og mister 7 % det første sekundet, mot 4 % for «Every Bounce», der kula beveger seg. Sju av ni kulevideoer har 0,6–1,2 s stillstand i starten, og alle har minst 0,5 s uten lyd.
- Kuler: «Every Bounce» åpner godt (93 % etter 3 s), men går fra 92 % til 56 % mellom 4 og 9 s. Det er bare 5 kuler etter 5 s og 20 etter 8,5 s. Gjetning: veksten er for treg der.
- Regn: torden holder best. 99 % igjen etter 3 s og 73 % etter 15 s, snitt 69 s (81 engasjerte).
- Regn: «Stormy Waves» får flere visninger, men holder dårligere: 96 % etter 3 s, bare 33 % etter 15 s (144 engasjerte). Bølgen står stille i bildet. Sammenlign med ekte rullende bølger (CwnC9DctAuo) når kurven kommer.

## Observasjoner (ingen regel ennå)
- Figur: etter 21 timer har Floor 13 ep. 2 1007, litt under de fire andre (1158–1237) (2. jan.).
- Figur: Bonk & Pip ep. 3 har bare 2 visninger etter 21 timer. Videoen er offentlig og ferdig behandlet, og API-et viser ingen sperre. Årsaken er ukjent. Ikke slett eller last opp på nytt, og ikke bruk den som bevis mot serien.
- Kuler: etter 14 timer har maling 1107 og gull 964, på nivå med de andre (983–1139). Alle fire eldre fikk 224–243 nye siste døgn, også de som sto stille dagen før. Ikke døm en video på dag 2 (2. jan.).
- Regn: byvindu har 74 % etter 3 s og 24 % etter 15 s, men bare 27 engasjerte. Ingen konklusjon.
- Gjetning, regn: tidligere lyn (innen 2 s) kan holde på flere. Venter til testen over er ferdig. Ikke øk antall lynblink.

## Startregler til tallene sier noe annet
- Det viktigste bildet kommer i første sekund. Ingen logo, tittelskjerm eller sakte åpning.
- Vis innsatsen med få, store ord med en gang (gjelder figur og kuler).
- Noe nytt skal skje minst hvert 3. sekund (gjelder figur og kuler).
- Avgjørelsen kommer helt mot slutten. Klipp straks etterpå, så videoen går rett i ny runde.
