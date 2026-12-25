# Gesti di lavoro dei paesani

Gesti scritti come curve in Python sullo scheletro del manichino, partendo dalle pose vere di
`villager_anims.glb` (piedi, respiro e passo restano quelli). Servono solo numpy, scipy e Pillow.

```bash
python3 export.py check              # controlla tutti i gesti
python3 export.py                    # scrive villager_work_anims.glb e work_clips.json
python3 preview.py foglio.png Knead --figure market_woman --box 0,0.42,0.45,0.9,0.84,0.5
```

| File | Contenuto |
|---|---|
| `rig.py` | Scheletro, curve (`keys`), posa (`Pose`) e `Gesture` |
| `carry.py`, `rest.py` | Portare, sollevare e posare (davanti, in spalla, di lato, `Staff_Take` e `Staff_Set` per un attrezzo lungo); pause e piccoli gesti |
| `bench.py` | Lavori in piedi a un banco |
| `ground.py`, `hang.py` | Lavori a terra con un manico lungo; in alto, corde e argani |
| `craft.py` | Mestieri da seduti e lavori con attrezzi a due mani |
| `export.py`, `preview.py` | Esportazione con controlli; fogli di anteprima senza Godot |

Spazio: metri, Y in alto, la figura guarda +Z e la sua sinistra è +X. Il manichino è alto circa
1,80 m; in gioco i fianchi si scalano sulle gambe di ogni figura.

## Un gesto buono

1. **La mano tocca il lavoro in un momento preciso**, `at`: lì il gioco sposta le mani sul punto
   vero (`touch` nel JSON del paese), entro 0,4 m. Il punto del gesto deve quindi essere dove sta
   di solito quell'oggetto: banco 0,85 m, corda stesa 1,65 m, terra 0,0 m davanti ai piedi.
2. **Si lavora con tutto il corpo**: anche, schiena e spalle partono prima della mano e arrivano
   dopo. Il peso passa da un piede all'altro (`move_hips`, poi `plant`), la testa segue il lavoro.
3. **Tre tempi**: caricamento lento, azione decisa, assorbimento. Mai seno puro, mai due colpi
   identici: un ciclo contiene 2-4 colpi un po' diversi e una pausa vera (guarda, sistema, respira).
4. **Durata**: cicli da 4 a 9 secondi, così la ripetizione non si nota.
5. **Con due mani sull'attrezzo** la sinistra segue il manico: si calcola dall'attrezzo tenuto
   nella destra, mai a parte.
6. Niente che attraversa il corpo, gomiti mai rovesciati (il `pole` è dietro e fuori), polsi
   naturali. I piedi non scivolano: alla fine si chiama sempre `plant`.

**Clip della libreria comune usate per lavorare** (`Hammer`, `Saw`, `TreeChopping`...): il momento
del contatto si scrive in `COMMON` di `export.py`. `speed` rallenta quelle nate per altro.

**Carichi in spalla:** durante `Shoulder_Lift` e `Shoulder_Set` il carico segue le mani, gira da
traverso a lungo il corpo e solo alla fine passa alla spalla. I tempi stanno in due posti che devono
restare uguali: `shoulder_lift` e `shoulder_set` in `carry.py`, `ROLL`, `SWING`, `LAND` e `DOWN` in
`src/gameplay/villagers/villager_hands.gd`.

Attrezzi in `assets/art/3d/props/village_tools/<nome>/<nome>.glb`: origine dove stringe la mano,
manico lungo +Y, parte frontale verso +Z. `tip` è la distanza dal pugno alla parte che lavora.
