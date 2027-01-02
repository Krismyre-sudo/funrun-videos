# Last Ball Bouncing – hvordan lage en kulevideo

Kjør `./setup.sh`. `k.py` har elleve ferdige typer (split, last, escape, race, paint, takeover, dig, hundred, grow, strings, floor) og felles hjelpere (text, circ, bg, note, audio).

    python3 k.py seeds                      # finner spennende forløp for last og escape
    python3 k.py still last 91 3 14 20 25   # testbilder: type, frø, tidspunkter -> last.jpg
    python3 k.py r last 91 ut.mp4           # ferdig video med lyd

    python3 k.py pick race 150              # finner jevne forløp for race, paint, takeover, dig, hundred, grow, strings og floor (tid, frø, vinner, avstand ...)

## Krav
- 1080x1920, 60 bilder/s, 20–30 s. Engelsk tekst, store bokstaver, lesbart på mobil.
- Første sekund viser hva som står på spill. Avgjørelsen kommer i de siste 2–4 sekundene (velg frø etter det).
- Klipp bort tom tid på slutten (`ffmpeg -t`), og ton lyden ut 0,5 s.
- Bruk en egen tilfeldig-generator (`s.fx`) til partikler. Bruker de `s.rn`, endres utfallet mellom søk og ferdig video.
- Lyd: bare egne toner fra `audio()`. Aldri kjente melodier, kjente figurer, merker eller logoer.
- Unngå raske blink over hele bildet (aldri mer enn 3 per sekund).

## Variasjon er viktigst
YouTube kan stoppe inntekter for masseproduserte videoer. Hver nye video må ha en NY regel, bane eller slutt,
ikke bare nye farger eller et nytt frø. Lag gjerne en ny klasse i `k.py`. Ikke samme type to ganger på rad. Ideer:
1. Last color: arenaen krymper for hvert liv som mistes
2. Last color: treff på en annen kule stjeler et liv
3. (laget: `paint`) Fire farger maler gulvet, størst areal vinner
4. (laget: `grow`) Kuler som vokser for hvert sprett, den store spiser den lille
5. (laget: `race`) Kappløp ned en bane med pinner, åtte kuler, én mållinje
6. Escape: to kuler, hvem kommer først ut?
7. (laget: `dig`) Kule som knuser en murvegg før tiden går ut
8. (brukt i `hundred`) Tyngdekraften snur
9. Kuler som blir til tråder: hvert sprett tegner en strek, og mønsteret avsløres til slutt
10. (laget: `hundred`) 100 kuler, ett hull som åpner seg, den siste igjen vinner
11. (laget: `takeover`) Rød mot blå: treff smitter fargen, hvilket lag tar alle?
12. Kule med magnet i midten, treffer den målet?
13. (laget: `strings`) Tråder til veggen: andre kuler kutter dem, ingen tråder = ute
14. (laget: `floor`) Alle hopper i takt, tre landinger lager hull i gulvet

## Filer
Ferdige mp4 ligger i grenen `videos` som `<id>.mp4` (under 95 MB). Kode og `state.json` ligger i grenen `kuler`.
