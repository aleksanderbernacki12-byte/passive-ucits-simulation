# quant-research

Forskningsplattform enligt användarens masterprompt 2026-11-03. Se `README.md` och `docs/`.

- Ingen live-handel och ingen koppling till ett konto utan uttryckligt godkännande.
- Slutprovet (från 2023-01-01) får inte användas för att utveckla strategier. Det körs inte utan ett låst beslut.
- Kriterier ändras inte efter att resultat setts. Ändringar loggas i `docs/DECISION_LOG.md`.
- Kör `pytest` och `mypy` efter kodändringar. Rensa `__pycache__` efter prov med avsiktliga fel.

- Strategiforskningen pausades 2026-11-03 och återupptogs 2026-11-04 som Edge Discovery efter användarens beslut. Läs `PROJECT_HANDOVER.md` och `docs/EDGE_DISCOVERY_DECISIONS.md`. Nya hypoteser låses i `experiments/edge_hypotheses.json` och förregistreras före data.
