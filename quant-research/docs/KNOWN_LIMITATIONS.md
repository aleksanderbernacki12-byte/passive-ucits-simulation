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

## Kostnader
Vad som är bekräftat och inte finns i `IBKR_COSTS.md`.
- **Mäklaravgifter:** IBKR:s avgifter är lästa från prislistorna 2026-11-03. Dagens pris används på hela historien. Profilerna `api_flat_fee` och `manual_low_percentage` tillhör den frusna körningen av Strategi A och bygger på andrahandskällor.
- **Spread och slippage:** egna antaganden per fond, 10–20 punkter och 5 punkter.
- **Tillgänglighet:** inte bekräftad. IBKR har ingen publik lista över fonder som får ligga på ISK, enligt det jag hittat.
- **Handelsplats:** `IWDA.AS` handlas i Amsterdam, där en extra avgift på EUR 0,75 per avslut kan gälla. Det är inte med i jämförelsernas kostnader, vilket gynnar dem en aning.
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
- **Regimanalys:** saknas. Walk-forward är körd för Strategi B, med åtta testår som till stor del är beroende av varandra genom marknaden.
- **Deflated Sharpe:** formeln kommer från andrahandskällor. För Strategi A räknas inte tidigare projekt. Strategi B räknar 32 försök, men spridningen kommer från ett rutnät med liknande val, så den är ändå en övre gräns.
- **Ingen oberoende granskning:** samma författare skrev motor, revision och rapporter.
- **Universum i Strategi B:** valt med kunskap om historien, två fonder finns i Strategi A och en liknande idé har redan testats i `multi-asset-research`.

## Forskningsuppgifter
Vissa källor kommer ur minnet och är markerade i `STRATEGY_ASSESSMENT.md`.
