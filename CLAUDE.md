# CLAUDE.md — Simuleringsmotor för Passiv Statisk UCITS-portfölj

## 1. Uppdrag
Skapa en ren, robust backtestmotor i Python (`src/`) för att simulera historisk avkastning för en **passiv, statisk multi-asset-portfölj** med årlig ombalansering. Mappen ska heta `~/passive-ucits-simulation`.

## 2. Portföljstruktur & Regler
- **Allokering:** 
  - 50 % Globala Aktier (proxy: t.ex. historisk data för MSCI World / URTH eller motsvarande bred indexdata)
  - 30 % Obligationer / Räntor (proxy: t.ex. globala statsobligationer / IEF eller motsvarande)
  - 20 % Guld (proxy: t.ex. guldpris / GLD)
- **Förvaltning:** 
  - Inga aktiva signaler eller trendfilter. 
  - Årlig ombalansering (portföljen återställs till 50/30/20 sista handelsdagen varje år).
- **Krav på koden:**
  - Full typning (`mypy --strict` måste vara ren).
  - Enhetstester med `pytest` för ombalanseringslogik och beräkningar.
  - Noll look-ahead bias.

## 3. Leverabel
Skapa en rapport (`BACKTEST_REPORT.md`) som visar:
1. Total avkastning och CAGR över tillgänglig historisk period (t.ex. 2005–2026).
2. Max Drawdown och Sharpe-kvot för den statiska portföljen jämfört med en ren aktieportfölj.
3. Hur ofta ombalanseringen behövde ske och vilken effekt den hade.

# CLAUDE.md — Uppdatering till SEK och Riktiga UCITS-fonder

## 1. Uppdrag
Ta den befintliga backtestmotorn i `~/passive-ucits-simulation` och uppdatera den för att simulera den passiva statiska portföljen (50 % globala aktier, 30 % obligationer, 20 % guld) i **svenska kronor (SEK)** och med **realistiska UCITS-anpassade proxys**.

## 2. Specifikationer
- **Valuta:** Beräkna all avkastning, slutvärden och drawdown i SEK. Ta hänsyn till historisk valutapåverkan (USD/SEK och EUR/SEK) om data tillåter, eller motivera antagandena i rapporten.
- **Tillgångsslag (UCITS-anpassat):**
  - 50 % Globala Aktier (t.ex. historisk data för bred global indexfond/ETF i SEK-omräkning).
  - 30 % Obligationer / Räntor (t.ex. europeiska/globala ränteproxys).
  - 20 % Guld (t.ex. fysisk guld-ETC i EUR/SEK).
- **Förvaltning & Regler:** Årlig ombalansering (sista handelsdagen per år), noll look-ahead bias.
- **Krav på koden:**
  - Behåll full typning (`mypy --strict` måste vara helt ren).
  - Kör alla enhetstester (`pytest`) så de passerar grönt.
  - Kör `git init` i mappen och committa hela projektet (inklusive tidigare filer och den nya rapporten).

## 3. Leverabel
Skapa en ny rapport (`SEK_UCITS_REPORT.md`) som visar CAGR, Max Drawdown och Sharpe-kvot i SEK för en svensk investerare, och jämför resultatet med USD-versionen.

# CLAUDE.md — Utökning med ISK-skatt och SEK-säkrad räntefond

## 1. Uppdrag
Uppdatera backtestmotorn i mappen `~/passive-ucits-simulation` för att inkludera:
1. **ISK-schablonskatt:** Simulera en årlig skatt på portföljens totala värde baserat på historisk eller en standardiserad schablonskattnivå (t.ex. baserat på den faktiska statslåneräntan per år eller en konservativ fast snittyta, och redovisa nettoeffekten på CAGR och slutvärde).
2. **Svensk / SEK-säkrad räntefond:** Ersätta den tidigare oskyddade ränteproxyn med en svensk räntefond (eller en SEK-hedgad global räntefond) för att eliminera valutarisk i krockkudden.

## 2. Krav på koden & leverabel
- Behåll full typning (`mypy --strict` måste vara helt ren).
- Kör alla enhetstester (`pytest`) så de passerar grönt.
- Uppdatera rapporten (eller skapa `NETTO_SEK_UCITS_REPORT.md`) som tydligt visar skillnaden före och efter ISK-skatt samt med den nya räntefonden.
- Committa ändringarna i Git med ett tydligt meddelande.
