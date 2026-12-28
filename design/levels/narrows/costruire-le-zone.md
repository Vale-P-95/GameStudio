# Costruire cantina, cava e secca

Per chi modella le tre zone dopo il porto. Tavole approvate da Valerio il 28/12/2026 (`/mnt/project-files/porto-narrows/ampliamento/tavola-*.jpg`, [esiti e prompt](../../../assets/ai-generated/prompts/zone-porto-narrows-2026-12-28.md)); misure solo in `tools/blender/narrows_porto/zone/zone.py` e `relitto.py`; scelte in D-079. Il relitto ha la sua scheda: [relitto-secca.md](relitto-secca.md).

## Ordine
1. **Cantina del mare.** È chiusa: si misura da sola, ha poche materie nuove e serve la roccia con sale che torna nella secca.
2. **Cava e pineta.** Fronte a strati, tettoia, verricello, alberi. Riusa ardesie, legno e corda del porto.
3. **Secca.** Prima la roccia di marea e la zattera, poi il relitto, che è il pezzo più grande: poppa, stiva, cabina, ponte crollato, prua, oggetti.

In ogni zona: roccia, poi strutture che reggono, poi ciò che si muove, poi oggetti piccoli. A ogni passo si rilanciano le prove a piedi (`tests/integration/levels/test_narrows_zone_walk.gd`).

## Materiali nuovi
| Materia | Dove | Da dove si parte |
|---|---|---|
| Roccia con sale | cantina, poi secca | rupe del porto più velo di sale in alto e umido in basso |
| Roccia di marea con cirripedi | bocca della cantina, secca | rupe; cirripedi e alghe solo sotto la linea dell'acqua alta |
| Fronte e suolo di cava | cava | strati orizzontali, segni dritti dei cunei, polvere chiara a terra |
| Ardesia spaccata | cava | `ardesia` del porto, taglio fresco e più opaco |
| Terra con aghi | pineta | terreno nuovo; la corteccia di pino si confronta prima con quelle già fatte |
| Rovere argentato | ponte e murate del relitto | `legno` con tinta nei vertici: niente texture nuova |
| Ocra scrostata | sotto gli aggetti del relitto | maschera d'usura già fatta, sopra `legno` |
| Piombo, bronzo verde | toppe dello scafo, bozzelli | tinte di `ferro`, nessuna texture |
| Tela consumata | brandelli sul pennone | tela degli interni |

Prima di fare una texture nuova si prova con tinta nei vertici e maschere (fuliggine, usura, bagnato). In tutto le texture nuove a 4K sono cinque, circa 50 MB l'una in BC7 con mipmap.

## Pezzi che ci sono già
Da `pezzi_veri.py` e `pezzi_interni.py`: `muro`, `arco`, `lastricato`, `falda`, `trave`, `assito`, `tornito`, `filo`, `botte`, `cesta`, `rete`, `banco`. Le nasse sono quelle della tavola degli attrezzi. Pulegge, tamburo, fune e ruota si prendono dalla gru del porto, `gru_ruota.py`: servono al montacarichi della cantina, al verricello della cava e all'argano del relitto.
Si fa una volta sola e si ripete: costola e corso di fasciame del relitto, cuneo, lastra spaccata, palo d'ormeggio, macina.

## Correzioni da fare nei modelli
1. **Rotture del relitto:** grigie e consumate come il resto, appena più chiare. Nella tavola sembrano legno appena spezzato, ma il naufragio è vecchio.
2. **Catrame:** bruno chiaro, sbiadito. Nella tavola è quasi nero e si confonde con l'inchiostro, che è trama.
3. **Telecamera alla grata:** la scala sta sul bordo di prua della botola, lunga 2,25 m verso poppa, e la vista gira dietro Wren quando scende (28/12, già nel grigio). La grata finita è quindi in due ante. Non mettere botti, casse o puntelli nei 3 m verso poppa, né in cabina né in stiva: sono lo spazio della telecamera.

Restano validi: le case sullo sfondo della tavola della secca non contano, vale il porto; il ceppo del freno va contro la ruota piccola dell'argano.

## Limiti
Traguardo D-086: 60 fps a 2560 × 1440 su GTX 1660 Super, quindi 16,7 ms anche nel punto peggiore, con Wren e le armi in scena. **I numeri qui sotto sono obiettivi di lavoro ricavati dal porto, non misure delle zone.**

| | Porto, misurato | Obiettivo per zona |
|---|---|---|
| Memoria video | 2.290 MB in tutto con casa e rimessa | cantina +150, cava +200, secca +250 MB; totale sotto 3.000 |
| Triangoli da vicino | loggia 567 mila, rimessa fuori 68 mila, case 149 mila | cantina 300 mila, cava 350 mila, secca 600 mila, di cui 400 mila il relitto |
| Oltre 24 m | tetti e ceste con versione lontana | ogni maglia sopra 10 mila triangoli ne ha una |
| Ombre | corpi semplici, 100-1.100 triangoli per edificio | sotto 2.000 per zona; interni chiusi a parte |
| Luci con ombra | ogni lanterna del porto circa 0,4 ms | tre in cantina, nessuna fuori di giorno |

La loggia, 2,8 ms da sola, è l'esempio da non ripetere: pietre intere con facce che nessuno vede. Si usano `muro_magro` e `pavimento` di `rimessa_barche.py`.
Le zone non si vedono mai tutte insieme: cantina e stiva sono chiuse, quindi si spengono da fuori.
