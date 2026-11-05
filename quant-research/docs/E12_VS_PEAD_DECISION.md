# E12 eller PEAD

**E12 får nästa forskningsinsats, men nästa steg är att lösa kursdatan, inte att förregistrera. E12 är DATA-BLOCKED på kursidan, inte på signalidan. PEAD har samma kurshinder och fler egna problem.** Inget avkastningstest har körts.

**Om tidigare tal:** procenten i [nästa prioritet](NEXT_EDGE_PRIORITY.md), som "78 % chans till tydligt svar", var mina bedömningar och är **inte kalibrerade.** De används inte här.

## Jämförelse
| Kriterium | E12, insynskluster | PEAD, kursdrift efter resultat |
|---|---|---|
| Mekanism | Möjlig informationssamling, men reaktionen sker främst dag 1 [V, abstract] | Martineau: borta i stora bolag sedan 2006 och i mikrobolag från cirka 2016 [S]. Utan mikrobolag t 1,43 [S] |
| Tidsriktig data | **Ja,** prövat: 88 av 88 stämmer, och dagen är säker | **Ja:** XBRL-filerna har `accepted` per minut. Vinst per aktie finns för 93 % av 10-Q och 90 % av 10-K i 2019q1 |
| Symbol vid tillfället | **Ja, i varje handling** | **Nej,** bara CIK. Svårare koppling |
| Försvunna bolag | 78–84 % täckta 2016–2022 | Samma källa. Troligen sämre, eftersom mikrobolag dominerar |
| Antal | Cirka 600 användbara per år | Cirka 20 000 rapporter per år [A] |
| Tidpunkt | Nästa öppning. Missar dag 1 | 8-K till 10-Q: median 1 dag, men 26 % över 5 dagar och 9 % över 20, i 174 bolag [mätt, skevt urval] |
| Kostnad | 4,8–8,4 % per år vid fyra rundor | Fler rundor, mikrobolag. Högre |
| Kapital | Fem platser tar 3 % av signalerna | Samma problem, större |
| Styrka | Kalendertid 3,6–7,6 % per år | Liknande. Antalet hjälper inte mot gemensam risk |
| Oberoende prövning | Låst slutprov från 2023 med cirka 600 per år, och papperslogg | Samma |
| Tid till svar | Kursdata plus 50–100 timmar | Mer, och fler symboler än gratistaket |

**Rättelse:** jag påstod förut att 10-Q ofta kommer långt efter resultatet. Mätningen ger median 1 dag i ett skevt urval. Påståendet var överdrivet.

## Svar på de sex frågorna
| # | Fråga | Svar |
|---|---|---|
| 1 | Räcker SEC:s bulkdata för signalen? | **Ja,** med filter för planer, emissioner, rutin och skrivfel |
| 2 | Kan publiceringstiden återskapas? | **Ja.** Dagen är säker i 88 av 88. Klockslaget kommer från originalen |
| 3 | Går historiska kurser att få pålitligt? | **Nej, inte i dag.** Försvunna bolag 78–84 %, kvar 97–98 %, och provet föll |
| 4 | Antal oberoende händelser? | 4 316 användbara 2016–2022, motsvarande cirka 400–1 500 effektiva |
| 5 | Räcker styrkan? | **För 3 % brutto per kvartal vid låg korrelation, ja. För en fördel nära kostnaden, nej.** Kalendertid 2016–2022: cirka 6–8 % per år |
| 6 | E12 eller PEAD? | **E12,** men först kursdatan |

## Exakt hinder
Historiska kurser kopplade till CIK, med försvunna bolag och utan symbolbyten som tappar dem. Se [kursdata](E12_PRICE_DATA_FEASIBILITY.md).

## Nästa steg
| Steg | Vem | Effekt |
|---|---|---|
| 1. Byt Tiingo-nyckeln | Du | Krävs för allt nedan |
| 2. Kontrollera namn och serier för de 96 i provet | Jag, gratis | Visar om träffarna är rätt bolag. **Löser inte saknade bolag** |
| 3. Välj väg för försvunna bolag | Du | CRSP via anknytning, eller köp av källa med stabil identitet. Jag köper inget |
| 4. Förregistrera E12 | Jag, efter 3 | Definitionen nedan |

**Om ingen väg löser punkt 3** är E12 blockerad, och PEAD är det också. Då återstår passivt, eller FI-mejlet för E4-A.

## Utkast till förregistrering, inte fryst
| Punkt | Förslag |
|---|---|
| Hypotes | Drift efter första reaktionen, inte reaktionen själv. Se [den missade första dagen](E12_DATA_PURCHASE_REVIEW.md#3-den-missade-första-dagen) |
| Signaltid | `FILING_DATE` för handlingen som ger minst två beslut inom 30 dagar |
| Tidigaste order | Öppning första börsdagen efter signaldagen |
| Unika händelser | Ett beslut per gemensam handling eller identisk affär. 91 dagars spärr per bolag |
| Urval | Användbara enligt handlingarna. Portfölj för 50 000 och 100 000 kr i [granskningen av dataköp](E12_DATA_PURCHASE_REVIEW.md) |
| Innehav | 63 börsdagar, eller till sista handelsdag. Avnoteringsavkastning måste finnas eller modelleras konservativt |
| Kostnad | Courtage, växling, spread från högsta och lägsta kurs, slippage, kapitalkrav |
| Jämförelser | Storleksmatchade, enskilda köp och samma bolag på slumpade dagar |
| Test | Kalendertidsalfa. Högst tre förutbestämda test, t 2,43 |
| Förkastas | Se [mekanismen](E12_MECHANISM.md) |
| Period | Utforskning 2006–2015, prövning 2016–2022, slutprov 2023 och framåt bara med låst beslut |

## Källor
[Kang, Kim och Wang via IBKR](https://www.interactivebrokers.com/campus/traders-insight/securities/stocks/what-corporate-insider-buying-can-tell-investors-evidence-from-academic-research/), [Alldredge och Blank](https://ideas.repec.org/a/bla/jfnres/v42y2019i2p331-360.html), [Zhao 2026](https://arxiv.org/abs/2602.06198), [Martineau](https://ideas.repec.org/a/now/jnlcfr/104.00000122.html), [UCLA Anderson om PEAD](https://anderson-review.ucla.edu/is-post-earnings-announcement-drift-a-thing-again/), [SEC insynsdata](https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets), [SEC XBRL-data](https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets), [Tiingo, dokumentation](https://www.tiingo.com/documentation/end-of-day).
