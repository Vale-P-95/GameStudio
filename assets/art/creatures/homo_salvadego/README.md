# Homo salvadego (Foreste): metodo fedele (D-051)

Uomo selvatico delle montagne, 2,1 m, coperto di pelo bruno-grigio, barba lunghissima, cintura di corda con mazzi
d'erbe, clava di legno chiaro nella mano destra.

| File | Cosa |
| --- | --- |
| `homo_salvadego.glb` | LOD0: corpo 88.402 tris + clava + 2 occhi = 89.106 tris, 2 materiali, texture 4K |
| `homo_salvadego_LOD1.glb`, `homo_salvadego_LOD2.glb` | 44.904 e 18.384 tris (con clava e occhi) |
| `homo_salvadego.blend` | i tre LOD, le tre clave (`*_Clava`, figlie del corpo) e gli occhi |
| `textures/T_Homo_Salvadego_BC.png` | base color proiettata dalle quattro viste |
| `textures/T_Homo_Salvadego_Occhi.png` | iride grigio-bruna #6E6150 |
| `scripts/01_clava_separata.py` | stacca la clava dal pugno in un oggetto suo, su tutti i LOD |

Evidenze: `production/qa/evidence/creature-pipeline/homo-salvadego-cuero-fedeli/` (confronto con le viste, primi
piani, volto in stile c, occhi vista/render, `homo_salvadego_colori.md`).

## Come è fatto

1. Tavola Seedream 4K (job 5bdad07a), quattro viste; base Hunyuan 3.1 Pro (job 98518118, 22 crediti), già dritta
   verso -Y.
2. Pipeline `tools/creature_pipeline/examples/homo_salvadego/homo_salvadego.toml` (90.000 tris, testa, mani e piedi
   protetti).
3. `project_reference.py` con le quattro viste (`--power 3`, visibilità per texel), `fix_roughness.py --floor 0.6`
   (media 0,34 → 0,74), `guard_projection.py --schiarite 10 --blur 1.5` (0,5% dei texel).
4. Croma della base color ridotta del 12% verso il grigio: il render era più saturo della vista in tutte le zone.
5. Clava: la base è un pezzo unico; le facce sotto il pugno (x < -0,30, z < 0,80, y < 0,02) passano in
   `homo_salvadego_Clava` con gli stessi attributi della mesh. Il taglio sta dentro la mano.
6. Occhi: `face_eyes.py --eyes "-0.0595,1.937;0.0307,1.9385" --eye-r 0.0125 --eye-depth 1.4`.
7. Export Godot e QA PASS sui tre LOD.
8. Volto (21/12, dopo la revisione della PR): `scripts/02_volto_ciocche_e_clava.py`. Base color rifatta in due
   passate (fianchi con `--power 6`, poi fronte e retro con `--power 3` sopra), poi:
   - riquadro del viso (|x| < 0,10, z 1,78-2,02, davanti) dalla sola vista di fronte (`--power 1`, copre anche i lati
     del naso): nel profilo il naso prendeva occhio e guancia dalla vista di lato e sembrava gonfio e sbavato;
   - ciocche: un texel della testa rivolto in avanti (o di lato nella metà anteriore) che ha altra mesh dietro di sé
     entro 10 cm è una ciocca davanti alla fronte o alla guancia: riprende il colore della base Hunyuan (capelli);
   - la clava tiene la base color della prima consegna; croma −12% come prima.

## Scostamenti onesti

- **Ciocche sul viso:** ora color capelli. Restano visibili come forma: la base Hunyuan ha ciocche sottili davanti
  agli occhi e sulle guance, e nel profilo la guancia è attraversata da ciocche (geometria, non colore).
- **Naso:** colore e disegno dal fronte; la forma resta quella della base, più tonda di profilo che nel disegno.
- **ΔE00** (21/12): pelle 1,1, barba 1,0, pelo del torso 2,1, cintura 1,9, mano 3,7, clava 2,8, pelo delle gambe 3,4,
  piedi 4,0.
- LOD0: 3 coppie di facce dorso a dorso nascoste (avviso QA, non errore).
