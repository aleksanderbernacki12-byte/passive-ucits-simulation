# E17-D2: rättelse av K4-utvärderingen (tillägg v1)

**Rättelsen visar att K4 faller även i den automatiska utvärderingen. Med läsningen "undertecknat avtal" ligger 1 av 53 beslutstider före avtalet. Med läsningen "offentligt kontantbud räcker" är 5 av 53 (9,4 %) mer än fyra handelsdagar sena. D2:s beslut står kvar: FURTHER DATA VALIDATION REQUIRED, K4 föll.** Rättelsen är inte ett belägg för att D2 klarades och ändrar inga gränser.

| | |
|---|---|
| Version | `e17-d2-k4-amendment-v1`, 2026-11-15 |
| Kommando | `edge-e17-d2-k4-amendment` |
| Resultat | `reports/e17_d2_k4_amendment_v1.json` |
| Indata | De hashade svarskopiorna i `reports/e17_d2_blind_answers/` (kontrollsummorna prövas före körningen), `reports/e17_d2_blind_review.json`, utslagen i `config/edge_e17_d2_blind_resolution.toml` och handdatum för avtalen i `config/edge_e17_d2_k4_amendment.toml` |
| Oförändrat | `reports/e17_d2_blind_review.json`, `summarise()` och D2:s beslutsdokument. Den ursprungliga rapporten går fortfarande att återskapa exakt |

## Felet
`compare_case()` mätte tiden bara när både granskaren och B tog med affären. Förregistreringen (`K4_timing` i `config/edge_e17_d2.toml`) gäller alla provets affärer i B. Sju B-affärer föll därför bort ur nämnaren utan att det syntes, och K4 visade `passed: true` för 45 fall. Felet reproduceras i `test_regression_frozen_k4_skips_b_deals_the_reviewer_excluded`.

## Den rättade utvärderingen
Varje provfall får en status. Inget fall tas bort.

| Status | Innebörd | I nämnaren |
|---|---|---|
| `correct` | Beslutstiden ligger samma dag eller högst fyra handelsdagar efter referensen | Ja |
| `incorrect_before` | Beslutstiden ligger före referensen | Ja, fäller K4 |
| `incorrect_late` | Mer än fyra handelsdagar efter referensen | Ja, räknas mot 5 % |
| `missing` | Inget referensdatum finns | Ja, fäller K4 |
| `not_comparable` | Referensen gäller något annat än läsningen kräver, till exempel granskarens datum för ett förslag när läsningen kräver avtalet och inget handdatum finns | Ja, fäller K4 |
| `eligibility_disagreement` | Affären ligger i B men utslaget sade att den inte hör hemma, eller tvärtom | Ja om den ligger i B. Räknas i K3, inte som tidsfel |
| `out_of_b` | Både granskaren och B utesluter affären | Nej, K4 gäller bara B |

**Två läsningar** utvärderas alltid båda:
- **`signed_agreement`:** referensen är det första offentliggörandet av det undertecknade avtalet. Handdatum används för de sju fall där granskarens datum gällde ett förslag.
- **`any_public_cash_offer`:** referensen är granskarens första offentliga datum, även när det gällde ett förslag.

`missing` och `not_comparable` fäller K4. Det är strängare än den ursprungliga koden, som tyst hoppade över dem.

## Utfall på D2:s 60 fall
| Status | `signed_agreement` | `any_public_cash_offer` |
|---|---:|---:|
| correct | 51 | 47 |
| incorrect_before | **1** (China XD) | 0 |
| incorrect_late | 0 | **5** (Landry's, China Advanced Construction, Harbin Electric, Optical Communication Products, EMC Insurance) |
| missing, not_comparable | 0 | 0 |
| eligibility_disagreement | 1 (Hutchinson) | 1 |
| out_of_b | 7 | 7 |
| **Nämnare** | **53** | **53** |
| Andel sena | 0 % | **9,4 %** mot gränsen 5 % |
| **K4** | **Föll** | **Föll** |

**En liten skillnad mot granskningsrapporten:** handräkningen i [E17_D2_INDEPENDENT_REVIEW.md](E17_D2_INDEPENDENT_REVIEW.md) gav 5 av 52. Där räknades Hutchinson bort, eftersom utslaget sade att den inte hör hemma. Den rättade koden behåller den i nämnaren som `eligibility_disagreement`, enligt kravet att inget fall tas bort. Slutsatsen är densamma.

## Tester
`tests/test_edge_e17_blind.py`: regressionen ovan, ett fall med alla statusar och båda läsningarna, och ett fall där ett saknat datum fäller K4. Alla tester är syntetiska.
