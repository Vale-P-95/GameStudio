# Vegetazione fitta e fotogrammi stabili

Ricerca del 29/12/2026, chiesta da Valerio. **Nessun intervento sul gioco e nessuna misura nuova.**
I millisecondi citati vengono dalle [misure già fatte](classifica-costi-porto.md); i guadagni indicati come stima sono stime.

## Il punto di partenza

Rupe A al tramonto, 2560 × 1440: 30,3 ms (33 fps), traguardo 16,7. Voci dalla notte del 29/12: piante basse 11,2 ms, pini 12,6 (dopo gli interventi circa 7, dedotto), luce del cielo aperto con la sua ombra 3,0.

## Che cosa fanno gli studi e che cosa si può fare in Godot 4.7 senza toccare il motore

| Tecnica | Chi la usa | In Godot 4.7 | Sulla rupe al tramonto |
|---|---|---|---|
| Passata di sola profondità prima dei colori, anche per le foglie ritagliate | Horizon Zero Dawn, The Last of Us Part II | **Già attiva** (impostazione di serie, il progetto non la cambia) | Niente da guadagnare |
| Ritagli delle foglie preparati in anticipo (mipmap su misura) invece di correggerli nel programma grafico | Horizon Zero Dawn: ombre da quasi 9% a circa 7% del fotogramma | Sì, con uno strumento nostro | Poco: la nostra correzione è di pochi calcoli |
| Carte con più triangoli e meno vuoto attorno alle foglie | Horizon Zero Dawn (erba in geometria, circa 32 triangoli a ciuffo) | Sì, è lavoro sui modelli (Blender) | Stima 2-4 ms su pini e piante basse |
| Forme d'ombra più semplici, senza ritaglio e senza vento | Horizon Zero Dawn | Sì (`SHADOWS_ONLY`) | Poco: l'ombra dei pini è misurata a 0-0,4 ms, le piante basse sono già alleggerite |
| Piante solo nelle prime fasce d'ombra | Horizon Zero Dawn | Non per fascia; si può escludere per luce (`shadow_caster_mask`) | Stima 1-2 ms sul cielo aperto |
| Ombre ferme tenute in memoria e fatte scorrere | Insomniac (circa 70% della geometria ferma non ridisegnata), Call of Duty per le luci locali | **No** per le luci direzionali: serve modificare il motore | Non applicabile |
| Luce indiretta cotta | The Last of Us Part II | Già in uso nel porto | Fatto |
| Risoluzione dinamica | Call of Duty; schema di controllo di Intel | A metà, vedi sotto | FSR 2 al 67% fisso: 11,8 ms misurati, ma cambia l'immagine |
| Traguardo di fotogrammi fisso e rispettato | The Last of Us Part II: 30 fps su PS4 | Sì (`Engine.max_fps`) | Nessun guadagno di ms: rende il ritmo regolare |

### Risoluzione dinamica in Godot

Non c'è di serie (la [proposta 917](https://github.com/godotengine/godot-proposals/issues/917) è aperta). Si può scrivere cambiando `scaling_3d_scale` mentre si gioca, ma nel sorgente di Godot 4.7 ogni cambio libera e ricrea i buffer di disegno, contesto di FSR 2 compreso (`RenderSceneBuffersRD::configure`, `RenderBufferDataForwardClustered::free_data`). La guida di Intel dice l'opposto: un solo buffer alla misura massima, mai ricreato.
**Deduzione, non provata:** regolare la risoluzione di continuo darebbe scatti e perderebbe la storia di FSR 2. Meglio una scala fissa scelta dal giocatore, se Valerio la approva guardando l'immagine.

## Proposte, in ordine di resa

1. **FSR 2 come scelta nelle opzioni** (scala fissa). 11,8 ms misurati sulla rupe al 67%, 6 alla porta. **Cambia l'immagine:** decide Valerio su un confronto.
2. **Carte di foglie ritagliate sulla forma**, pini e piante basse. Stima 2-4 ms. Il contorno deve comprendere l'allargamento che il nostro shader applica da lontano (`infittisce`), altrimenti le chiome si assottigliano.
3. **Piante piccole fuori dall'ombra del cielo aperto.** Stima 1-2 ms sui 3,0 di luce e ombra. Prima misurare la sola ombra accesa e spenta, poi confrontare le immagini.
4. **Limite a 30 fotogrammi come scelta.** Zero ms guadagnati, immagine uguale, ritmo regolare. Alla rupe il margine sarebbe stretto (30,3 su 33,3 ms).
5. **Misurare la regolarità, non solo la media:** un percorso camminato con il 99° percentile e gli scatti oltre soglia. Oggi le classifiche sono medie di viste ferme.

## Fonti

Le pagine sono lette tramite un riassunto automatico, non parola per parola.

Lette:
- [Low-level Optimizations in The Last of Us Part II](https://history.siggraph.org/wp-content/uploads/2022/08/2020-Talks-Saraswat_Low-level-Optimizations-in-The-Last-of-Us-Part-II.pdf), Naughty Dog, SIGGRAPH 2020
- [CSM Scrolling](https://advances.realtimerendering.com/s2012/insomniac/Acton-CSM_Scrolling%28Siggraph2012%29.pdf), Insomniac, SIGGRAPH 2012
- [Rendering di Call of Duty: Infinite Warfare](https://www.activision.com/cdn/research/2017_DD_Rendering_of_COD_IW.pdf): ombre in memoria per le luci locali; niente sul fogliame nel testo ricevuto
- [Antialiasing e ingrandimento temporale in Call of Duty](https://www.activision.com/cdn/research/Dynamic_Temporal_Antialiasing_and_Upsampling_in_Call_of_Duty_v4.pdf)
- [Dynamic Resolution Rendering](https://www.intel.com/content/dam/develop/external/us/en/documents/dynamicresolutionrendering-183334.pdf), Intel
- [Vegetazione di Horizon Zero Dawn](https://wiki.kwonsh.duckdns.org/Between-Tech-and-Art--The-Vegetation-of-/Between-Tech-and-Art--The-Vegetation-of-.html), appunti di terzi sull'intervento di Guerrilla (GDC 2018): **fonte secondaria**, numeri non verificati sull'originale
- [Overdraw del fogliame](https://app.cinevva.com/blog/2026-05-11-foliage-overdraw), Cinevva: fonte secondaria
- [Mipmap che conservano il ritaglio](http://www.ludicon.com/castano/blog/articles/computing-alpha-mipmaps/), Castaño
- [Ridimensionamento della risoluzione in Godot](https://raw.githubusercontent.com/godotengine/godot-docs/master/tutorials/3d/resolution_scaling.rst) e sorgente di [Godot 4.7](https://github.com/godotengine/godot/tree/4.7-stable/servers/rendering)

Lette in parte:
- [Luce di The Last of Us Part II](https://history.siggraph.org/?p=76961): solo il sommario
- [Rendering di Far Cry 5](https://www.advances.realtimerendering.com/s2018/The%20Challenges%20of%20Rendering%20an%20Open%20World%20in%20Far%20Cry%205%20(With%20Notes).pdf): il testo ricevuto non parla di vegetazione né di forme d'ombra
- [Ambienti di The Last of Us Part II](https://80.lv/articles/how-naughty-dog-created-the-immersive-world-of-the-last-of-us-part-ii): intervista, senza tecniche di disegno

Le trascrizioni di YouTube non si leggono dal cloud ma dal browser dell'app sul PC: l'intervento di Horizon Zero Dawn è stato poi letto alla fonte, vedi [il piano](piano-2026-12-29.md). La pagina di Humus sul ritaglio delle carte non è leggibile.
