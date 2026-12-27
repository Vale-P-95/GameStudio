# Controllo degli accessi: scale, porte, pavimenti, edifici sospesi

Prova in tutte e sette le terre che gli edifici si possano usare da fuori. Guarda ciò che è **disegnato**, non solo ciò che è solido: un barile senza collisione davanti a una porta è comunque davanti alla porta.

| Segnalazione | Vuol dire |
|---|---|
| `scala senza appoggio` | il piede è a più di 25 cm da ciò che ha sotto (nell'acqua profonda va bene) |
| `scala che non porta a niente` | in cima non c'è un piano dove Wren sta in piedi |
| `scala che non si sale` | porta a un piano, ma manca la voce in `src/levels/kit/kit_extras.json` |
| `porta ostacolata` | qualcosa sta fra 0,30 e 1,35 m davanti alla porta, sulla larghezza di Wren |
| `edificio sospeso` | oltre il 40% della base ha più di 60 cm d'aria sotto (alto almeno 4 m, largo 2,5; sull'acqua non conta) |
| `pavimento che non regge` | un piano disegnato, raggiungibile a piedi o da una scala, senza collisione |

## Uso

```sh
godot --headless --path . -s res://tools/godot/access_audit/run.gd -- narrows           # scale, porte e basi
godot --headless --path . -s res://tools/godot/access_audit/run.gd -- floors narrows    # pavimenti
godot --headless --path . -s res://tools/godot/access_audit/run.gd -- all narrows       # anche le eccezioni
```

Senza nomi passa tutte le terre: 10-30 secondi l'una. Lo stesso controllo è nel test `tests/integration/levels/test_building_access.gd`, che ferma una PR con segnalazioni nuove.

## Quando segnala qualcosa

1. Si corregge il pezzo (script del kit) o il posto (generatore della terra **e** il suo JSON).
2. Solo se è voluto si aggiunge una riga in `eccezioni.json`, con il motivo. Una riga che non serve più fa fallire il test: si toglie.
3. Dopo aver cambiato o aggiunto un modello con una scala: `python3 tools/audit/find_ladders.py`, che rifà `ladders.json`. Il test si accorge se un modello già in tabella è cambiato, **non** se un pezzo nuovo con una scala manca dalla tabella.

Limiti: non vede le stanze interne (sono scene a parte); le rocce entro 55 cm da terra non contano.
