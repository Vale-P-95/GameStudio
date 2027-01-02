# ADR 0002 — Direzione del gioco

> **In gran parte superata: nota del 2/1/2027.** Il testo resta com'era, per la storia. Vale il gioco descritto in [PROGETTO.md](../PROGETTO.md).
>
> | Che cosa qui sotto non vale più | Da quale decisione |
> | --- | --- |
> | Stile stilizzato, non fotorealistico | D-073, D-074, D-078 (realistico, senza contorno) |
> | Creature da mitologie, bestiario, caccia, crescita dalle creature, trama della fase iniziale | D-099 (fase superata) |
> | Open world | D-100 (mondo aperto o zone non è deciso) |
> | Prossimi passi (bestiario, pitch, combattimento contro un boss) | D-099, D-100: si lavora solo su The Narrows, Wren e le animazioni |
>
> Restano validi: action RPG fantasy originale, Godot 4.7.2, pubblicazione su Steam rimandata.

- **Stato:** Accettata (20/12/2026)
- **Decisori:** Valerio
- **Aggiornata il 28/12/2026:** lo stile visivo non è più stilizzato ma **realistico**, senza contorno disegnato, fantasy medievale e mai cupo (D-073, D-074, D-078, scelte di Valerio del 27/12). Il resto della decisione vale ancora. Si parte da una regione piccola e densa, The Narrows, con la grandezza fissata in D-079.

## Decisione

Il primo gioco dello studio è un **fantasy action RPG open world in 3D stilizzato**, realizzato in Godot 4.7.2.

- **Cuore del gioco:** esplorare un mondo aperto, affrontare e studiare creature ispirate a mitologie e folklore di tutti i popoli, e usare ciò che si ricava da loro per crescere ed equipaggiarsi.
- **Combattimento:** action, con boss a più fasi e creature dai comportamenti leggibili.
- **Riferimenti di genere:** la caccia alle grandi creature di Monster Hunter e il tono fiabesco e il mondo vivo di Fable. Sono solo riferimenti: il gioco, i personaggi, il mondo e l'aspetto sono originali.
- **Stile visivo:** 3D stilizzato, non fotorealistico, per restare fattibile da uno sviluppatore solo con l'aiuto di AI e Blender.
- **Pubblicazione su Steam:** rimandata. Prima si crea il gioco.

## Motivazione

- Le creature mitologiche danno un catalogo enorme di idee originali e di pubblico dominio come fonte di ispirazione.
- Il 3D stilizzato riduce il costo degli asset e regge meglio contenuti generati con AI e poi ritoccati.
- Godot, Terrain3D e LimboAI coprono terreno open world e IA delle creature senza costi.

## Rischi

- **Scope:** un open world è grande per un solo sviluppatore. Mitigazione: partire da una regione piccola e densa, con poche creature ben fatte, e allargare solo dopo un vertical slice divertente.
- **Somiglianza con i riferimenti:** evitare nomi, design di mostri e interfacce riconoscibili di altri giochi.

## Prossimi passi

1. Bestiario: elenco delle creature con origine, storia e aspetto (in preparazione).
2. Pitch definitivo con [PITCH_TEMPLATE.md](../PITCH_TEMPLATE.md) e GDD da [GDD_TEMPLATE.md](../GDD_TEMPLATE.md).
3. Prototipo del combattimento contro una creatura e un boss in una piccola area.

## Nota del 20/12/2026

"Per crescere ed equipaggiarsi" non vuol dire ricavare pezzi dai corpi delle creature: Valerio ha deciso che si fabbrica con materiali del mondo, tracce e doni, mai con parti staccate (D-020 in [DECISIONS.md](../DECISIONS.md)). La decisione sopra resta com'è.
