# Video di YouTube utili al gioco

Ricerca del 25/12/2026, chiesta da Valerio. Sono riferimenti e idee: **niente è stato provato nel gioco**.

## Come leggere questa cartella

- **Fonti:** video di YouTube (conferenze GDC e tutorial di singoli sviluppatori), letti con il browser dell'app Claude sul PC.
- **Visto davvero:** titolo, descrizione (dove riportata) e la trascrizione automatica, intera o a brani scelti per parole chiave.
  **Non** ho guardato i fotogrammi né i commenti. Le trascrizioni automatiche sbagliano qualche parola.
- **Dedotto:** la colonna "dove nel gioco" e tutte le proposte sono mie, dal confronto con il codice e con `docs/TECNICHE.md`.
- I video non si copiano nel repo: si tiene il link e il minuto (approssimato).
- Le licenze del codice mostrato nei video non sono state controllate: si riprende l'idea e si scrive codice nostro.

## Selezione

| Video | Che cosa insegna | Minuto | Dove nel gioco |
|---|---|---|---|
| [On All Fours: Creating Realistic Quadruped Motion](https://www.youtube.com/watch?v=9Su5es3mL7c) (GDC, 29 min) | Un quadrupede sembra vero se il percorso è molto morbido, la spina si curva per tenere anche le zampe davanti sul percorso, e la testa guarda avanti di un **tempo** (quindi più lontano se corre). Poca spina su un cavallo, molta su un cane | percorso 3-12, spina 14-17, testa 16-18, fermata 19 | Cavallo d'acqua, bonnacon e le creature a quattro zampe quando girano |
| [An Indie Approach to Procedural Animation](https://www.youtube.com/watch?v=LNidsMesxSE) (GDC, D. Rosen) | Il corpo si inclina verso l'accelerazione; il ciclo avanza con la distanza percorsa, non col tempo; tra due pose chiave una molla smorzata dà attacco morbido e seguito | circa 2-8 | Peso di Wren e delle creature in partenza, frenata e curva |
| [Realistic Foot Placement & IK in Godot 4](https://www.youtube.com/watch?v=jha-C1IT-OY) (Emil J, 44 min) | Abbassare il bacino sul piede più basso; miscelare l'IK con una curva nella clip; prevedere la punta del piede e alzarlo se entrerebbe nel terreno; limitare la gamba al 97% per non far scattare il ginocchio | bacino 21, miscela 26, punta 34, 97% 39 | Zoccoli e piedi sotto terra trovati da keyframe-coach |
| [How I made grass better than 99% of games](https://www.youtube.com/watch?v=OxsuWDtjuGw) (Dylearn, 17 min) | Vento da due rumori nello spazio del mondo, a velocità e scale diverse, così non si ripete; macchie di colore uguali su erba e suolo; ciuffi "accento" più alti | vento 3-6, a scatti voluti 8, corpi 11 | Prati. È pixel art con camera ortografica: si riprende solo il vento |
| [How I Made Ocarina of Time-ish Ground Fog](https://www.youtube.com/watch?v=iYIrg6ML2a8) (Godot, 24 min) | La nebbia volumetrica di Godot **sfarfalla** se lo strato è sottile e la camera si muove; in alternativa uno strato proprio a passi lungo il raggio, con rumore per nascondere le fette | problema 1, metodo 3, spinta dei corpi 8-19 | Nebbia bassa di paludi e boschi, se la vorremo. La parte fluida costa molto |
| [A Living Painting: 11-11 Memories Retold](https://www.youtube.com/watch?v=Md8l_GK9Sfg) (GDC) | Pittura a pennellate vere; il problema più duro dopo il costo è lo sfarfallio, ridotto prendendo il colore da più punti attorno al tratto | 23 | Solo riferimento: per noi è un effetto troppo diverso e pesante |

## Cosa proverei, in ordine

1. **Testa che guida la curva, spina che si piega, corpo che si inclina** sulle creature a quattro zampe. Nel codice delle
   creature ho trovato l'inclinazione sul pendio e la velocità di rotazione che muove le zampe, non queste tre cose.
2. **Ginocchia e zoccoli.** `foot_planter.gd` lascia stendere la gamba di Wren fino al 99,5% e `creature_footing.gd` fino al 99,95%:
   provare 97-98% e guardare se i ginocchi smettono di scattare. Poi controllare se la punta di zoccoli e piedi resta sopra il
   terreno anche quando è la clip a scendere sotto (kelpie, bonnacon, Humbaba: 5-7 cm).
3. **Vento a due rumori** sull'erba, da confrontare con quello che abbiamo.

**Stato (25/12/2026):** i punti 1 e 2 sono nel gioco per le creature, vedi "Appoggio e peso delle creature" in `docs/TECNICHE.md`.

Ognuna va vista con un filmato prima e dopo, e misurata sul PC se aggiunge lavoro per fotogramma.

## Cercato senza un buon risultato

- **Erba e fogliame che tremolano in Godot:** solo vetrine brevi e tutorial di base.
- **Luce in stile dipinto in Godot 4:** video brevi senza spiegazione.
- **Acqua e scheda da 6 GB:** niente che superi ciò che è già in `TECNICHE.md` e in `docs/ricerche/`.
  [Where Every Millisecond Counts](https://www.youtube.com/watch?v=d8HF2WPcHqU) parla soprattutto di visori VR;
  di utile per noi c'è solo la prova del rendering su un filo separato (dal minuto 19), ancora sperimentale.

## Ricerche usate

Nella ricerca di YouTube, in inglese: "godot 4.6 IK foot placement", "foot sliding fix stride warping foot locking",
"GDC procedural quadruped animation", "godot 4 painterly stylized lighting shader", "godot 4 stylized grass shimmering",
"godot 4 cheap fog stylized atmosphere", "godot 4 optimization VRAM low end GPU", "godot 4.6 stylized water shader",
"GDC inertialization", "quadruped walk cycle weight blender", "GDC painterly rendering talk".
