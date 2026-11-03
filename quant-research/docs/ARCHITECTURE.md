# Arkitektur

```text
quant-research/
├── config/                 Universum, kostnader, perioder, kriterier
├── data/raw/<snapshot>/    Oföränderliga snapshots med checksummor
├── src/quant_research/
│   ├── data/               Providers, snapshot, kvalitet, marknad
│   ├── strategies/         Tillgångsvikter från en marknadsvy
│   ├── backtesting/        Bokföring, order, kostnader
│   ├── validation/         Perioder, kriterier, statistik, experimentlogg
│   ├── reporting/          Nyckeltal och rapport
│   ├── risk/               Portföljgränser
│   ├── execution/          Simulerad mäklare
│   ├── research.py         Sätter ihop kedjan för Strategi A
│   ├── research_b.py       Sätter ihop kedjan för Strategi B och jämförelserna
│   ├── research_portfolio.py  Granskning av 50/30/20, skatt och kapital
│   └── tax/                ISK-regler per år och framåtblickande scenarier
├── audit/                  Separat bokföring och revisionsskript, utan koppling till motorn
├── tests/, experiments/, reports/, docs/
```

Tom mapp `portfolio/` finns kvar för framtida kod om portföljkonstruktion mellan strategier.

## Dataflöde
Provider → snapshot → kvalitetskontroll → `Market` → `MarketView` → strategi → vikter → motor → resultat → nyckeltal → rapport.

## Viktiga gränser
- **Tidskonsekvens:** en strategi får bara en `MarketView`, som inte kan returnera data efter sitt datum.
- **Slutprov:** `ResearchSplit.research_market` skär bort perioden innan strategier körs. CLI:n saknar kommando för slutprovet.
- **Priser:** signaler använder utdelningsjusterad kurs i SEK. Order använder handlad kurs och utdelningar bokas som kontanter.
- **Utförande:** `execution/` saknar nätverkskod och kan inte nå ett konto, och `research.py` importerar den inte.

## En dag i motorn
1. Ränta på kontanterna över natten, om den är påslagen, med gårdagens ränta.
2. Utdelningar för aktier ägda över natten.
3. Kontoflöden, om sådana är angivna: insättningar och uttag. Skatt betalas med kontanter och sedan hela andelar i största innehavet.
4. Väntande order vid öppningen. Försäljningar före köp. Kräver pris, volym och valutakurs.
5. Värdering vid stängning.
6. Beslut om det är månadens sista dag och månaden ingår i `decision_months`. Ordern kan utföras först nästa handelsdag.

## Kostnader och begränsningar
Pris ± halva spreaden och slippage, courtage med minimum i SEK eller noteringsvalutan och valutaavgift. Varje affär redovisar också vad spread och slippage kostade. Hela andelar, minsta order, band mot onödig handel, volymtak per dag. Otillräckliga kontanter minskar ordern eller avvisar den med skäl.

## Beroenden
Bara `numpy` och `pandas` vid körning. TOML läses med standardbiblioteket.
