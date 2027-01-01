# Vestiti di Wren sul corpo nuovo: camicia, calzoni, farsetto e giacca

Dal corpo approvato (D-122) a quattro capi separati, con forme correttive proprie. I primi tre sono approvati da Valerio (D-127), la giacca anche (D-130); non sono nel gioco. Il farsetto accorciato aspetta il suo parere. [Piano](../../../../design/art/wren-vestiti-piano.md), [come funziona](../../../../docs/tecniche/wren.md#camicia-e-calzoni-da-stoffa-simulata).

## Che cosa serve

- Python con `bpy` 5.3.1, numpy, scipy, scikit-image, numba, opencv, pillow; il pacchetto `anny` 0.6.2 solo per rifare il colore del corpo.
- Una cartella di lavoro con i dati di `/mnt/project-files/wren/corpo-nuovo/completo/` e, in `ve/`, quelli di `/mnt/project-files/wren/vestiti-nuovi/dati/`. Gli script leggono e scrivono nella cartella da cui si lanciano.

## Ordine

Prima i calzoni, poi la camicia che ci cade sopra, poi il farsetto (`farsetto`), che poggia su tutti e due, per ultima la giacca (`giacca`), che poggia sul farsetto. Dopo avere cambiato l'orlo del farsetto si rilancia `04_cuci.py` anche per i calzoni, che rientrano sotto di lui. Se cambia uno strato, si rifanno quelli sopra. Eccezione del 1/1/2027: alzando l'ascella della camicia il farsetto è rimasto quello approvato, perché quello rifatto a riposo era diverso di meno di 4 mm e apriva un foro al fianco da accosciato.

| Comando | Che cosa fa | Scrive |
| --- | --- | --- |
| `01_forma.py <capo>` | superficie larga attorno al corpo, tagliata agli orli, a quadrati regolari | `ve/<capo>_forma.npz` |
| `02_cade.py <capo> riposo` | la stoffa cade con il corpo fermo | `ve/<capo>_riposo.npz` |
| `02_cade.py <capo> <forme>` | la stoffa in ogni posa correttiva | `ve/pose/` |
| `03_accorda.py <capo> [giri]` | accorda le pieghe fra loro finché la pelle non buca, e misura; 14 giri, per la camicia 18, per il farsetto 5, per la giacca 9 | `ve/<capo>_forme.npz` |
| `03b_piega_anca.py` | solo camicia, dopo il suo 03: da accosciato fa ponte sulla piega dell'anca e i calzoni non la bucano | `ve/camicia_forme.npz` |
| `03c_accorcia.py .949` | solo farsetto, dopo il suo 03: alza l'orlo lungo la stoffa (.949 come la tavola, .916 per 5 cm) | `ve/farsetto_*.npz`, copie `farsetto_lungo_*` |
| `04_cuci.py <capo>` | spessore, risvolti, lacci, UV e texture | `ve/<capo>_gioco.pkl`, `texture/` |
| `VESTITI=camicia,calzoni,farsetto,giacca ../corpo-nuovo/16_gioco.py` | personaggio per Godot con i capi, senza la pelle sempre nascosta | `gioco/wren_corpo.glb` |
| `05_tavole.py <cartella>` | tavola approvata, prima e dopo affiancati; legge da `/tmp` le foto elencate in testa allo script, fatte da `aiuti/farsetto/finale.sh` | la cartella indicata |

`base.py` carica corpo e pesi, `stoffa.py` contiene la simulazione, `capo.py` calcola il capo come farà il gioco.

Progetto di prova per Godot, script delle foto, modello e texture sono in `/mnt/project-files/wren/vestiti-nuovi/`. Laccio e cintura dei calzoni sono un pezzo a parte (`wren_calzoni_laccio`): sotto la camicia va nascosto, altrimenti la buca. Con la giacca si spengono anche `wren_camicia_maniche` e `wren_farsetto_sotto`; i suoi file e gli script delle foto sono in `vestiti-nuovi/giacca/`. Anche `wren_camicia_sotto`, la camicia coperta dal farsetto, si nasconde quando il farsetto è indossato. Le foto si fanno con `prova-godot/aiuti/foto.sh`, al massimo due Godot insieme. La ruvidezza del volto corretta al naso è `texture/volto_rugosita.png` negli stessi file.
