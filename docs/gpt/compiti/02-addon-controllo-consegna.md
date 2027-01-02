# 2. Addon di Blender: controllo prima della consegna

**Perché questo.** I difetti che Valerio trova più spesso nel porto sono pezzi sospesi, facce rovesce e superfici stirate. Per ciascuno abbiamo già uno script, ma separato, con regole proprie e spesso legato a un solo edificio. Si finisce per lanciarli tardi o per dimenticarli. L'addon li riunisce in un pulsante e in un comando solo.

| | |
| --- | --- |
| Ramo di partenza e di arrivo | `claude/project-thread-so3ybj` |
| File che può scrivere | `tools/blender-addons/delivery_check/` (nuova), `tests/delivery_check/` (nuova) |
| Da leggere, senza modificarli | `tools/pipelines/facce_rovesce.py`, `tools/blender/narrows_porto/controlla_stanza.py`, `tools/blender-addons/README.md`, `.claude/skills/blender-addon-development/` |
| Dipende da | compito 1 unito; scelta di Valerio sulla licenza degli addon |
| Controlla e unisce | Claude, provandolo su modelli veri del porto |

## Testo da incollare

```
Leggi AGENTS.md e docs/gpt/README.md, poi svolgi il compito docs/gpt/compiti/02-addon-controllo-consegna.md.
Parti dal ramo claude/project-thread-so3ybj e apri una pull request verso lo stesso ramo.
Prima di scrivere il codice, riassumi in dieci righe come lo dividerai, poi procedi.
```

## Che cosa fa

Estensione per Blender 5.3 (`blender_manifest.toml`), interfaccia in inglese, pannello nella barra laterale. Legge gli oggetti selezionati o tutta la scena e **non modifica mai il modello**.

| Controllo | Regola di partenza, regolabile |
| --- | --- |
| Facce rovesce | raggi dall'alto e dai lati; segnala oltre il 3%; salta i materiali a due facce |
| Pezzi sospesi | un gruppo che dista più di 12 mm da tutto il resto; indica il vicino e la distanza |
| Superfici stirate | densità dei pixel diversa di oltre 1,5 volte fra le due direzioni |
| Triangoli | totale e per oggetto, contro un tetto scelto da chi lo usa |
| Immagini | mancanti, o più grandi di un lato massimo |
| Trasformazioni | scala non applicata o negativa |

- **Nel pannello:** l'elenco dei difetti; un clic seleziona e inquadra il pezzo.
- **Da comando:** su un file GLB, con risultato leggibile e in JSON; uscita 0 se pulito, 1 se ci sono difetti, 2 se il controllo non è riuscito.
- **Onestà:** un controllo che non è potuto partire risulta «non fatto», mai «a posto». Un pezzo appeso di proposito si può escludere con una proprietà dell'oggetto.

## Come si prova

- Blender come modulo: `pip install bpy==5.3.1` (Python 3.13). Lo script di avvio dell'ambiente ha la rete, la fase di lavoro di solito no.
- I modelli di prova si costruiscono nel codice: uno sano e uno per difetto. Non servono file pesanti.

## Fatto quando

- [ ] ogni difetto è trovato nel suo modello di prova, e il modello sano non dà allarmi;
- [ ] dopo il controllo la scena è identica (vertici, trasformazioni, materiali);
- [ ] centomila triangoli controllati in meno di un minuto nel tuo ambiente, con il tempo misurato scritto nella PR;
- [ ] l'estensione si installa, si disattiva e si riattiva senza errori;
- [ ] README breve in italiano: installazione, uso, limiti.

## Fuori dal compito

Correzioni automatiche, buchi fra un terreno e l'altro, aspetto nel gioco, tocchi agli script esistenti. Nessuna libreria esterna oltre a quelle incluse in Blender.
