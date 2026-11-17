# E18: rensning av rådata från api.nasdaq.com

**2026-11-17, på användarens uppdrag.** E18-G0 hämtade data från api.nasdaq.com innan sajtens robots.txt hade kontrollerats. Den säger `User-agent: * Disallow: /`. Inga nya anrop har gjorts dit. G0:s och F1:s beslut står kvar oförändrade.

## Vad som raderades
| Mapp | Källa | Filer | Storlek |
|---|---|---|---|
| `data/raw/E18/chart/` | `api.nasdaq.com/api/nordic/instruments/{id}/chart/download` | 15 | — |
| `data/raw/E18/search/` | `api.nasdaq.com/api/nordic/search` | 269 | — |
| **Summa** | | **284** | **253 774 byte** |

**Proveniens:** sökväg, sha256, storlek, ändringstid och källadress för varje fil ligger i `reports/e18_raw_cleanup_manifest.json`. Den samlade kontrollsumman är `34148fba47197048…`. Manifestet skrevs innan något raderades, och raderingen omfattade bara de filer som står där.

## Vad som behölls
| Mapp | Källa | Varför den behölls |
|---|---|---|
| `data/raw/E18/news/` | api.news.eu.nasdaq.com (nyhetsarkiv) | Annan värd. Ingen robots.txt (404). Odokumenterat gränssnitt men inte förbjudet |
| `data/raw/E18/notices/`, `releases/` | view.news.eu.nasdaq.com (webbsidor med börs- och pressmeddelanden) | Offentliga meddelanden. Ingen robots.txt (404) |
| `data/raw/NEXTCAND/` | api.news.eu.nasdaq.com | Som ovan |

**Härledda rapporter i Git, behållna eftersom de bär besluten:**
- `reports/e18_g0_sample.json` (`f28d930`) innehåller metadata ur sökningen på api.nasdaq.com: kortnamn, API-id, ISIN och namn.
- `reports/e18_g0_check.json` (`7f488cf`) innehåller antal, status och tre stängningsspreadar som räknats ur kursfilerna.
- Ingen hel kursserie finns i Git.

## Påverkan på reproducerbarheten
- **`edge-e18-g0-check` och `edge-e18-g0-sample` kan inte köras om.** De skulle behöva nya anrop till api.nasdaq.com. Koden vägrar nu den värden (`PermissionError`, testat), så en omkörning stoppas i stället för att hämta.
- **G0:s utslag går fortfarande att granska** mot rapporterna och manifestets kontrollsummor, men inte räknas om från rådata.
- **Ramen och urvalet** kan byggas om från de behållna börsmeddelandena, men inte stratumindelningen, som byggde på sökningen. Den finns sparad i `e18_g0_sample.json`.
- **F1** hämtade inget från api.nasdaq.com och påverkas inte.

Regel framåt: robots.txt och användarvillkor läses och skrivs in i protokollet innan en ny källa används automatiskt.
