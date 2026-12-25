# Stoffe, carta e cera

PROTOTYPE - NOT FOR PRODUCTION. Spento nel gioco. Stato: concluso, in attesa di giudizio.

Ipotesi da provare: strati, pieghe e bagliori nascono da soli se si calcola quanta materia attraversa la luce. Luce che attraversa davvero panni, vele, tende, lanterne e candele.

## Problema

Oggi la stoffa contro sole riceve una quota fissa del proprio colore (`BACKLIGHT`): orlo, manica doppia e telo semplice lasciano passare la stessa luce. Tende e lanterne (`kit_surface`) sono muri opachi con un'emissione piatta. La candela non riceve nulla dalla sua fiamma.

## Come funziona

- **Stoffa e carta.** Dal colore dipinto si calcola quanta luce esce dall'altra parte (Kubelka-Munk). Due strati sono un foglio spesso il doppio: orli, cuciture, toppe e capi doppi diventano da soli più scuri **e** più saturi. Nessun colore di alone.
- **Pieghe.** Un raggio obliquo si disperde vicino al lato illuminato e passa di meno: la piega si disegna da sé.
- **Buchi della trama.** `g0^(strati/cos)`: luce diritta, non colorata, visibile solo guardando quasi verso il sole.
- **Ombre di chi sta dietro.** L'ombra si legge qualche centimetro oltre il telo, verso la luce. Così il capo non fa ombra a sé stesso (gli altri suoi strati contano come spessore), mentre palo e persona si vedono.
- **Lampada dentro.** La luce diretta passa dalla parete; in più si somma quella che le pareti si rimandano, che schiarisce anche le sagome in ombra.
- **Candela.** La fiamma illumina la pozza, la luce entra ed esce dal fianco secondo la profondità sotto la pozza (lastra di Burley). Il blu si perde prima, quindi il bagliore scende sempre più caldo. Spenta resta cera che ammorbidisce il sole.
- **Trama.** Una mappa di spessore da 512 px: le mipmap la spengono con la distanza.

## Avvio

```sh
python3 -I tools/bake_layers.py <clothesline_6.glb del gioco> tmp_assets/clothesline_6_layers.glb
tools/run.sh /tmp/prova [01,06] [prima|dopo]
python3 -I tools/confronto.py /tmp/prova shots/confronto.jpg 2
python3 -I tools/misura.py /tmp/prova
python3 -I tools/test_math.py    # esito nel codice di uscita
```

`bake_layers.py` scrive strati e distanza dall'orlo nell'alfa di `COLOR_0`, oggi inutilizzato: zero byte in più.

## Numeri (rendering software 960x540, luminanza lineare dei soli pixel cambiati)

| Scena | Nuovo / oggi |
|---|---|
| Vela a 15 gradi contro sole | x1,72 |
| Bucato contro sole | x1,12 |
| Bucato, luce radente | x0,74 |
| Bucato a mezzogiorno | x0,90 (circa -5% sui valori dello schermo) |
| Tenda a mezzogiorno | x0,92 (circa -3 o -4% sui valori dello schermo) |
| Bucato in ombra piena, candela spenta al buio | x1,01 e nessuna differenza |

Prove: due strati uguali a `T1T2/(1-R1R2)` entro 1e-15; foglio contro 4000 fettine, errore 1,4e-4; candela contro un cammino di fotoni, errore tipico 32% con la fiamma e 0,021 (scarto quadratico) al sole.

## Limiti

- A mezzogiorno il bianco steso perde un po' di luce: per restituire quanto oggi dovrebbe dare più di quanto riceve. In luce lineare la regola del 5% non è rispettata.
- La luce radente è più scura di un quarto: più volume, meno chiarore.
- La sfumatura delle ombre dietro il telo è quella delle impostazioni del gioco (fissa). Quella che cresce con la distanza chiede `light_angular_distance` 0,5 sul sole (scena 15), che costa su tutta l'immagine.
- Una tenda blocca la luce verso il prato: attorno resta buio. Una lanterna piccola non fa ombra alla propria lampada (`shadow_caster_mask`).
- `lamp_share` e `flame_share` riducono la luce ricevuta da carta e cera: le lampade del gioco sono più forti di una fiamma vera. È una scelta di esposizione, non fisica.
- Attraverso il telo non si vede il fondo, solo le ombre; l'ombra del telo a terra resta piena.
- Vela, tenda, lanterne e candela, qui, sono modelli di prova; il bucato è quello del gioco.
- Sfarfallio a 16 m, spostando la camera di mezzo pixel (differenza media su 255): oggi 2,14, nuovo 2,69, nuovo senza trama 2,33. La trama non è del tutto a zero.
