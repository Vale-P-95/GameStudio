# Wren su piano, scalini e rampe

Prova a sé, fuori dal gioco: Wren nuovo cammina su un percorso con sei scalini in salita e sei in discesa (16,5 x 32 cm) e due rampe a 14 gradi, e la scena misura a ogni fotogramma quanto lo scarpone entra nel terreno.

- `boot_guard.gd`: ultimo controllo degli scarponi, da mettere nello scheletro subito dopo `FootPlanter`. Piega la punta e alza la caviglia di quanto serve.
- `passo.gd`: percorso, misura e fotogrammi. Dopo `--`: `nudo` (senza piedi a terra), `misure` (suola nuova), `guardia` (con BootGuard), `foto=cartella`.
- `suola.json`: punti della suola letti dal modello.

Per lanciarla servono, accanto a questi file, `cammina.glb` (nei file del progetto, `wren/camminata/`), `src/gameplay/player/foot_planter.gd` e `src/rendering/drawn_ground.gd` della PR 889; per le foto anche le texture in `testa/` (vedi `prototypes/volto-materiali/`).

| Configurazione | Scale in salita | Scale in discesa | Rampa in discesa |
|---|---|---|---|
| Senza piedi a terra | fino a 177 mm in tutto il percorso, 26-40% dei fotogrammi oltre 5 mm | | |
| FootPlanter, suola nuova | 60 mm | 71 mm | 32 mm |
| Con BootGuard | 26 mm, meno dell'1% dei fotogrammi | 22 mm, 3% | 1,8 mm, nessuno |
