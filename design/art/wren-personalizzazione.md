# Wren: personalizzazione e look di presentazione

21 dicembre 2026 · Autore: sessione "Personalizzare Wren con armi e vestiti" · Stato: **bozza, render pronti**

Fonti: aspetto di default approvato in D-047 (variante H), `design/art/art-direction.md` (§3 Wren, palette, budget), catalogo armi in `design/mechanics/data/armi-oggetti.json`, sistema di montaggio in `src/gameplay/player/equipment/` (PR 132, 146, 158). Questo documento mostra cosa si può già combinare in gioco. Non decide statistiche: quelle restano della sessione Meccaniche.

## Cosa si può cambiare oggi

| Elemento | Dove vive | Quante varianti | Note |
| --- | --- | --- | --- |
| Arma, per famiglia | `src/resources/weapons/parts/`, modelli in `assets/art/3d/weapons/parts/` | 8 famiglie, 35 pezzi (testa, manico, legatura) | Il modello si costruisce dai tre pezzi; le armi gemelle vanno in entrambe le mani |
| Innesti | `src/resources/weapons/grafts/` | 16, fino a tre per arma | Gli innesti da tracce di creatura saranno bloccati finché Wren non scrive la riga corrispondente (campo `needs_line`, in arrivo dalla sessione Meccaniche) |
| Mantello | `src/resources/equipment/outfits/` | 4: di default, acqua, febbre, freddo | Cambia la texture del corpo; le tre varianti portano la resistenza già nel catalogo |
| Accessori | `src/resources/equipment/accessories/` | 4: cappello cerato, berretto di pelliccia, maschera di corteccia, kit del rilegatore | Agganciati alle ossa; solo estetici |
| Armi riposte | `EquipmentRig.show_weapons()` | schiena e fianco | L'arma attiva in mano, le altre riposte sul corpo |

## Schermata di personalizzazione

`src/ui/customization/customization_screen.tscn`, "Binder's bench". A sinistra si scelgono famiglia, testa, manico, legatura, tre innesti e mantello, con le statistiche calcolate dall'arma montata. A destra Wren ruota su un piatto girevole; si trascina col mouse per girarlo. Per ora è solo anteprima: non scrive nell'equipaggiamento del giocatore. Le famiglie senza moveset sono marcate come non ancora giocabili.

![Schermata di personalizzazione](../../production/qa/evidence/wren-customization/01-schermata-personalizzazione.png)

## Sei look di presentazione

Render dal modello di gioco in Godot (`tools/godot/render_wren_looks.tscn`), stessa luce e sfondo carta per tutti. Nessun credito Higgsfield usato.

![Tavola dei sei look](../../assets/art/concept/characters/wren/looks/wren_looks_tavola.jpg)

| # | Look | Mantello | Arma (testa / manico / legatura) | Innesto | Immagine |
| --- | --- | --- | --- | --- | --- |
| 1 | Apprendista | di default | puntale di ferro / pertica di frassino / spago cerato | — | `looks/wren_look_1_apprentice.png` |
| 2 | Palude | acqua | roncola / pertica di quercia / canapa catramata | cera d'api | `looks/wren_look_2_marsh.png` |
| 3 | Febbre | febbre | lesina gemella / impugnatura d'osso / tendine | dente di luccio | `looks/wren_look_3_fever.png` |
| 4 | Freddo | freddo | mazzuolo / manico corto di quercia / fasce di ferro | corno di bue | `looks/wren_look_4_cold.png` |
| 5 | Cacciatore | di default | dardo da balestra / calcio da caccia / fascia di cuoio | penna d'airone | `looks/wren_look_5_hunter.png` |
| 6 | Barcaiolo | acqua | arpione a uncino / corda di canapa / spago cerato | scaglia del Tarantasio | `looks/wren_look_6_boatman.png` |

Le immagini sono in `assets/art/concept/characters/wren/looks/`.

## Limiti noti

- Nella posa di riposo le armi puntano verso il basso; nei render i manici lunghi sono raddrizzati a mano.
- Cappello e berretto stanno sopra i capelli, che non si schiacciano.
- La maschera di corteccia è una fascia piatta, da rifare con un modello vero.
- Il cappotto non ha ancora fisica (SpringBone): segue le cosce con i pesi.

## Prossimi passi

1. Innesti bloccati in grigio nella schermata, appena `needs_line` è nel catalogo.
2. Collegare la schermata all'equipaggiamento reale del giocatore al rifugio ("Rest and read").
3. Segno d'inchiostro "rodato" sui pezzi usati, quando la sessione Meccaniche aggiunge lo stato.
4. Modelli finali degli innesti da tracce dei Warden.
