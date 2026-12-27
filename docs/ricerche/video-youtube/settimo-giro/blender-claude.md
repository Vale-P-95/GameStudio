# Blender con Claude: ricerca del 26/12/2026

Temi: skill, agenti, MCP, modellazione e texturing guidati da un agente, controllo di qualità automatico.
Niente installato o provato, repository non modificato. Trascrizioni automatiche (a volte imprecise); le licenze citate non sono state controllate tutte.

**Conteggi:** 30 ricerche (28 su YouTube, 2 sul web), 7 video aperti, 6 con fotogrammi.
(Altre due richieste a YouTube senza risultati, non contate.)

## Ricerche fatte

YouTube (inglese): claude code blender skill game assets; claude blender MCP stylized environment 2026; claude skills blender procedural modeling agent; AI agent blender render critique loop compare reference image; claude texture painting blender hand painted stylized; claude code blender godot stylized village environment; blender mcp image to environment match concept art agent; claude geometry nodes generate trees rocks MCP; claude blender stylized tree foliage agent; claude blender bake textures UV game ready skill; blender agent self-check turntable verification claude mistakes floating parts; claude code blender headless python scripts no MCP game assets; claude blender camera match reference photo same viewpoint; stylized environment blender AI agent kitbash modular buildings claude; AI agent blender devlog rules I wrote for claude modeling; claude blender hand painted texture script vertex color stylized rocks; claude fresh agent blind critic renders game art; AI agent terrain cliff rocks blender claude stylized landscape; claude skill stylized 3D environment painterly game godot 2026.

YouTube (altre lingue): giapponese (Claude Blender MCP ゲーム 背景 スキル 作り方), cinese (Claude Blender MCP 教程 场景建模 贴图; Blender AI agent 自动质检 渲染 对比 参考图), coreano (클로드 블렌더 MCP 게임 에셋 모델링), francese, spagnolo, russo, portoghese (Claude Blender MCP + ambiente/scenario di videogioco).

Web: skill Claude per Blender con controllo visivo (2026); skill "object bundle" di Arthur Santos.

## Video visti

| Video | Canale, data | Minuti letti | Fotogrammi |
|---|---|---|---|
| [How I Fixed Claude Opus 5.5's Generic 3D Models](https://www.youtube.com/watch?v=qB1KBbq8-tM) | Arthur P L S Santos, 27/11/2026 | tutto (5:42) | 1:34 lampione: riferimento, Claude da solo (un palo con una sfera) e versione fatta insieme (quasi uguale al riferimento). 3:05 bottega low poly con muri e tetto storti |
| [AI Built Our Modular Building Kit](https://www.youtube.com/watch?v=MZSR7yo52eo) | Blackmead Games, 16/11/2026 | tutto (8:07) | 3:00 capanna di tronchi con lo sporco calcolato dalla geometria (incavi, ripiani, fascia di schizzi). 5:18 schema dei raggi dal centro della stanza: uno esce da una fessura, "FAIL" |
| [用 Claude 在 Blender 里做 3D: 13 regole](https://www.youtube.com/watch?v=psbtep_b1ps) | Eric Wei, circa 14/12/2026 (riassunto di un articolo di Semichenko) | solo la descrizione (trascrizione non disponibile) | 2:07 "prima i numeri, poi la geometria". 2:47 rapporto di densità dei pixel scuri "tuo / riferimento", bocciato sotto 0,8 |
| [Claude, Tripo, Blender: cosa funziona davvero](https://www.youtube.com/watch?v=QZ_fdp7YR04) | Ivan Matukhnov (russo), 05/11/2026 | 0:00-12:09 e 13:54-23:22 | 8:38 cassonetto: maglia alta, prima maglia leggera e finale fianco a fianco |
| [I Gave Claude a Photo, It Built a Whole Anime Scene](https://www.youtube.com/watch?v=w9FTEmDhfCg) | Code Frames, 23/12/2026 | tutto (9:48) | 4:37 fattoria "dopo": fogliame piccolo con vuoti scuri, colline più pallide. 6:32 pali del torii sospesi in aria, non visti dal critico |
| [Claude e Blender MCP: città sommersa](https://www.youtube.com/watch?v=um2PkX-_ea8) | Kamome Ashizawa (giapponese), 15/11/2026 | tutto (13:51) | 6:07 mangrovia: immagine campione, prima, dopo. 7:27 facciata prima e dopo colature e sporco |
| [MCP or Headless? I tested both](https://www.youtube.com/watch?v=lcY8ck-QAvo) | Elvito, 06/12/2026 | tutto (5:30) | nessuno (pubblicità e schermate oscurate) |

## Le 3 tecniche più promettenti

### 1. Giudice alla cieca, seconda versione
Il nostro giudice ([prova](/home/user/GameStudio/docs/ricerche/video-youtube/prove/giudice_alla_cieca.md)) lavora su ritagli piccoli e dà tre difetti. Da aggiungere:
- **due ritagli ravvicinati** (terreno vicino alla camera e soggetto principale) accanto all'intero quadro (Code Frames, [BLIND_CRITIC.md](https://github.com/code-frames/photo-to-anime-landscape/blob/main/references/BLIND_CRITIC.md), repository MIT);
- **al massimo 5 difetti, ognuno con una correzione in numeri** ("abbassa di 0,4 m", non "più vario") (Eric Wei);
- un solo giro, poi note a mano; non disfare ciò che è già approvato; il critico non vede ciò che nasce dalle correzioni, quindi si ricontrolla a occhio (i pali sospesi a 6:32);
- una misura oggettiva accanto al giudizio: quota di pixel scuri gioco/tavola, per dire "manca densità".

**Prova in cloud:** schermata di Scrivenhold (il ponte) da Godot, più la tavola e i due ritagli; un agente nuovo; confronto con l'elenco del 26/12. Serve Godot nel contenitore (in questo non c'è) con disegno software.
**Aspettative:** segnalazioni più precise e subito eseguibili. Costo dichiarato circa 80 mila token per passata. Guadagno sul nostro giudice non garantito: va misurato contando le segnalazioni vere.

### 2. Controlli numerici sui pezzi montati (fessure, pezzi sospesi, compenetrazioni)
Blackmead: per ogni coppia di pezzi a contatto si misura la sovrapposizione; dal centro di ogni stanza partono migliaia di raggi e, se uno esce, l'edificio è bocciato (5:00-5:25; 32.000 raggi nella sala grande). L'agente renderizza anche i primi piani di ogni angolo e gronda e li guarda prima di mostrare (1:07). Eric Wei: lo stacco fra parte e genitore deve essere 0.
Nel nostro `village_kit` non ho trovato un controllo del genere (abbiamo radici sospese e soglie).

**Prova in cloud:** script Blender senza finestra (o numpy + embreex, già usato da `relod.py`) su una casa di Narrows e una di Scrivenhold: (a) isole di maglia che non toccano né terreno né altre isole entro 1 cm; (b) raggi dall'interno delle stanze visitabili; (c) facce coplanari sovrapposte.
**Aspettative:** elenco con coordinate in pochi minuti. Probabili falsi allarmi (fili, foglie, insegne appese, finestre aperte di proposito): serve una lista di eccezioni.

### 3. Usura calcolata dalla geometria, su pietra e legno, nei colori dei vertici
Blackmead (2:40-3:20): raggi da ogni vertice per sapere quanto è nascosto, poi sporco nelle fughe, polvere sulle facce rivolte in alto, **fascia di schizzi al piede**, schiarimento dove battono sole e pioggia, tinta ed età diverse per ogni pietra e tronco. Kamome (7:10-8:20): colature, sale, muschio e una **fascia di marea legata alla quota dell'acqua**.
Noi abbiamo `soil()` in `tools/blender/village_kit/wear.py`, che a quanto ho letto agisce sull'intonaco.

**Prova in cloud:** un muro di pietra di Eight Vales o Scrivenhold e le palafitte di Stillmere (fascia d'acqua): prima e dopo con render Blender dalla stessa camera, poi in Godot.
**Aspettative:** muri appoggiati a terra e meno uniformi, senza memoria di texture in più. Nota: la sola luce ambiente cotta è già stata scartata perché quasi non si vedeva; qui il guadagno atteso viene da fascia, polvere e colature, che cambiano il colore. Sulle maglie rade i colori nei vertici sfumano troppo: può servire qualche anello in più al piede. Lo sporco proiettato dall'esterno sui tronchi tondi fa righe (errore raccontato a 5:33): usare le coordinate del pezzo.

## Appunti minori utili
- **Fogliame** (Code Frames 4:00-4:36): foglie piccole e sottili con vuoti scuri fra i ciuffi tolgono l'aspetto di plastica; il lontano più morbido e pallido, il soggetto nitido.
- **Colore delle foglie** (Kamome 6:39): si sceglie in una scena neutra (luce bianca, cielo grigio), non sotto la luce finale, che lo spingeva al giallo.
- **Piante** (Kamome 5:16-6:00): un'immagine campione per specie e confronto della forma fianco a fianco.
- **Errori silenziosi** (Kamome 10:37): la foschia lontana non aveva mai agito per un segno sbagliato nella distanza. Vale la pena un controllo "effetto acceso/spento deve cambiare i pixel".
- **Skill dal fare insieme** (Santos 0:55-2:20): si costruisce un oggetto passo passo con confronto a ogni quota, poi lo si scrive come skill con lista di controllo finale.
- **Punti di vista** (Code Frames 1:54-2:40): distanze reali in metri e qualcosa di vicino a un lato danno profondità alle inquadrature.

## Scartato, e perché
- **MCP dal vivo al posto di Blender senza finestra:** in una sola prova (Elvito) costo simile (circa 11 $), 44 contro 51 minuti, resa un po' migliore con MCP secondo l'autore; per noi in cloud non serve, e gli script rifacibili li abbiamo già.
- **Retopologia e cottura fatte da Claude su basi Tripo:** l'autore la giudica buona per blockout e oggetti semplici, non per primi piani (buchi neri nella cottura, sovrapposizioni UV ignorate). Noi abbiamo una pipeline e uno script è già proposto.
- **Modellare forme complesse da zero con Claude:** parti sospese e scostamenti dal riferimento (Matukhnov 21:14-21:38; Eric Wei: i personaggi vengono "robot giocattolo"). Confermata la nostra regola image-to-3D.
- **Skill "Blender Object Bundle" di Santos** (MIT secondo il video, non controllata): stile low poly a facce piatte, non il nostro dipinto. Si riprende il metodo, non la skill.
- **Skill photo-to-anime-landscape:** disegna con Three.js, non produce asset per Godot. Si riprende solo il critico.
- **Acqua a volume e lenti fotografiche di Kamome:** render Cycles fermi, pesanti (il PC dell'autore è andato in crisi), stile realistico.
- **Kit modulare e Unreal:** la parte Unreal non ci riguarda.
- Video "ambiente ultra realistico in un prompt" (Mr omi e simili): visti solo i titoli, fuori stile; non aperti.
