# Sharadar: slutlig köpspärr

**2026-11-17. Inget är köpt.** Nästa beslut gäller bara om datan ska köpas. Ingen ny hypotes ingår.

## Svar på de sex frågorna
| # | Fråga | Svar |
|---|---|---|
| 1 | Går alla tre spärrarna att köra? | **Ja, tekniskt.** `sharadar-gate --hypothesis E12/E14/E15` kör C1–C3, P1 och exporten från början till slut på syntetiska data. Riktiga Sharadar-format är inte provade, och det kontrolleras vecka 1 (schemakontroll och tillägg T4, T8) |
| 2 | Klarar de syntetiska testerna sig? | **Ja.** 23 nya tester, gates och säkerhet, och hela sviten grön. `mypy --strict` ren |
| 3 | Kan licensdata isoleras från Claude Code? | **Ja i princip, inte bevisat än.** Det bärande skyddet är ett separat macOS-konto. Mekanismen är provad (ett annat kontos 700-katalog går inte att läsa, och sudo kräver lösenord). Det riktiga kontot finns inte, så `sharadar_isolation_verify.sh` och kanarieprovet återstår. **Kvarvarande risk:** koden i licenskontot är skriven med Claude. Motmedlen är en granskad commit, inget nätverk, en exportlista och att du läser exporterna innan Claude ser dem |
| 4 | Vilka licensfrågor är olösta? | Egen handel med eget kapital (§2), AI-verktyg och lokal data (§4), samlade resultat och utvärderingar (§8), startdag för raderingen och om CIK-listan får sparas (§10), samt förnyelse och bulkinnehåll. Se [licensfrågorna](SHARADAR_LICENSE_QUESTIONS.md) |
| 5 | Vilka manuella steg måste du göra? | Skicka mejlet och spara svaret, stänga av Mac-analys, köra installationsskriptet och verifieringsskriptet, bygga och installera wheelen, köpa och säga upp, ladda ner i licenskontot, köra spärrarna, läsa exporterna, radera och skriva protokollet. Se [runbooken](SHARADAR_SUBSCRIPTION_RUNBOOK.md) |
| 6 | Är projektet tekniskt redo för en månad? | **Ja, med tre villkor:** (a) kontot installerat och verifierat, (b) skriftligt ja från Sharadar på fråga 1, (c) E14- och E15-listorna klara (byggs ur SEC, se beredskapsdokumentet) |

## Köpspärren
| Villkor | Status |
|---|---|
| Skriftligt ja på egen handel (fråga 1) | **Väntar** |
| Licenskonto installerat och `sharadar_isolation_verify.sh` helt OK, och Claude Code nekas kanariefilen | **Väntar** (din åtgärd) |
| Kod och tester gröna, tillägg T1–T10 dokumenterade före data | **Klart** |
| Händelselistor E12, E14 och E15 klara | E12 klar (11 059). E14 och E15: se beredskapsdokumentet |
| Pris och plan bekräftade på sharadar.com/subscribe dagen för köp | **Väntar** |

**Rekommendation:** köp när de två första raderna är klara. Det kostar 39 dollar för en månad. Utan ja på fråga 1 är det **NO-GO**, eftersom syftet är egen handel. Utan godkännande enligt §8 körs spärrarna ändå, men Claude ser bara P1. Du läser C1–C3 själv och fattar beslutet om datakvaliteten.

## Väntat utfall
- MDE före köpet: 3,5–6,3 % (E12), 4,1–7,2 % (E14) och 4,4–7,8 % (E15) per år, mot gränsen 5 %.
- Ett NO-GO för alla tre är fullt möjligt, och även det ger ett avgörande svar.
- Ett lönsamhetstest kräver ditt separata beslut, en egen förregistrering och att det görs inom samma månad.
