# Corpo nuovo di Wren: maglia, ossa e pieghe a corpo nudo

Dal modello Tripo senza vestiti (D-113) a un corpo con maglia ordinata, scheletro con i nomi del gioco e pieghe corrette. In attesa del giudizio di Valerio sulle [pieghe](../../../../docs/stato/wren.md). Testa, mano definitiva e vestiti non ci sono.

## Che cosa serve

- Python con `bpy` 5.3.1, numpy, scipy, pillow.
- Il pacchetto `anny` 0.6.2 (CC0: corpo MakeHuman) estratto in `anny/` nella cartella di lavoro, oppure la variabile `ANNY`.
- `/mnt/project-files/wren/corpo-nuovo/`: modello Tripo e viste approvate.

Gli script leggono e scrivono nella **cartella da cui si lanciano**. I risultati intermedi sono già pronti in `/mnt/project-files/wren/corpo-nuovo/pieghe/strumenti/dati/`: copiandoli lì si riparte da qualunque passo.

## Ordine

| Script | Che cosa fa | Scrive |
| --- | --- | --- |
| `00_tripo.py` | unisce i punti del modello Tripo, lo gira e lo porta a 1,804 m | `tr.npz` |
| `01_posa.py`, `01b_dita.py` | porta il corpo MakeHuman nella posa e nelle lunghezze di Tripo | `posa.npz`, `mano_ossa.npz` |
| `02_avvolgi.py` | stende la maglia sulla superficie, senza copiare vene e solchi fini | `avv0.npz`, `avv1.npz` |
| `03_volumi.py` | riporta larghezze e spessori alle viste della serie A | `vol.npz` |
| `04_giunture.py` | centri e assi delle articolazioni | `giunture0.npz` |
| `05_simula.py zona posa...` | forma della carne in ogni posa (`gomito`, `ginocchio`, `spalla`, `anca`, `polso`) | `sim/` |
| `06_pesi.py` | pesi, al massimo quattro ossa per punto | `pesi.npz` |
| `07_correzioni.py` | forme correttive, con la spalla corretta sulla serie T | `corpo.npz` |
| `colore.py` | colore provvisorio dalla texture di Tripo | `colore.npy` |
| `08_blender.py` | file di Blender, riaperto e confrontato con il calcolo | `fuori/*.blend` |
| `09_tavole.py tavola riga`, `monta.py` | immagini per il giudizio | `tav/`, `fuori/` |
| `10_confronto.py tripo\|nuovo\|t\|monta` | vista approvata, prima e dopo | `fuori/0-confronto.jpg` |
| `misura.py`, `sagoma_t.py` | volume, compenetrazioni, contorno a braccia aperte | a video |

`gioco.py` calcola il corpo come farà il gioco (pesi lineari più correttive); `pose.py` contiene le pose di prova; `ossa.py`, `carne.py`, `maglia.py`, `mh.py`, `vedi.py` sono parti comuni. Le simulazioni usate sono quelle presenti in `dati/sim/`: il nome del file è `zona_posa`.

`00_tripo.py` e `01b_dita.py` sono stati scritti alla fine e rifanno gli stessi dati al numero esatto. Il percorso intero, da zero in una volta sola, non è stato rilanciato.
