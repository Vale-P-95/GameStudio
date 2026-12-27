# Addon di Blender provati (25/12/2026)

I sorgenti non stanno nel repository: `fetch.sh` li scarica a un commit fissato, fuori dal progetto.
Sono strumenti di lavoro, nulla di loro entra nel gioco.

| Addon | Versione fissata | Licenza | Blender | Parere |
|---|---|---|---|---|
| [Flow](https://github.com/festivities/Flow) | 1.4.1, `ad03a3e` (20/08/2026) | GPL-3.0-or-later | 4.4+ | **Tenere** per code, stendardi, mantelli, rampicanti |
| [Ucupaint](https://github.com/ucupumar/ucupaint) | 3.0.2, `0ef2341` (15/11/2026) | GPL-3.0-or-later | 4.2+ | **Solo per ritocchi a mano** nell'interfaccia |
| [HairMesh](https://github.com/riel-gab/hairmesh) | v1.2.0, `f7187de` (05/12/2026) | GPL-3.0-or-later, icone CC0; logo e documentazione esclusi | 5.1+ | **Non adottare ora** |

Tutti e tre sono gratuiti. La GPL riguarda gli addon, non i modelli e le texture che ci si fanno.

```bash
tools/blender-addons/fetch.sh            # scarica in ~/.cache/gamestudio/blender-addons
```

Per usarli nell'interfaccia: comprimere la cartella scaricata (per HairMesh la sottocartella `hairmesh/`) e installarla da
Edit, Preferences, Get Extensions, Install from Disk.

## Cosa si è letto del codice

- **Flow**: circa 2.000 righe. Scrive e cancella solo i propri preset. Nessuna rete, nessun `exec`. Usa driver con espressioni, da cuocere prima di esportare.
- **Ucupaint**: circa 77.000 righe, **non lette tutte**. Cercati rete, processi, `eval`/`exec` e cancellazioni. Usa la rete per aggiornarsi da solo (`addon_updater.py`) e per l'elenco dei sostenitori (`credits_ui.py`), solo se Blender ha "Allow Online Access" attivo: tenerlo spento, altrimenti può cambiare versione.
- **HairMesh**: cercate le stesse cose. Nessun processo né download; cancella solo un proprio file temporaneo.

## Flow

Sulla coda del bonnacon (clip Idle) aggiunge un'onda che parte dalla base e arriva alla punta.
L'effetto è visibile ma modesto, perché la coda oscillava già di lato. Rende di più su catene ferme o rigide.
Il risultato cotto coincide con l'anteprima e sopravvive all'esportazione in GLB (differenza 0).

**Attenzione:** con i valori predefiniti il loop salta (punta spostata di 30 cm fra fine e inizio).
La frequenza per la durata della clip deve dare un numero intero. `flow_sway.py` lo fa da solo:

```bash
python tools/blender-addons/flow_sway.py assets/art/creatures/bonnacon/bonnacon_rigged.glb /tmp/prova.glb --bones tail_ --action Idle
```

Provato su bonnacon e kelpie. Scrive una copia con la sola clip cotta: per portarla nel gioco va fatto passare dalla pipeline della creatura.

![Flow](../../docs/ricerche/skill-video-e-addon/prove-addon/flow_bonnacon_idle.jpg)

## Ucupaint

Sulla texture del muro in pietra: strato di muschio con maschera a rumore, cotto in un PNG. Funziona anche senza interfaccia, con tre accorgimenti:

- serve un `temp_override` su un'area 3D della finestra;
- l'immagine si apre con `wm.y_open_image_as_layer(file_browser_filepath=...)`;
- si cuoce con `wm.y_bake_all_targets()` (`y_bake_channels` è disattivato).

Il risultato è piatto: copre le pietre invece di seguirne le forme, e la maschera a rumore non si ripete senza giunture.
Da codice si ottiene lo stesso con i nodi di Blender. Il suo vantaggio è dipingere a mano i livelli.

![Ucupaint](../../docs/ricerche/skill-video-e-addon/prove-addon/ucupaint_muro.jpg)

## HairMesh

Su una copia di Wren (il modello del gioco non è stato toccato): ciocche generate da codice come file `.hairmesh`, importate e convertite senza interfaccia.
La mesh è pulita (972 quadrangoli su 1.050 facce), ma le ciocche stanno sopra i capelli attuali, che fanno parte dell'unica mesh di Wren, e sono **peggiori di quelli che ha oggi**.
È uno strumento da disegno a mano: potrebbe servire a chi modella i capelli dei paesani nell'interfaccia, non a generarli da codice.

![HairMesh](../../docs/ricerche/skill-video-e-addon/prove-addon/hairmesh_wren.jpg)
