# E12-G2: identitetsgranskning

**Den första CIK-spärren föll främst på OTC-bolag och fonder, inte på brister hos Sharadar. Av de 15 missarna var 3 identitetsfel, 2 fonder, 8 OTC-bolag eller bolag utan noteringsbevis och 2 börsbolag som verkligen saknas.** Det frysta utfallet står kvar: 84,4 %, försvunna 77,1 %, skillnad 14,6 punkter. Ingen kurs och ingen avkastning är läst.

## Rättelse av min förra rapport
**MCX var inte en fond.** I händelsen är MCX McorpCX, ett litet OTC-bolag med CIK 1535079. Sharadars MCX är Medley Capital, ett annat bolag som återanvände symbolen. Min förra diagnos byggde på symbolen och blev därmed fel. Rättelsen gäller [E12_DATA_PURCHASE_REVIEW.md](E12_DATA_PURCHASE_REVIEW.md) och beslutsloggen den 10 november. Händelsens pris, 7 500 dollar, är dessutom ett skrivfel i SEC-filen och skulle ha fallit bort i det användbara urvalet.

## De 15 missarna
Handelsplatsen är bedömd från SEC-dokument före signalen, med G2-reglerna. Identiteten är prövad på värdepappersnivå.

| Symbol | Bolag | Klass | Belägg |
|---|---|---|---|
| CUK | Carnival plc | **Identitetsfel** | Sharadar knyter CUK till Carnival Corp:s CIK. Aktien finns med egen rad |
| WRK | WestRock (2015) | **Identitetsfel** | Efter fusionen 2018 har Sharadar lagt hela serien under nya WestRocks CIK |
| CASI | CASI Pharmaceuticals | **Identitetsfel** | Nytt CIK efter flytten till Caymanöarna 2023. Raden har ENMD som tidigare ticker |
| KYN | Kayne Anderson MLP | **Fond, ej rörelsebolag** | N-CSR. Fondtabellen har den, men inte som stamaktie |
| GMZ | Goldman Sachs MLP Income | **Fond, ej rörelsebolag** | Samma |
| JUVF ×2 | Juniata Valley | **OTC, saknas** | 12(b) tom, Pink |
| BORT | Botetourt Bankshares | **OTC, saknas** | 12(b) tom |
| PBCE.OB | Peoples Bancorporation | **OTC, saknas** | OTCBB, 2,05 dollar |
| GTMM.OB | Guitammer | **OTC, saknas** | 0,04 dollar |
| MCX | McorpCX | **OTC, saknas** | Se rättelsen |
| FMBH | First Mid-Illinois | **OTC vid signalen** | 12(b) tom 2011. Sharadars serie börjar vid Nasdaq-noteringen 2014 |
| TRNF | Taronis Fuels | **Oklart, troligen OTC** | Ingen årsredovisning före signalen. 0,09 dollar |
| CVBT | CardioVascular BioTherapeutics | **Börsbolag som saknas** | Nasdaq-noterad vid börsintroduktionen 2005. 3,10 dollar |
| LCDX | Lucid Inc | **Börsbolag som saknas, eller OTC** | Nasdaq-introduktion december 2011, men 12(b) tom i årsredovisningen före signalen. 1,35 dollar |

**Slutsats:**
- **Identitetsfel** beror på att Sharadar flyttar en hel aktiehistorik till ett senare CIK. Därför räcker en koppling via CIK inte.
- **Verkligt saknade börsbolag** i det gamla provet är 1–2 av 96, båda under 5 dollar.
- **Det gamla provet drogs ur alla signaler,** även dem under 5 dollar och på OTC. Därför speglade det inte ett köpbart universum.

## De 96 med G2-reglerna, som diagnos
| Fryst spärr | G2-regler |
|---|---|
| 81 täckta | 84 täckta |
| 14 utan bolag hos leverantören | 11 utan värdepapper hos leverantören |
| 1 med kurser som börjar för sent | 1 |

Bland rörelsebolag med pris minst 5 dollar täcks alla 53 som var börsnoterade enligt regeln, och alla 4 som klassats oklara. **Detta är ingen ny spärr.** Det visar bara att missarna i den gamla spärren låg utanför ett köpbart universum.

## Identitetsfel och regelfel som upptäcktes i G2
| Fel | Upptäckt | Rättelse | Effekt |
|---|---|---|---|
| EDGAR skriver `10KSB`, regeln sökte `10-KSB` | Vid handläsning, före Sharadar | Stavningen tillagd i konfigurationen | 8 händelser fick rätt årsredovisning |
| **En tom 12(b)-rad efter mars 2007 togs som OTC** | Vid handläsning, före Sharadar | Varje OTC-klassning lästes för hand | **15 av 32 OTC-klassningar var börsbolag.** Många Nasdaq-bolag angav stamaktien under 12(g) långt efter 2006 |
| Ord om börser i en ledamots biografi tolkades som notering (Synergx) | Vid handläsning | Ett handbeslut, bekräftat av ett 25-NSE 2009 | Ingen |
| Avknoppning via 10-12B räknas inte som noteringsformulär | Vid handläsning | Två handbeslut (PM, EHAB) från formulär 10-12B | Ingen |
| **En relaterad ticker kunde ge fel aktieslag** (CUK matchade Carnival Corp) | I diagnosen, **efter** Sharadar | En exakt ticker går före en relaterad. Test tillagt | Strängare: 3 rader ändrade och 2 händelser blev saknade (SandRidge och NII, båda med nya aktier efter konkurs) |

**Slumpkontroll:** 40 slumpvalda klassningar som börsnoterade, avgjorda av 12(b)-raden, lästes för hand. Alla 40 var rätt.

## Missar i det nya urvalet
11 av 451 i huvuduniversumet. De flesta beror på strikta regler, inte på att data saknas.

| Orsak | Fall |
|---|---|
| Två aktieslag i samma symbolfält i insynsrapporten | Benihana `BNHN/BNHNA`, Baldwin & Lyons, Crawford |
| Namn eller CIK byttes efter signalen, så namnregeln faller | Apache (nu APA Corp), Encana (Ovintiv), HollyFrontier (HF Sinclair), Gannett, Cott, Toreador |
| Ny aktie efter konkurs eller avknoppning bär samma ticker | Hertz 2008 (gamla Hertz Global heter nu Herc), SandRidge, NII |

**Alla räknas som saknade.** Täckningen är därför snarare en nedre gräns.

## Vad metadata inte visar
- **Skarvade serier:** CCE och PNK har under en identitet ett senare bolags kurser efter 2010 respektive 2016. För våra innehavsfönster är kurserna rätt, men det måste kontrolleras i serien.
- **Fullständighet och justering** för split och utdelning går inte att se i metadata.
- **Avnoteringsavkastning** finns inte i `TICKERS`.

## Spårbarhet
- [Diagnos av de 96](../reports/e12_g2_first_gate_diagnostic.json), körning `edge-e12-g2-diagnostic`
- [Handbeslut](../config/edge_e12_g2_review.toml), 63 stycken med skäl
- [Klassning](../reports/e12_g2_classification.json)
