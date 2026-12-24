# Pezzi nuovi del kit: un file per terra e tema

`build.py` carica da solo ogni file `.py` di questa cartella, in ordine di nome. Così due lavori non toccano mai lo stesso file. `build.py` non si modifica più per aggiungere pezzi: il suo elenco è chiuso, perché il posto di un pezzo decide il suo seme.

## Un file nuovo

Nome `<terra>_<tema>.py`, per esempio `narrows_saline.py`:

```python
"""Saline dei Narrows (tavola ...)."""

def coast_salt_rake(R):
    mb = MB(); ...
    return mb, [((-.5, -.2, 0), (.5, .2, 1.4))]

PIECES = {"coast_salt_rake": coast_salt_rake}
```

- Le primitive del kit (`MB`, `plank`, `box`...) sono già disponibili, senza import.
- Il seme di ogni pezzo viene dal suo nome: aggiungere altri pezzi o altri file non lo cambia.
- Il prefisso del nome sceglie la terra, come sempre (`LAND` in `build.py`).
- Se il file ridefinisce una funzione già usata da altri, o un pezzo già presente, `build.py` si ferma e dice quale: basta cambiare nome. Prima succedeva in silenzio e cambiava i pezzi degli altri.

## Spostare un pezzo da un ramo aperto

1. Unire main tenendo il `build.py` di main: `git checkout origin/main -- tools/blender/village_kit/build.py`.
2. Spostare il proprio file: `git mv tools/blender/village_kit/<file>.py tools/blender/village_kit/pieces/<terra>_<tema>.py`.
3. In fondo al file scrivere `PIECES = <il proprio dizionario>`.
4. Se i modelli sono già stati approvati, aggiungere `SEED_FROM = <numero>`, il seme che aveva il primo pezzo (i successivi seguono di uno in uno): il risultato resta identico.
