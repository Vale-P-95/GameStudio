# Librerie di animazione per Wren

Ricerca del 23/12/2026. Domanda: quali fonti possiamo usare in un gioco commerciale, con i file GLB salvati nel repository GitHub privato e distribuiti dentro la build.

## Come leggere

- **USA**: licenza letta e compatibile.
- **DUBBIA**: qualcosa non è chiaro o non è verificabile. Vale come "non usare" finché non c'è un chiarimento scritto.
- **NON USARE**: la licenza lo vieta.
- Le frasi tra virgolette sono in inglese. Sono state lette con uno strumento web che a volte restituisce una copia memorizzata della pagina: prima di un acquisto, riaprire il link.
- Nessun pacchetto è stato scaricato, comprato o registrato. Non è un parere legale.

## In breve

1. **Capriola, salto da fermo, camminata, corsa**: le abbiamo già. Il file Universal Animation Library Standard nel repository contiene `Roll`, `Roll_RM`, `Jump_Start`, `Jump_Loop`, `Jump_Land`, `Walk_Loop`, `Jog_Fwd_Loop`, `Sprint_Loop`. Camminata e corsa di Wren usano già catture CMU.
2. **Mancano** la frenata dalla corsa e un salto in corsa dedicato: in quel file non ci sono.
3. **Da provare per primi, gratis**: 100STYLE (ha uno stile `StartStop` e file di transizione) e CMU.
4. **Se serve pagare**: prima Quaternius Source (14,99 $, CC0), dopo aver controllato nell'anteprima che le clip ci siano.
5. Nota (ipotesi, non verificata qui): l'aspetto "di gomma" di braccio e mano dipende probabilmente da rig e pesi della mesh. Cambiare libreria da solo non lo risolverebbe.

## Che tipi di fonte esistono

| Tipo | Da dove vengono | Pregi e limiti |
|---|---|---|
| Librerie CC0 per giochi | Singoli autori (Quaternius, KayKit), Mesh2Motion su GitHub | Licenza semplice, clip pronte; scelta limitata |
| Dataset di ricerca (mocap) | Università e aziende (CMU, 100STYLE, LAFAN1, Bandai Namco) | Movimento vero; serve ritargeting e pulizia; spesso vietato l'uso commerciale |
| Servizi proprietari gratuiti | Adobe (Mixamo), Rokoko, Reallusion (ActorCore) | Tanto materiale; termini che limitano i file grezzi |
| Contenuti di un motore | Epic (Game Animation Sample) | Qualità alta; legati a Unreal o non chiari |
| Pacchetti a pagamento | MoCap Online, versioni Source di Quaternius | Coprono i buchi; leggere bene la licenza |

## Tabella

| Fonte | Verdetto | Serve per | Licenza in una riga |
|---|---|---|---|
| [Quaternius UAL 1 e 2 Standard](https://quaternius.com/packs/universalanimationlibrary.html) | USA (già presa) | salto, capriola, camminata, corsa | CC0 |
| [Mesh2Motion assets](https://github.com/Mesh2Motion/mesh2motion-assets) | USA (già vagliata) | varie | CC0 (verifica precedente) |
| [CMU mocap](https://mocap.cs.cmu.edu/) | USA | salti, corsa, camminata | libero nei prodotti; non rivendere i dati |
| [100STYLE](https://www.ianxmason.com/100style/) | USA con credito | frenata, transizioni, camminata, corsa | CC BY 4.0 |
| [KayKit Character Animations](https://kaylousberg.itch.io/kaykit-character-animations) | USA | salto, schivata | CC0 |
| [Quaternius Pro / Source](https://quaternius.itch.io/universal-animation-library) | USA (a pagamento) | più clip | CC0 |
| [Mixamo](https://community.adobe.com/questions-696/mixamo-faq-licensing-royalties-ownership-eula-and-tos-589400) | DUBBIA | tutto | gratis nei giochi; vietato distribuire i file grezzi |
| [Rokoko free mocap](https://www.rokoko.com/mocap/free-mocap-assets) | DUBBIA | varie | licenza degli asset non trovata |
| [ActorCore free](https://actorcore.reallusion.com/3d-motion/free) | DUBBIA | varie | licenza dei contenuti gratuiti non verificata |
| [Epic Game Animation Sample](https://www.fab.com/listings/880e319a-a59e-4ed2-b268-b32dac7fa016) | DUBBIA | frenata, salto | possibile "solo Unreal" |
| [LAFAN1](https://github.com/ubisoft/ubisoft-laforge-animation-dataset) | NON USARE | | CC BY-NC-ND 4.0 |
| [Bandai Namco dataset](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset) | NON USARE | | CC BY-NC 4.0 |
| [MoCap Online Mobility](https://mocaponline.com/products/mobility) | DUBBIA (a pagamento) | salto in corsa, frenata | proprietaria; uso con AI solo con permesso scritto |

## Dettaglio e citazioni

### 100STYLE
- Pagina originale: "This work is licensed under a Creative Commons Attribution 4.0 International License." e "For creative or commercial work please credit in an appropriate way. E.g. "The 100STYLE Dataset - Ian Mason"." Stessa licenza su [Zenodo](https://zenodo.org/records/8127870) (`cc-by-4.0`).
- **Frenata**: sì, c'è materiale. Per ogni stile ci sono file di transizione (`TR1`, `TR2`, `TR3`, non tutti e tre per tutti: "transitions between movements"), ed esiste lo stile `StartStop` (`StartStop_FR`, `StartStop_TR1`, ecc.). Non ho scaricato i file, quindi **non so se contengono una frenata netta dalla corsa**: va guardato.
- Ci sono anche `TwoFootJump` e `Rushed`. Non ho visto stili di capriola.
- Formato BVH, 60 fps, 28 ossa, un solo attore: serve ritargeting. Versione ritargetata FBX/BVH: [orangeduck/100style-retarget](https://github.com/orangeduck/100style-retarget), "licensed under the same terms as the original dataset" (CC BY 4.0).
- Obbligo: mettere il credito nei titoli del gioco e indicare che i dati sono stati modificati.

### CMU
- [Pagina principale](https://mocap.cs.cmu.edu/): "This dataset of motions is free for all uses." e "You may include this data in commercially-sold products, but you may not resell this data directly, even in converted form."
- [FAQ](https://mocap.cs.cmu.edu/faqs.php): "The motion capture data may be copied, modified, or redistributed without permission."
- Il progetto la usa già (`docs/third-party/art-assets.md`), con il credito richiesto. Cercare lì clip di salto in corsa e di arresto: non le ho individuate in questa ricerca.

### KayKit
- "Free for personal and commercial use, no attribution required. (CC0 Licensed)". La pagina chiede di non rivendere copie non modificate.
- Gratis oltre 150 clip in FBX e glTF, con camminata, corsa, salto e schivata. Frenata, salto in corsa e capriola non sono indicati.
- Rig pensati per personaggi KayKit (proporzioni tozze): su Wren la resa può essere scarsa. La versione Source mostra due prezzi diversi (14,99 $ e 7,49 $).

### Quaternius Pro e Source
- "Creative Commons Zero v1.0 Universal". UAL 1: Pro da 9,99 $, Source da 14,99 $. [UAL 2](https://quaternius.itch.io/universal-animation-library-2): Source da 14,99 $.
- Oltre 120 e 130 clip. La pagina di UAL 2 cita parkour (`NINJUMP_*`, `SLIDE`, `CLIMB_UP_1M`).
- **Non ho trovato l'elenco completo**: controllare nell'[anteprima animata](https://quaternius.com/animviewer.html) se esistono frenata e salto in corsa prima di comprare.

### Mixamo
- [Adobe Help](https://helpx.adobe.com/be_en/creative-cloud/faq/mixamo-faq.html): "You can use both characters and animations royalty free for personal, commercial, and non-profit projects".
- [FAQ sul forum Adobe](https://community.adobe.com/questions-696/mixamo-faq-licensing-royalties-ownership-eula-and-tos-589400): "really the only thing you can't do is distribute the raw character and animation files." e "You may not distribute the files to customers or non-team members however."
- Perché DUBBIA: la FAQ è un post di forum del 2022, i termini legali completi (adobe.com) **non erano raggiungibili**, e un GLB nel repository o nel pacchetto del gioco è vicino a un "file grezzo". Se mai si usasse: solo repository privato, solo membri del team.

### Rokoko
- La pagina dichiara l'uso in giochi anche commerciali (riassunto, non citazione) e richiede la registrazione. Nei [Terms of Service](https://www.rokoko.com/terms-of-service) non ho trovato una licenza per gli asset; la clausola generale dice "You agree not to reproduce, duplicate, copy, sell, resell or exploit any portion of the Service".

### ActorCore
- La [EULA dei contenuti Reallusion](https://www.reallusion.com/Content/EULA/EULA.htm) consente i giochi solo se i contenuti "cannot be accessed, extracted, or used as standalone assets by end-users", limita l'esportazione e vieta la condivisione con terzi. Gli add-on con quei contenuti richiedono la licenza Enterprise.
- La licenza specifica dei movimenti gratuiti: **sito actorcore.reallusion.com non raggiungibile** in modo completo (pagine vuote o bloccate).

### Epic Game Animation Sample
- Un utente del [forum Epic](https://forums.unrealengine.com/t/what-can-i-do-with-game-animation-sample-that-recently-was-at-100-off/1903980) (non risulta staff) riporta l'etichetta "UE-Only Content - Licensed for Use Only with Unreal Engine-based Products".
- La [pagina riassuntiva Fab](https://www.fab.com/eula) (dichiarata non vincolante) dice "Use the assets with any compatible tools (usage is not limited to Unreal Engine)", ma vale per la licenza Fab Standard. La pagina del progetto non mostra quale licenza si applica.
- Contraddizione non risolta: non usare in Godot.

### LAFAN1
- [Licenza](https://raw.githubusercontent.com/ubisoft/ubisoft-laforge-animation-dataset/master/license.txt): "for NonCommercial purposes only"; le versioni adattate si possono produrre "but not Share".

### Bandai Namco
- [README](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/README.md): entrambi i dataset sono "CC BY-NC 4.0". La licenza MIT riguarda solo lo script di visualizzazione.

## I due pacchetti a pagamento da considerare

| Pacchetto | Prezzo | Perché | Licenza |
|---|---|---|---|
| Quaternius UAL Source (1 o 2) | 14,99 $ ciascuno | Stesso scheletro di ciò che abbiamo, file .blend per correggere le clip | CC0: USA |
| MoCap Online Mobility Basic | 34,99 $ (Pro 99,99 $) | Elenca salti in avanti da camminata, jog e corsa, e `Run_F_To_Stand_Relaxed` (arresto). Nessuna capriola | DUBBIA |

MoCap Online, [Standard License](https://mocaponline.com/pages/standard-license): i file non incorporati "may not be sublicensed, licensed, resold, published, or distributed to third parties" senza consenso scritto; l'uso in applicazioni AI "requires explicit and prior written permission from MoCap Online". Gratis fino a 1 milione di utenti o di dollari di ricavi, poi serve la licenza Commercial. Dato che le nostre sessioni AI lavorerebbero sui file, **prima di comprare** scrivere a mocap@motusdigital.com (AI e repository privato).

## Ordine consigliato

1. Salto e capriola: usare le clip già nel repository e curare miscelazione e tempi.
2. Frenata: provare una clip `StartStop` o `TR` di 100STYLE; in alternativa cercare in CMU.
3. Salto in corsa: cercare in CMU, poi controllare l'anteprima Quaternius.
4. Solo se resta scoperto: chiedere il permesso a MoCap Online.
