# Wren: modello, animazioni, armi

Stato al 25/12/2026, ore 16 (Italia). Le PR in corso cambiano in fretta: prima di riprendere controlla la PR su GitHub.

## Stato
- Wren nuovo in 3D (D-066), volto e capelli rifiniti, salto, capriola e frenata da movimento catturato, piedi a terra.

## Decisioni e perché
- Difetti rimandati da Valerio (24/12): balestra davanti al viso, asta che attraversa il corpo, scatto delle armi nuove, sei vestiti col corpo vecchio.
- Nessun sotto-agente sulle animazioni di Wren (regola del progetto).

## PR
- Unite: 546, 618, 620, 681.
- Aperte: 563, 580 (salto, transizioni): controllare se superate.

## Problemi aperti
- Scivolate brevi nell'inversione, nella capriola e dopo i salti in corsa.
- Manca la clip combat/Road_Run.
- Lancia e balestra guardate solo a occhio con il vestito 1.

## In pausa: scivolate nei movimenti normali (25/12/2026, scelta di Valerio)
- **Fatto:** solo lettura del codice e preparazione della copia di prova. Nessuna misura, nessuna modifica al gioco.
- **Trovato nel codice:** l'inclinazione in avanti in partenza e frenata c'è già (`_push_pitch` in `player_animator.gd`), e anche la molla del bacino all'atterraggio (`impact` in `foot_planter.gd`): la ricerca le dava per mancanti. Da regolare, non da aggiungere.
- **Manca:** la scelta del fotogramma del passo al ritorno in `move` (oggi `_go` fa solo `travel`) e il tetto alla velocità delle ossa.
- **Prossimo passo:** misurare il "prima" con `tools/anim/wren_motion_lab.tscn` (inversione, capriola, salti in corsa), poi provare l'accordo di fase.
- **Copia leggera per il cloud:** `deps.py` elenca i file LFS che servono a Wren (180, 750 MB), `slim.py` crea la copia; stanno in `/mnt/project-files/notes/wren-scivolate/`. Import circa 4 minuti; restano errori di script per risorse escluse, non ancora verificato che il banco parta.

## Prossimo passo
Decidere se le PR 563 e 580 vanno unite o chiuse.

## Dove leggere
- [animazioni](../../design/art/wren-animazioni.md)
- [proporzioni](../../design/art/wren-proporzioni-nuovo-3d.md)
- [personalizzazione](../../design/art/wren-personalizzazione.md)
