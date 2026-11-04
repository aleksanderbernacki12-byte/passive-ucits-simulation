# Quant Research

Forskningsplattform för systematiska strategier för en svensk privatperson med under 100 000 kronor. Målet är att avgöra vad som går att försvara efter kostnader, inte att maximera en backtest. **Det finns ingen live-handel och ingen kod som når ett riktigt konto.**

**Läge 2026-11-03:** Strategi A och Strategi B är avvisade på forskningsperioden, och 50/30/20 har ingen trovärdig fördel över enklare passiva alternativ. Slutprovet är oanvänt, och strategiforskningen är pausad. **Börja med [PROJECT_HANDOVER.md](PROJECT_HANDOVER.md).**

## Installera
```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
```

## Kör tester
```bash
.venv/bin/python -m pytest
.venv/bin/mypy
```
Testerna använder syntetiska data, tydligt märkta i `tests/fixtures.py`. Gröna tester visar att koden räknar rätt, inte att en strategi fungerar.

## Ladda och kontrollera data
```bash
.venv/bin/quant-research --root . fetch            # skriver data/raw/<snapshot>/
.venv/bin/quant-research --root . check <snapshot>
```
En snapshot får checksummor i `manifest.json` och vägras om en fil har ändrats. Kursfilerna ligger utanför git, och Yahoos historik kan ändras mellan hämtningar.

## Kör en backtest
```bash
.venv/bin/quant-research --root . baseline <snapshot>
```
Skriver `reports/strategy_a_baseline.md` och `.json`, och lägger till varje körning i `experiments/registry.jsonl`.

Strategi B och kostnadsberäkningen:
```bash
.venv/bin/quant-research --root . fetch-b                 # snapshot med Strategi B:s fonder
.venv/bin/quant-research --root . strategy-b <snapshot>
.venv/bin/quant-research --root . costs
.venv/bin/quant-research --root . portfolio               # 50/30/20, skatt och kapital, kräver ../data
```

## Kontrollera resultaten
```bash
python3 audit/check_strategy_a.py                         # separat bokföring, utan projektets kod
python3 audit/check_strategy_b.py
PYTHONPATH=src .venv/bin/python audit/run_audit.py        # slutprov, look-ahead, bokföring
PYTHONPATH=src .venv/bin/python audit/run_audit_b.py
python3 audit/check_portfolio.py
.venv/bin/python audit/verify_closure.py               # kör om allt i en temporär mapp och jämför
```

## Reproducera
Samma snapshot, konfiguration och kod ger identiska siffror. Snapshot-id och kodens kontrollsumma står i rapporten. Strategi A bygger på snapshot `20261103T155101` och Strategi B på `20261103T190013`. Filerna måste finnas lokalt eftersom kurserna inte ligger i git.

## Läs rapporten
- **Obligatoriska kontroller:** en enda underkänd kontroll avvisar strategin.
- **Netto:** alla siffror är i SEK efter modellerade handelskostnader, före skatt.
- **Jämförelseportföljer:** "utan signal" visar om signalen tillför något, och "världsindex" vad det enkla alternativet gav.
- **Avvisad eller godkänd:** en godkänd strategi har bara klarat forskningsperioden och är inte redo för riktiga pengar.

## Dokument
- [Granskning av inriktningen](docs/RESEARCH_DIRECTION_REVIEW.md)
- [Robusthet hos 50/30/20](docs/PORTFOLIO_ROBUSTNESS.md)
- [ISK-skattemodell](docs/ISK_TAX_MODEL.md)
- [Plan för portföljgranskningen](docs/PORTFOLIO_ROBUSTNESS_PLAN.md)
- [Forskningsrapport, Strategi B](docs/STRATEGY_B_REPORT.md)
- [Låst plan, Strategi B](docs/STRATEGY_B_PREREGISTRATION.md)
- [IBKR:s kostnader och öppna frågor](docs/IBKR_COSTS.md)
- [Revision](docs/AUDIT.md)
- [Strategibedömning](docs/STRATEGY_ASSESSMENT.md)
- [Arkitektur](docs/ARCHITECTURE.md)
- [Forskningsmetod](docs/RESEARCH_METHODOLOGY.md)
- [Beslutslogg](docs/DECISION_LOG.md)
- [Kända begränsningar](docs/KNOWN_LIMITATIONS.md)
- [Nästa steg](docs/NEXT_STEPS.md)

## Edge Discovery, 2026-11-04
Mekanismstyrd forskning. Hypoteser i `experiments/edge_hypotheses.json`. Börja med [nästa steg](docs/EDGE_DISCOVERY_NEXT_STEPS.md) och [E1-rapporten](docs/EDGE_E1_REPORT.md). Ingen handelsbar fördel är hittad. Senast prövad: [E8, inaktuella fondkurser](docs/EDGE_E8_DECISION.md), avvisad före backtest. [E4, insynsköp](docs/EDGE_E4_DECISION.md) är datablockerad, se [datavägar](docs/EDGE_E4_DATA_ACQUISITION.md). Nästa: [E10-T1](docs/NEXT_EDGE_EXPERIMENT.md), fryst men inte körd. [Täckningsspärren](docs/E10_DATA_COVERAGE_REPORT.md) väntar på kontakt och nyckel.
