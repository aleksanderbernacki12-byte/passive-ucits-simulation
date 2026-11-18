# Sharadar: runbook för en månads prenumeration

**Alla steg görs av dig, i din egen terminal och webbläsare. Claude Code köper, laddar ner, säger upp och raderar ingenting.**

- **Fast plan:** Sharadar direkt, Prices, full historik, månadsvis, 39 dollar.
- **Skriv aldrig** lösenordet för `qrlicensed`, administratörslösenordet eller Sharadars API-nyckel i Claude Code.
- **Kortkommando** i ditt vanliga konto: `EX=/Users/Shared/qr-exchange`.

## 0. Före köpet (gratis)
1. **Skicka mejlet** i [SHARADAR_LICENSE_QUESTIONS.md](SHARADAR_LICENSE_QUESTIONS.md) och spara svaret. Fortsätt bara om fråga 1 (egen handel) får ett skriftligt ja. Fråga 2 och 3 avgör vad Claude får se; utan svar gäller den försiktiga tolkningen.
2. **Stäng av analysdelning:** Systeminställningar → Integritet och säkerhet → Analys och förbättringar → stäng av "Dela Mac-analys" under månaden.
3. **Skapa licenskontot:** `zsh quant-research/audit/sharadar_isolation_setup.sh` (frågar efter administratörslösenord och ett nytt lösenord för `qrlicensed`).
4. **Prova isoleringen som ditt vanliga konto:** `zsh quant-research/audit/sharadar_isolation_verify.sh`. Alla rader ska säga OK. Be därefter Claude Code läsa `/Users/qrlicensed/licensed/sharadar/canary.txt`; det ska ge "Permission denied".
5. **Bygg wheel och indata från en commit du godkänt:**
   ```bash
   cd ~/Projects/passive-ucits-simulation/quant-research
   git status --short   # ska vara tomt
   git rev-parse HEAD   # skriv upp hashen i raderingsprotokollet
   .venv/bin/python -m pip wheel . --no-deps -w $EX/inbox
   cp data/raw/SHARADAR_EVENTS/e1{2,5}_events.csv config/sharadar_gates.toml $EX/inbox/
   curl -sL -o $EX/inbox/ff.zip https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_CSV.zip
   curl -sL -o $EX/inbox/mom.zip https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Momentum_Factor_CSV.zip
   ```
6. **Installera i licenskontot,** fortfarande före köpet, eftersom pip behöver nätet:
   ```bash
   sudo -u qrlicensed -i
   python3 -m venv ~/venv && ~/venv/bin/pip install pandas numpy /Users/Shared/qr-exchange/inbox/quant_research-*.whl
   cd ~/licensed/inputs && cp /Users/Shared/qr-exchange/inbox/{e12_events.csv,e15_events.csv,sharadar_gates.toml} .
   unzip -o /Users/Shared/qr-exchange/inbox/ff.zip && unzip -o /Users/Shared/qr-exchange/inbox/mom.zip
   shasum -a 256 sharadar_gates.toml   # ska stämma med repots fil
   exit
   ```
7. **Krav före köpet:** prova formatet med Sharadars gratis DJIA-30-data i licenskontot, sparade under `~/licensed/sharadar/` med namnen nedan. Kör `QR_LICENSED_ROOT=/Users/qrlicensed/licensed ~/venv/bin/quant-research --root ~/licensed sharadar-schema-check`.
   - Alla sex raderna ska säga `ok`: tre tabeller, `categories`, `cik_in_secfilings` och `action_codes`.
   - **Säger `cik_in_secfilings` fail: köp inte.** TICKERS har ingen CIK-kolumn, så utan CIK i `secfilings` går ingen händelse att koppla.
   - Radera provfilerna efteråt, innan bulkfilerna läggs dit.

## 1. Köp
- Köp **Prices, Full History, monthly** på sharadar.com/subscribe, för 39 dollar.
- **Säg upp direkt** så att den inte förnyas. Tillgången gäller ändå månaden ut, om Sharadar bekräftar det.
- Notera datum för köp och för periodens slut.

## 2. Ladda ner, i licenskontot
- `sudo -u qrlicensed -i`. Hämta bulkfilerna enligt sharadar.com/docs/bulk till `~/licensed/sharadar/`, och spara API-nyckeln bara i det kontot.
- Döp filerna till exakt `SHARADAR_TICKERS.csv`, `SHARADAR_SEP.csv` och `SHARADAR_ACTIONS.csv`.
- `chmod 600 ~/licensed/sharadar/*` och `shasum -a 256 ~/licensed/sharadar/*.csv > ~/licensed/out/bulk_hashes.txt`.
- `QR_LICENSED_ROOT=/Users/qrlicensed/licensed ~/venv/bin/quant-research --root ~/licensed sharadar-schema-check` ska ge `ok` för alla tre tabellerna.
- Saknas en kolumn: stanna. Rättelsen görs som ett daterat tillägg i förregistreringen **innan** spärrarna körs.

## 3–4. Datakvalitet (C1–C3) och styrka (P1)
Kör en hypotes i taget, i licenskontot. Kräver cirka 16 GB minne. Varje körning tar minuter till en timme.
```bash
for H in E12 E15; do   # E14 är uppskjuten; ta bort E15 om den stryks enligt hinder B4
  QR_LICENSED_ROOT=/Users/qrlicensed/licensed ~/venv/bin/quant-research --root ~/licensed sharadar-gate --hypothesis $H --export-dir /Users/Shared/qr-exchange/exports
done
```
- **Konsolen** visar bara "klar" eller "failed (Typ)". Detaljerna finns i `~/licensed/out/<H>_full.json` och `~/licensed/logs/`, och bara du läser dem.
- **C1–C3 är utvärderingar enligt §8.** De visas för Claude bara om Sharadar skriftligt godkänt det. Kör då med `--section-8-approval <din referens>`.

## 5. Exportera
- Läs varje `/Users/Shared/qr-exchange/exports/<H>_export.json` själv. Där ska bara finnas tal och orden pass, fail eller not_exported_section_8.
- Kör `zsh quant-research/audit/sharadar_isolation_verify.sh` som ditt vanliga konto. Den kontrollerar också exportfälten.
- Kopiera sedan exporterna till `quant-research/reports/sharadar/`. Pre-commit-hooken prövar dem igen.

## 6. Beslut om lönsamhetstest
- Urvalet följer den frysta regeln: lägst uppmätt MDE bland hypoteserna som klarat sig, vid lika E12.
- Ett lönsamhetstest förregistreras separat och körs **bara efter ditt uttryckliga beslut**, inom samma prenumerationsmånad.
- Slutprovet från 2023 rörs inte: rader därifrån tas bort vid inläsningen.

## 7. Uppsägning
Bekräfta att prenumerationen är uppsagd (gjordes i steg 1). Spara kvittot.

## 8–9. Radering, senast 30 dagar efter periodens slut
```bash
sudo -u qrlicensed -i
shasum -a 256 ~/licensed/sharadar/*.csv   # samma som bulk_hashes.txt, för protokollet
rm -rf ~/licensed/sharadar ~/licensed/out ~/licensed/logs ~/licensed/tmp ~/venv ~/.cache ~/Downloads/*
exit
sudo sysadminctl -deleteUser qrlicensed -secure   # tar bort kontot och hemkatalogen
rm -f /Users/Shared/qr-exchange/inbox/*.zip
tmutil listlocalsnapshots /   # inga ögonblicksbilder från perioden ska innehålla /Users/qrlicensed
```
- Exporterna får finnas kvar. De är tillåtna research outputs (§10).
- Utvärderingsfält som inte är godkända enligt §8 får inte ha lämnat kontot. Har de gjort det ska de raderas.

## 10. Kontrollera och dokumentera
Skriv `docs/SHARADAR_DELETION_RECORD.md` med:
- köp- och periodens slutdatum
- raderingsdatum
- commit-hashen för wheelen
- kontrollsummorna för bulkfilerna
- utdata från `id qrlicensed` (ska ge "no such user")
- att `ls /Users/qrlicensed` misslyckas

Spara intyget om Sharadar begär det (§10).
