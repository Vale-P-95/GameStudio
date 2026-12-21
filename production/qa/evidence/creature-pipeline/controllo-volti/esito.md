# Controllo dei volti delle vecchie creature (21/12/2026)

Le creature sono quelle su main al commit b7d35f0. Per ognuna c'è il primo piano del volto, di fronte e di 3/4, a
1600 px:
- in stile C con il contorno seppia;
- senza contorno sul viso (`--viso-senza-contorno`), per vedere la texture nuda.

Accanto c'è il concept. Il renderer è `style_c_render.py` del branch claude/creature-render-in-gioco, con in più
`--face-el` per alzare la camera sulle creature piatte.

Le tavole sono `<id>_volto.jpg`; il riassunto è `../controllo-volti-2026-12-21.jpg`.

"Origine del volto" dice da dove viene la texture del viso, secondo il README della creatura o della sua cartella concept.

| Creatura | Esito | Dove | Origine del volto |
|---|---|---|---|
| anguana | ridipintura sovrapposta | naso e bocca sdoppiati (una seconda bocca dipinta sotto il labbro, ombra di naso sulla guancia), macchie chiare sulle guance | proiezione delle quattro viste del concept |
| basajaun | ridipintura sovrapposta e ciocche | macchie chiare sopra e attorno agli occhi, ciocche scure sulla fronte; la testa è girata di 35°, nella vista "fronte" si vede di lato | proiezione delle viste, poi volto riproiettato lungo la testa girata (giro del 21/12) |
| bonnacon | a posto | il muso è coperto dal ciuffo come nel concept, niente aloni | modello e texture della prima pipeline in Blender, niente proiezione |
| cuero | occhi doppi | macchie rosse dipinte sotto gli occhi modellati, lungo il bordo davanti vicino alla bocca; gli occhi rossi del concept stanno più in alto | proiezione delle viste e 4 occhi modellati |
| curupira | a posto | occhi modellati allineati all'arcata, niente aloni | dalla base (bake della texture Hunyuan), occhi modellati |
| hodag | altro | chiazza chiara, quasi bianca, sulla tempia destra vicino al corno; il resto del muso è pulito | dalla base, nessun ritocco |
| humbaba | aloni attorno agli occhi | anello rosso attorno a entrambi gli occhi, più largo dell'iride; il concept ha occhi rossi ma non l'alone | dalla base (bake), volto protetto nella riduzione |
| kappa | altro | ciocca scura di capelli che scende sopra l'occhio sinistro; occhi e becco puliti | dalla base, nessun ritocco |
| kelpie | ridipintura sovrapposta | fascia chiara semitrasparente sul muso, tra gli occhi e le narici, sopra la briglia | proiezione delle quattro viste del concept |
| khodumodumo | a posto | bocca e occhietti puliti | dalla base (bake) |
| leshy | a posto | occhi modellati verdi al posto giusto, solo un'ombra scura naturale attorno | dalla base (bake), occhi modellati |
| orochi | a posto (a questa distanza) | otto teste con occhi rossi dipinti, niente aloni visibili; ogni testa è piccola nel primo piano | dalla base (bake), nessun ritocco |
| tarantasio | a posto | muso giallo e barbigli puliti | dalla base (bake) |
| squonk (versione vecchia) | a posto | occhi modellati, occhiaie e lacrime come nel concept | dalla base (bake), occhi modellati, lacrime piatte; la versione nuova è nella PR 291 |

## Riepilogo

- **Da rifare:**
  - anguana, basajaun, cuero e kelpie hanno il volto proiettato dal concept, e su tutte e quattro la proiezione lascia
    segni (sdoppiamenti, aloni, fasce sovrapposte);
  - humbaba ha un alone rosso che viene dalla base.

  Per la regola "volto dalla base" la strada è rigenerare la base con volto libero, poi la pipeline senza proiezione.
- **Da valutare:** hodag (chiazza chiara alla tempia) e kappa (ciocca sull'occhio). Sono difetti piccoli e vengono
  dalla base.
- **A posto:** bonnacon, curupira, khodumodumo, leshy, orochi, tarantasio e squonk (vecchio).
