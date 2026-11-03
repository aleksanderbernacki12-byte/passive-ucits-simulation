# Quant Research

Forskningsplattform för systematiska strategier för en svensk privatperson med under 100 000 kronor. Målet är att avgöra vad som går att försvara efter kostnader, inte att maximera en backtest. **Det finns ingen live-handel och ingen kod som når ett riktigt konto.**

**Läge 2026-11-03:** Strategi A och Strategi B är avvisade på forskningsperioden, och slutprovet är oanvänt. Börja med [forskningsrapporten](docs/STRATEGY_B_REPORT.md) och [nästa steg](docs/NEXT_STEPS.md).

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
```

## Kontrollera resultaten
```bash
python3 audit/check_strategy_a.py                         # separat bokföring, utan projektets kod
python3 audit/check_strategy_b.py
PYTHONPATH=src .venv/bin/python audit/run_audit.py        # slutprov, look-ahead, bokföring
PYTHONPATH=src .venv/bin/python audit/run_audit_b.py
```

## Reproducera
Samma snapshot, konfiguration och kod ger identiska siffror. Snapshot-id och kodens kontrollsumma står i rapporten. Strategi A bygger på snapshot `20261103T155101` och Strategi B på `20261103T190013`. Filerna måste finnas lokalt eftersom kurserna inte ligger i git.

## Läs rapporten
- **Obligatoriska kontroller:** en enda underkänd kontroll avvisar strategin.
- **Netto:** alla siffror är i SEK efter modellerade handelskostnader, före skatt.
- **Jämförelseportföljer:** "utan signal" visar om signalen tillför något, och "världsindex" vad det enkla alternativet gav.
- **Avvisad eller godkänd:** en godkänd strategi har bara klarat forskningsperioden och är inte redo för riktiga pengar.

## Dokument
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
