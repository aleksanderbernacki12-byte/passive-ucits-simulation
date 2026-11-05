# E10: databegränsningar

**Största osäkerheten är om Tiingos serier verkligen täcker bolag som försvunnit. Det går inte att veta förrän spärren körts.** Listan nedan skiljer det som är visat från det jag antar.

## Hinder nu
| Hinder | Effekt | Lösning |
|---|---|---|
| `SEC_USER_AGENT` saknas | Ingen händelselista | Du väljer kontakt |
| `TIINGO_API_TOKEN` saknas | Inga datum eller serier | Du skapar kontot och läser villkoren |
| `columns=date` obekräftat | Om prisfält skickas stoppas körningen, och kontinuiteten förblir okänd | Provas i kontrollsteget. Annars krävs ditt beslut, se [nästa beslut](E10_NEXT_DECISION.md) |

## Visat
- Tiingos lista har minst tre brister: felaktig typ, återanvända tickers och dubbla rader. **Rättat:** Victoria's Secret saknas inte, symbolen är `VSXY`.
- Försvunna rader är få före cirka 2015, och OTC-rader före 2017.
- Handel före start finns i listans datum.
- Kort sagt: **listan kan inte ensam visa täckning.**

## Antaget, inte visat
| Antagande | Om det är fel |
|---|---|
| Serierna för avnoterade går att hämta | Spärren faller på 85 % |
| `form.idx` har formatet i testerna | Parsern ger inga rader. Stoppas inte automatiskt, så **kontrollera antalet vid första körning** |
| Fältnamn i SEC:s svar | Körningen stoppas med fel, och koden rättas |
| Regler för klassning och dag fungerar | Fler granskningsfall, troligen `needs_review` |
| 8-K bär utdelningsdagen | Samma. Högst tre 8-K läses |
| Justerade kurser hanterar avknoppning rätt | Fel avkastning senare. Kontrolleras med HPQ 2015 |
| SPY:s dagar är rätt börskalender | Små fel i andelar |

## Begränsningar som inte går att lösa här
- **Ingen stabil identifierare** i det lästa. CIK kopplas till ticker och datum, vilket kan bli fel vid namnbyte.
- **Historiska tickers** finns inte i SEC-svaren jag läst.
- **Datum för Form 25** är inlämning, inte sista handelsdag. Därför används 15 dagars tolerans.
- **Dagar utan handel:** tunna bolag kan ha verkliga luckor och underkännas med 95 %-regeln. Det är ett konservativt fel.
- **Bud och utbud saknas.** Protokollet använder högst-lägst-skattning, som bara är en skattning.
- **Bolag noterade utanför stora börser** täcks inte alls.
- **CRA-listan** är inte täckande, och dess datum är inte alltid handelsdagar.
- **Samma författare** har skrivit protokoll, kod och granskning.

## Gräns för gratiskontot
Från Tiingos prissida, läst 2026-11-04: 500 symboler per månad, 50 anrop per timme, 1 000 per dag och 1 GB per månad. Internt bruk, och data får inte delas.

| Följd | Beräkning |
|---|---|
| Anrop per händelse | 2, metadata och datum |
| 300 händelser | Cirka 600 anrop, **minst 12 timmar** över flera körningar |
| Fler än cirka 495 symboler | Väntar till nästa månad |

Tiingo-data stannar lokalt. Händelsedata och budget ligger utanför Git.
