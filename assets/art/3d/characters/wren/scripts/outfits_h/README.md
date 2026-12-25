# Vestiti del Wren nuovo (scheletro H)

Dalla base 3D di Higgsfield al GLB del gioco. Un solo corpo, una sola testa e una sola coppia di mani; ogni vestito cambia solo la stoffa.
Gli script girano da una cartella di lavoro (`/home/user/work/n3d` per il vestito 1, `n3d2` per il 2): i percorsi in testa ai file vanno adattati. I file intermedi non sono nel repo.
Blender 5.3 (`blender -b -P script.py`), Python di sistema con numpy, scipy, numba e Pillow per le texture.

| Passo | Script | Cosa fa |
| --- | --- | --- |
| 1 | `comuni/exp.py`, `mkblend.py` | Base di Higgsfield in numpy e in .blend, alta 1,70 m |
| 2 | `giunti*.py`, `comuni/dita.py`, `mani.py` | Giunti misurati sulla base; mani prese dal corpo |
| 3 | `comuni/pesi.py` | Pesi sulle 53 ossa DEF, al massimo 4 per vertice |
| 4 | `pezzi.py`, `pezzi2.py`, `comuni/taglio.py` | Separa vestito, pelle, mani; polsini tagliati sul bordo misurato |
| 5 | `comuni/uvt.py`, `sovr.py` | UV e triangoli sovrapposti spostati in isole proprie |
| 6 | `cuoci.py`, `comuni/texel.py`, `stoffe*.py` | Rilievo dalla base e stoffe 4K disegnate nello spazio del corpo |
| 7 | `innesto2.py`, `nuca.py`, `capelli.py`, `comuni/testa_c.py` | Testa, nuca e capelli comuni |
| 8 | `accessori.py`, `ao.py` | Cintura, borsa con libro, boccette |
| 9 | `monta.py`, `comuni/usura.py` | Gola, scollo, fodera, pesi finali e seconda UV "Usura" per lo sporco delle terre |
| 10 | `comuni/pulisci.py` | Facce nulle, spigoli sciolti, isole rovesciate; scrive il GLB |
| 11 | `comuni/falda.py`, `esporta.py` | Pesi della falda sotto la cintura sfumati, poi il GLB finale |

Prove: `vestito2/gioco.sh` (12 animazioni in Forward+), `volto.sh` e `collo.sh` (primi piani).

Sporco delle terre: `../wren_land_wear.py`, modo `unrolled`. La seconda UV è l'angolo attorno al corpo (u) e l'altezza divisa per 1,8 m (v): una immagine per terra vale per ogni vestito.
