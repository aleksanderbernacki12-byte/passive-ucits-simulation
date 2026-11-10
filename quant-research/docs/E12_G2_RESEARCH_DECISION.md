# E12-G2: beslut

## NO-GO

**Problemet med saknade data är löst för börsnoterade rörelsebolag. Ändå bör inga data köpas för E12 nu.** Det test som datan skulle möjliggöra kan inte avvisa den fördel som spelar roll. Med de frysta antagandena är minsta upptäckbara alfa 8,3 % per år. Kostnaderna är 4,8–8,4 % per år. En nettolönsam fördel skulle alltså ligga just där testet inte ser något.

Beslutet följer tabellen i [förregistreringen](E12_G2_PREREGISTRATION.md): täckningen klarar sig, men ett nej skulle inte säga något. Inga data är köpta, och inga avkastningar är lästa.

## Vad G2 visade
| Fråga | Svar |
|---|---|
| Går ett köpbart universum att återskapa utan väsentlig överlevnadsbias? | **Ja, för börsnoterade rörelsebolag.** Försvunna 96,1 %, kvar 98,6 %, skillnad 2,6 punkter (övre 6,1). Konkurser 31/32 |
| Klarades det genom att ta bort svåra fall? | **Nej.** Universumet följer signalens egna filter från före leverantörskontrollen. Börsaktier under prisgolvet täcks lika bra (67/69). Även den frysta regeln utan handbeslut klarar spärren |
| Hur stor del av signalerna faller bort? | Cirka 60 % av alla SEC-signaler, främst av pris- och storleksfilter. OTC är 2,1 % av de användbara rörelsebolagen |
| Varför föll den första spärren? | Provet drogs ur alla signaler, även OTC och under 5 dollar. Det gav dessutom 3 identitetsfel och 2 fonder |

## Genomförbarhet
| Krav | Bedömning |
|---|---|
| **Antal** | Cirka 10 400 köpbara händelser 2006–2022 och cirka 4 060 för 2016–2022. Det räcker |
| **Oberoende** | Cirka 2 080 effektiva händelser om korrelationen mellan överlappande händelser är 0,02 [A]. Signalerna samlas efter rapporter. Kalendertidsmetoden behövs |
| **Styrka** | **Minsta upptäckbara alfa 8,3 % per år för 2006–2022 och 13,1 % för 2016–2022.** Det gäller 80 % styrka, tre test och 3 % månadsstandardavvikelse [A]. Gränsen för ett informativt nej var 5 %. **Faller** |
| **Kostnad** | 1,2–2,1 % per runda, fyra rundor per år, alltså 4,8–8,4 % per år. 17,5 % av händelserna är bolag med under 75 miljoner dollar i fritt flytande värde, där spreadar är större |
| **Litet bolag eller signal** | Kräver dagligt börsvärde för jämförelsebolag, som inte finns här. Utan det går storlekspremien inte att skilja från signalen |
| **Kapacitet** | Med 8–10 platser hinner portföljen bara ta 3–5 % av signalerna. Det handlade resultatet blir då en annan och brusigare storhet än testet av alla signaler |
| **Vad ett nej säger** | Bara att en bruttoeffekt över cirka 8 % saknas. Effekter på 5–8 %, som skulle vara lönsamma efter kostnad, kan inte uteslutas |

### Känslighet för det frysta antagandet
Månadsstandardavvikelsen 3 % är ett antagande, inte en mätning. Med 2 % blir minsta upptäckbara alfa 5,5 %, och med 1,5 % blir den 4,2 % (2006–2022, tre test). **Jag flyttar inte gränsen efter att ha sett utfallet.** Det finns ett ärligt sätt att avgöra frågan: mät standardavvikelsen utan insynsdata, till exempel som spårningsfel mellan småbolagsindex och storleksjämförelser, och förregistrera ett nytt styrkekrav innan något annat ses. Det vore E12-G3 och kräver ditt beslut.

## Status
| Del | Status |
|---|---|
| E12, hypotesen | **`low_priority`.** Inte prövad och inte avvisad |
| Datablockeringen | **Hävd för börsnoterade rörelsebolag,** givet att serierna stämmer med metadata |
| Förregistrering av avkastningstest | Fortfarande utkast. Inte fryst |
| Den frysta CIK-spärren | **Faller, oförändrad** |

## Vad som skulle ändra beslutet
1. **En mätning av spårningsfelet utan insynsdata** som ger högst cirka 2 % per månad, förregistrerad före mätningen.
2. **En billigare handelsväg** till amerikanska aktier, till exempel lägre courtage hos en annan mäklare. Den skulle sänka kostnadshindret mer än något datval.
3. **Ett snävare men starkare påstående,** till exempel bara stora kluster. Det kräver en ny hypotes och ny förregistrering, inte en variant av den här.

## Spårbarhet
[Förregistrering](E12_G2_PREREGISTRATION.md), [identitetsgranskning](E12_G2_IDENTITY_AUDIT.md), [täckningsrapport](E12_G2_COVERAGE_REPORT.md), [genomförbarhet](../reports/e12_g2_feasibility.json).
