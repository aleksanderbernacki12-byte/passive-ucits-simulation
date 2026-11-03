# Kända begränsningar

## Data
- **Yahoo:** inofficiell källa utan licens eller löfte om tillgänglighet. Bara för privat forskning. Historiken kan ändras.
- **Öppningskurser:** kvaliteten är osäker. EUNH.DE har under 2009–2012 många dagar utan volym och med öppning lika med stängning.
- **Volym:** Yahoos volym gäller en handelsplats och är ingen fullständig bild av likviditeten.
- **Valuta:** Riksbankens kurs sätts vid en annan tid än fondernas stängning.
- **Överlevarbias:** alla fonder lever i dag och valdes i efterhand. Fonder som lagts ner saknas.
- **Handelsdagar:** kalendern härleds från kursdata, inte från börsernas kalender.
- **Splits:** priserna är redan justerade för splits, så hela andelar i historien är en förenkling. Inga splits finns i det valda universumet.
- **Aktier:** historiska indexmedlemmar saknas, så inga opartiska resultat för aktieurval är möjliga.

## Kostnader (overifierade)
- **Mäklaravgifter:** från andrahandskällor. Prislistor kunde inte hämtas.
- **Spread och slippage:** egna antaganden per fond, 10–20 punkter och 5 punkter.
- **Tillgänglighet:** inte kontrollerad hos någon mäklare. Inte heller om fonderna kan handlas på den här börsen via en svensk mäklare.
- **Valutaväxling:** kostnad räknas på varje affär, vilket är ett förenklat antagande.

## Utförande och bokföring
- **Likvid:** ingen T+2. Försäljningar kan betala köp samma dag.
- **Delvis handel:** bara via volymtaket.
- **Utdelningar:** bokas på x-dagen, utan källskatt eller fördröjning.
- **Skatt:** ingen ISK-schablon i den här plattformen än. Siffrorna är före skatt.
- **Öppningen:** en verklig order vid öppningen kan få sämre pris än modellen.

## Validering
- **Slutprovet är inte rent:** se metoddokumentet.
- **Få tillgångar och samvarierande kriser:** fem ETF:er och ungefär tolv år ger få oberoende händelser.
- **Regimanalys och walk-forward:** funktionen för perioder finns, men ingen körning är gjord eftersom baslinjen inte väljer parametrar. Regimanalys saknas.
- **Deflated Sharpe:** formeln kommer från andrahandskällor, och antalet försök räknar inte tidigare projekt.

## Forskningsuppgifter
Vissa källor kommer ur minnet och är markerade i `STRATEGY_ASSESSMENT.md`.
