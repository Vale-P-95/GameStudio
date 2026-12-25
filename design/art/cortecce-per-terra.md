# Cortecce per terra

Richiesta di Valerio del 25/12/2026: cortecce tridimensionali, pulite e verosimili, **diverse per ogni ambiente e di più tipi dentro ogni ambiente**. Le specie vengono dalle tavole `assets/art/concept/variety-2026-12-24/*-2-alberi.jpg` (da approvare) e dagli alberi già nel gioco.

Come si fanno: [tools/art/bark/README.md](../../tools/art/bark/README.md). Vista d'insieme: [27 cortecce](../../production/qa/evidence/cortecce/27-cortecce.jpg).

**Stato.** *Nel gioco*: texture nel repository e albero rifatto. *Ricetta*: la corteccia esiste e si genera in pochi secondi; la texture entra nel repository quando si rifà il suo albero, per non occupare memoria a vuoto.

## Cedar Deep: fibre lunghe, rosso e umido

| Corteccia | Specie ed età | Muschio | Umidità | Danni | Alberi | Stato |
|---|---|---|---|---|---|---|
| `cedar_giant` | cedro rosso, antichissimo | piede e solchi, a chiazze | media | capi sfilacciati | `cedar_giant_a` (poi `_b`, `cedar_great`) | nel gioco |
| `cedar_column` | cedro rosso, adulto | piede | media | nessuno | `cedar_column_a` (poi `_b`, `cedar_a/b`, `cedar_wide_a/b`) | nel gioco |
| `cedar_mossy` | cedro vecchio e grigio | molto, più licheni | alta | strisce mancanti | da assegnare: tronchi caduti, `cedar_root_*` | ricetta |
| `cedar_young` | cedro giovane | quasi niente | bassa | riccioli sottili | `cedar_young_a` | ricetta |
| `cedar_burnt` | cedro bruciato | niente | secca | carbone a chiazze | cedro cavo della tavola, zona di Humbaba | ricetta |
| `hemlock` | abete canadese, adulto | poco | media | scaglie piccole | abeti giovani sul tronco caduto | ricetta |

## Stillmere: grigio oliva, licheni e bagnato

| Corteccia | Specie ed età | Muschio | Umidità | Danni | Alberi | Stato |
|---|---|---|---|---|---|---|
| `alder_marsh` | ontano, adulto | sopra i rami e sulle radici | alta | crepe basse, licheni chiari | `alder_high_a` (poi `_b`, `alder_a/b`, `lean`, radici) | nel gioco |
| `willow_marsh` | salice, vecchio | a ciuffi | alta | creste intrecciate, nodi | `alder_tall_a` (poi `_b`, `willow_*`) | nel gioco |
| `swamp_cypress` | cipresso di palude, vecchio | piede | molto alta | nessuno | cipresso della tavola | ricetta |
| `birch_dead` | betulla morta | poco | alta | strappi e buchi | betulla con i funghi della tavola | ricetta |

## Hollow Plains: bruno caldo, secco, creste consumate

| Corteccia | Specie ed età | Muschio | Umidità | Danni | Alberi | Stato |
|---|---|---|---|---|---|---|
| `oak_plains` | quercia, adulta | piede, poco | bassa | spacchi profondi | `oak_a` (poi `_b`, `oak_tall_*`, `oak_small_a`) | nel gioco |
| `oak_dry` | quercia monumentale | quasi niente | secca | sbiancata dal sole | `oak_great_a` (poi `oak_bent_a`, `dry_a`) | nel gioco |
| `poplar_banner` | pioppo, giovane | niente | bassa | rombi scuri | `poplar_banner_a` | ricetta |
| `thorn_plains` | biancospino, vecchio | niente | secca | ritorta dal vento | spino della tavola | ricetta |

## Eight Vales: contrasti forti, rossi e viola

| Corteccia | Specie ed età | Muschio | Umidità | Danni | Alberi | Stato |
|---|---|---|---|---|---|---|
| `pine_vales` | pino di rupe, vecchio | niente | media | placche a gradini | pini di rupe | ricetta |
| `maple_vales` | acero, adulto | niente | media | si sfoglia, arancio sotto | `maple_shadow_a` | ricetta |
| `ginkgo_vales` | ginkgo, vecchio | poco | media | creste lunghe | ginkgo della tavola | ricetta |
| `cherry_vales` | ciliegio e mandorlo | poco | media | anelli orizzontali | `almond_blossom_a` | ricetta |

## Narrows: sale, vento e sole

| Corteccia | Specie ed età | Muschio | Umidità | Danni | Alberi | Stato |
|---|---|---|---|---|---|---|
| `pine_coast` | pino di costa, adulto | niente | secca | sbiancata dal sale | pini di costa | ricetta |
| `juniper_cliff` | ginepro, vecchio | niente | secca | nastri a spirale | `juniper_cliff_a` | ricetta |
| `fig_wall` | fico, adulto | niente | bassa | nodi e pieghe | fico dei muri, `fantree_a` | ricetta |

## Floe: gelo, chiari freddi e legno morto

| Corteccia | Specie ed età | Muschio | Umidità | Danni | Alberi | Stato |
|---|---|---|---|---|---|---|
| `birch_ice` | betulla dei ghiacci | niente | gelata | fogli arricciati | betulle del Floe | ricetta |
| `pine_frost` | pino, adulto | niente | gelata | brina sulle placche | `pine_frost_a` | ricetta |
| `driftwood` | legno portato dal mare | niente | secca | senza corteccia, spaccato | legni di riva | ricetta |

## Scrivenhold: alberi di città, grigio viola

| Corteccia | Specie ed età | Muschio | Umidità | Danni | Alberi | Stato |
|---|---|---|---|---|---|---|
| `linden_city` | tiglio, adulto | niente | pioggia | nessuno | `linden_lantern_a` | ricetta |
| `plane_city` | platano, adulto | niente | pioggia | macchie che si staccano | viali | ricetta |
| `knotted_city` | tiglio potato, vecchio | poco | pioggia | nodi delle potature | tiglio nella ringhiera rotta, spalliere | ricetta |

Bambù, glicine, felci e palme non hanno una corteccia di questo tipo: restano fuori da questa lista.
