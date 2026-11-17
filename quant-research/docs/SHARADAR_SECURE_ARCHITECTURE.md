# Sharadar: säker arkitektur för licensierad data

**Mål:** licensierad Sharadar-data ska aldrig nå Git eller Claude Code. Det som får lämna licensmiljön är bara tillåtna samlade resultat.

**Ingen isolering påstås vara absolut.** Varje lager anges med hur det är provat.

## Två miljöer
| | A. Utveckling | B. Licensierad körning |
|---|---|---|
| macOS-konto | Ditt vanliga konto, där Claude Code körs | Dolt konto `qrlicensed` med hemkatalog 700 |
| Kod | Repot `passive-ucits-simulation` | Ett wheel byggt från en granskad commit, installerat i kontots egen venv |
| Data | Bara SEC-data och syntetiska fixturer | `/Users/qrlicensed/licensed/{sharadar,inputs,out,logs,tmp}`, alla 700 |
| Utbyte | `/Users/Shared/qr-exchange/inbox`: utveckling skriver, B läser (wheel, SEC-händelser, faktorer, konfiguration) | `/Users/Shared/qr-exchange/exports`: B skriver, utveckling läser (bara allowlistade JSON) |
| Vem kör | Claude Code och du | **Bara du**, i egen terminal: `sudo -u qrlicensed -i` |

## Lager
| # | Kontroll | Vad den skyddar mot | Provad |
|---|---|---|---|
| 1 | **Separat macOS-konto, hemkatalog 700** | Att Claude Codes verktyg (Read, Bash, Grep, underprocesser, symlänkar) läser licensfiler. Verktygen körs som ditt konto | Mekanismen är provad: `/var/root` (root, 700) går inte att läsa för detta konto (test `test_other_account_files_are_unreadable_to_this_account`). **Det riktiga kontot finns inte än.** `audit/sharadar_isolation_verify.sh` provar 10 vägar mot en kanariefil efter installationen |
| 2 | **sudo kräver lösenord** | Att Claude Code byter till licenskontot | Provat: `sudo -n true` → "a password is required". Skriv aldrig ett lösenord i Claude Code |
| 3 | `LicensedRoot`: absolut sökväg, inga symlänkar i någon del, 700 och eget ägarskap, utanför Git, `O_NOFOLLOW`, bara vanliga filer | Fel sökväg, relativ flykt, symlänkar, rot i ett repo | Tester: direkt, relativ, `..`, tom, symlänkad fil, symlänkad rot, rättigheter, Git, förbjuden förälder |
| 4 | `licensed_session`: inget nätverk, inga underprocesser, `os.system` spärrat, temporära filer i `<root>/tmp`, fel tvättas till "steg: failed (Typ)", full traceback bara i `<root>/logs` | Att data läcker via fel, loggar eller tempfiler, eller laddas upp | Tester med markördata: undantag med markör, korrupt fil i hela körningen, subprocess, socket, tempfile. **Kontrollen sitter i Python och kan kringgås av skadlig kod (ctypes, os.posix_spawn).** Den är ett extra skydd, inte en gräns |
| 5 | **Exportlista:** bara fasta fält, tal eller fasta ord. Forskningsfält exporteras; utvärderingsfält (§8) bara med `--section-8-approval`. **Antal positioner (`positions_executable`, `mean_positions_per_month`) räknas som utvärdering**, eftersom de tillsammans med de offentliga SEC-antalen skulle avslöja täckningen | Att rader, symboler, datum, fritext eller indirekta täckningsslutsatser lämnar B | Tester: okänt fält, markörsträng, NaN, bool, okänd hypotes, listor, falsk referens, och att positionsantal saknas i en export utan godkännande |
| 6 | **Git:** `data/raw/` ignoreras. Pre-commit-hook (`audit/check_no_licensed_data.py`) stoppar markörer, tabellhuvuden i Sharadar-format, SHARADAR_*-filnamn, filer över 5 MB och exporter utanför listan | Att något checkas in | Test i ett tillfälligt repo med fyra typer av läckor. Hooken är installerad i `.git/hooks/pre-commit` |
| 7 | **Säkerhetskopior och analys:** Time Machine-undantag för `/Users/qrlicensed`. Stäng av "Dela Mac-analys" under månaden | Att kopior överlever raderingen, eller kraschrapporter laddas upp | Görs av installationsskriptet och dig. Inte provat |
| 8 | **Mänsklig granskning av exporten** innan Claude ser den. Filerna är några rader JSON | Den kvarvarande risken nedan | Manuellt |

## Kvarvarande risk, uttalad
- **Koden som körs i B är skriven med Claude Code.** Skadlig eller felaktig kod skulle kunna skriva data till exportmappen. Lager 5 och verifieringsskriptet är skrivna på samma sätt.
- **Motmedel:**
    - B installerar ett wheel från en commit som du har granskat (hash i runbooken).
    - Körningen har inget nätverk.
    - Exporterna är små JSON-filer som du läser innan du ger dem till Claude.
- **Kvarvarande indirekt kanal:** forskningsfälten σ_m och antal månader med positioner beror svagt på hur många händelser som har kurs. Täckningen går inte att räkna ut ur dem, men de är inte helt oberoende av datakvaliteten. Ta bort fälten ur exporten om Sharadar säger att även det omfattas av §8.
- **Felsökning:** fel som bara syns i riktig data kan Claude inte felsöka utan att se data. Du läser loggen i B och beskriver felet utan data, eller rättar själv.
- **Claude Codes egen sandbox** och behörighetsregler används inte som skydd. Lager 1 gäller oavsett dem.

## Säkrare manuellt alternativ
Om lager 1 inte kan installeras: kör allt i B på en annan dator eller i en virtuell maskin utan Claude Code, och flytta bara exportfilerna. Kör aldrig licensierade data i ditt vanliga konto.

## Radering
Raderingen följer runbooken, steg 9–10:
- radera `/Users/qrlicensed/licensed` och kontot
- kontrollera att det inte finns några ögonblicksbilder i Time Machine
- spara ett raderingsprotokoll med datum och kontrollsummor för bulkfilerna, utan data
