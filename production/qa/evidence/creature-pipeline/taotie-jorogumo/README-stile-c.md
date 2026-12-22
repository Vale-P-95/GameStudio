# Taotie e Jorōgumo: render in stile C (22/12/2026)

| File | Cosa |
|---|---|
| `<id>_c_34.jpg`, `<id>_c_laterale.jpg`, `<id>_c_stillmere.jpg`, `<id>_c_scala.jpg` | figura intera in stile C, contorno seppia sottile, con Wren di 1,70 m nella scala |
| `<id>_c_volto_fronte.jpg`, `<id>_c_volto_34.jpg` | primi piani in stile C, senza contorno sul viso |
| `<id>_clay_volto_*.jpg` | stessi primi piani in clay, cioè la sola forma |
| `<id>_in_gioco_cedar_deep.jpg`, `<id>_in_gioco_stillmere.jpg` | scatti in Godot sul PC di Valerio, con Wren accanto (`tools/godot/creature_ingame_shots.gd`) |

Comandi (in cloud con EEVEE): `style_c_render.py -- taotie render --face-mode davanti --face 0.4 --face-z 0.47 --viso-senza-contorno --human`
e `style_c_render.py -- jorogumo render --face-mode davanti --face 0.4 --face-z 0.37 --el34 15 --viso-senza-contorno --human`.

## Cosa si vede

- Taotie: occhi modellati puliti, senza aloni; motivi a spirale e zanne leggibili. Al centro della faccia corre la fessura verticale, dalla fronte al muso: è voluta, il volto è diviso in due metà che possono aprirsi (scheda e tavola).
- Jorōgumo: volto della donna pulito, occhi chiusi come nella base; gli otto occhi del ragno sul davanti dell'addome sono neri e lucidi. Le zampe gialle e nere hanno una sola tinta per segmento.
- In gioco: maschera del Taotie e volto della Jorōgumo si leggono accanto a Wren in tutti e due i mondi. Il primo piano automatico della Jorōgumo punta al corpo di ragno, non al volto: per il volto fanno fede i render.
