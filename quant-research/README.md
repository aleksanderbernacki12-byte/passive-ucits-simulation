# Quant Research

Forskningsplattform för systematiska strategier för en svensk privatperson med under 100 000 kronor. Målet är att avgöra vad som går att försvara efter kostnader, inte att maximera en backtest. **Det finns ingen live-handel och ingen kod som når ett riktigt konto.**

**Läge 2026-11-03:** första milstolpen är klar. Strategi A är avvisad på forskningsperioden, och slutprovet är oanvänt. Se [rapporten](reports/strategy_a_baseline.md) och [nästa steg](docs/NEXT_STEPS.md).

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

## Reproducera
Samma snapshot, konfiguration och kod ger identiska siffror. Snapshot-id och kodens kontrollsumma står i rapporten. Rapporten bygger på snapshot `20261103T155101`. Den filen måste finnas lokalt eftersom kurserna inte ligger i git.

## Läs rapporten
- **Obligatoriska kontroller:** en enda underkänd kontroll avvisar strategin.
- **Netto:** alla siffror är i SEK efter modellerade handelskostnader, före skatt.
- **Jämförelseportföljer:** "utan signal" visar om signalen tillför något, och "världsindex" vad det enkla alternativet gav.
- **Avvisad eller godkänd:** en godkänd strategi har bara klarat forskningsperioden och är inte redo för riktiga pengar.

## Dokument
- [Strategibedömning](docs/STRATEGY_ASSESSMENT.md)
- [Arkitektur](docs/ARCHITECTURE.md)
- [Forskningsmetod](docs/RESEARCH_METHODOLOGY.md)
- [Beslutslogg](docs/DECISION_LOG.md)
- [Kända begränsningar](docs/KNOWN_LIMITATIONS.md)
- [Nästa steg](docs/NEXT_STEPS.md)
