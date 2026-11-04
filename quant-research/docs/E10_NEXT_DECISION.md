# E10: nästa beslut

**Nästa steg är ditt: sätt två miljövariabler. Sedan kör jag kontrollsteget och spärren, och stannar där för granskning.** Jag kan inte komma längre utan dem, och jag skapar inga konton åt dig.

## Så sätter du dem
Lägg dem i din shell-profil eller i en lokal fil utanför Git. **Klistra inte in nyckeln i chatten.** Adressen väljer du själv.

```bash
export SEC_USER_AGENT="Ditt Namn din.adress@exempel.se"
export TIINGO_API_TOKEN="din-nyckel-från-tiingo"
```

SEC kräver en angiven kontakt, och Tiingo kräver ett eget konto vars villkor du läser: internt bruk, ingen spridning.

## Vad jag kör sedan
```bash
cd quant-research
.venv/bin/python -m quant_research.cli edge-e10-capability E10TI-20261104T152908
.venv/bin/python -m quant_research.cli edge-e10-gate E10TI-20261104T152908
```

Stoppas spärren av timgränsen är det bara att köra om. Svaren är sparade.

## Vad som kan hända
| Utfall | Innebörd | Vad som händer |
|---|---|---|
| `passed_stop_before_returns` | Alla krav klarade | **Stopp.** Du granskar underlaget innan någon avkastning beräknas |
| `needs_review` | Kraven klarade, oklara fall kvar | Jag läser fallen och kör om. Ingen gräns ändras |
| `data_blocked` | Något krav missat | E10 markeras blockerad. Förslag på nästa datakälla, inget köp |
| Prisfält i datumsvar | Kontinuitet kan inte mätas utan kurser | **Stopp och fråga dig.** Jag läser inga kurser |
| SEC svarar 403 | Identiteten godtas inte | Stopp. Ingen ny identitet provas |

## Vad jag rekommenderar
1. **Sätt båda.** Det kostar inget och avgör om E10 kan testas alls. Jag tror att Victoria's Secret-luckan gör det osäkert, så var beredd på `data_blocked`.
2. **Ge inte något annat ett försprång.** Mejlet till FI om E4 är fortfarande oskickat och är lika billigt.

## Vad som krävs om spärren faller
| Väg | Kostnad | Kräver |
|---|---|---|
| EODHD-prov | 19,99 dollar per månad [S] | **Ditt köpbeslut** |
| CRSP via lärosäte | Ingen för behöriga | Verklig anknytning |
| Stanna vid E4 och passivt | Ingen | |

Protokollet ändras inte i något fall. Ett byte av kurskälla kräver en ny frysning.
