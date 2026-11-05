# E10: säkerhetshändelse, Tiingo-nyckeln

**23 av nyckelns 40 tecken visades i sessionens logg, på grund av mitt felsökningskommando. Hela nyckeln har inte hittats någonstans utom i den avsedda filen.** Inget tecken ur nyckeln står här. Byte rekommenderas, och det kan bara du göra.

## Vad som hände
| Punkt | Läge |
|---|---|
| Orsak | Nyckeln låg felplacerad som variabelnamn. Jag skrev ut radernas början för att se variabelnamnen och tänkte inte på det |
| Omfattning | 23 tecken, 92 bitar, i sessionens utskrift. Därmed i den lokala loggen, och skickade till modelltjänsten |
| Hela nyckeln | **Inte hittad,** se nedan |
| Missbruk | Inget tecken på det. Går inte att se härifrån |
| Svårighet att gissa resten | 17 tecken, 68 bitar, kräver orimligt många försök. Risken är låg, men jag kan inte säga noll |

## Sökning
Skanning av 1 684 filer, och hela Git-historiken, efter hela nyckeln och dess första 12 tecken. Bara antal skrevs ut.

| Plats | Hela | Början |
|---|---:|---:|
| Sessionens logg | 0 | 2 |
| Repo, cache, rapporter och Git-historik | 0 | 0 |
| Bakgrundsloggar | 0 | 0 |
| Skalhistorik och profiler | 0 | 0 |

**Adresser:** nyckeln går i `Authorization`-huvudet, aldrig i adressen. **Undantag:** skanningen gjordes innan denna rapport och täcker inte en framtida logg.

## Ändringar
- **Redigering:** `redact_credentials` tar bort nyckel, kontakt och allt som liknar en 40-teckens nyckel.
- **Kommandon:** E10-kommandon med nycklar skriver bara ett rensat felmeddelande, inte hela felspåret.
- **Skydd:** en adress som innehåller nyckeln skickas inte alls.
- **Fortsatt arbete:** SEC-delen kördes med nyckeln borttagen ur processen.

## Status
Tiingo-körningen stoppades. **Inga autentiserade anrop har gjorts sedan dess, och inga behövs för den här slutsatsen.**

## Åtgärd för dig
Du har sagt att det är okej att den synts. Det nya uppdraget ber ändå om att begära byte, och min rekommendation är att byta innan du använder nyckeln igen. Bytet görs på [Tiingos nyckelsida](https://www.tiingo.com/account/api/token), om den erbjuder det. Lägg sedan in den nya i `~/.config/quant-research/env`.
