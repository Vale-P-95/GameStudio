# Nubi: ombra delle nuvole e foschia di distanza

**PROTOTYPE - NOT FOR PRODUCTION.** Stato: in corso, manca la misura sul PC.

**Domanda.** Le stesse nuvole dipinte nel cielo possono fare ombra insieme sul terreno e nell'aria, e la distanza può avere due colori invece di un velo grigio?

## Che cosa fa

- `nubi.glslinc`: `sun_through(vec3 p)` dice quanto sole arriva a un punto, da 0 a 1. Usa lo stesso disegno del cielo del gioco (`storybook_sky`), quindi cielo, suolo e aria sono d'accordo.
- `lontano.glslinc`: `far_air(...)` calcola la foschia lungo lo sguardo con due strati, uno basso nella valle e uno alto e sottile. Al sole prende la sua tinta, sotto le nuvole resta blu. `far_near_weight(t)` spegne l'aria vicina fra 120 e 160 m, dove comincia la foschia.
- `nubi_map.gd`: prepara la mappa delle nuvole. `comune.gd`: tutti i numeri (nuvole, foschia, luce delle ore).
- `resa.gd`, `misura.py`, `foglio.py`: immagini, misure contro i bersagli, tavole riassuntive.

Col sole basso la luce dentro la foschia è più dorata di quella sul terreno, a pari luminosità: attraversa più aria (`air_light` in `comune.gd`).

## Come si prova

```
./scatto.sh nubi/prova.gd                      # numeri, pochi secondi
./scatto.sh nubi/resa.gd                       # immagini in out/nubi, circa 3 minuti
python3 nubi/misura.py && python3 nubi/foglio.py
```

## Misurato (disegno software, 25/12/2026)

| Prova | Esito |
|---|---|
| Stesso disegno del cielo del gioco | 2000 punti, differenza 0 |
| Ombra a terra e in aria sullo stesso raggio, bordo netto | scarto massimo 0,004 (un gradino della mappa a 8 bit) |
| La stessa col bordo sfumato | scarto massimo 0,14 col sole a 14°, 0,06 a 52°: voluto, la sfumatura cresce con la distanza dalla nuvola |
| Aria a 1 cm dal suolo | scarto 0,002; sopra le nuvole il sole passa tutto |
| Formula contro 4096 passi | errore medio della luce 0,07% col sereno, fino a 1,9% con le nuvole; raggio peggiore 13% (limite 15%) |
| Raggi limite (verticali, orizzontali, 100 km, sole sotto l'orizzonte) | 784 raggi, 0 valori rotti |
| Raccordo a 160 m | nessun gradino; la pendenza cambia dell'1% (sereno) e del 3% (nuvole) |

Il raccordo prima risultava bocciato, ma l'errore era nella prova: moltiplicava 8192 numeri quasi uguali a 1 e accumulava arrotondamenti.

**Bersagli** (`docs/ricerche/aria-volume/04`, §3), vista `creste`, sole basso / alto:

| Bersaglio | Prima | Ora | Voluto |
|---|---|---|---|
| B1 nero vicino | 0 / 0 | 0 / 0 | fino a +2 |
| B2 nero in fondo | +41 / +46 | +42 / +47 | +40/+55 |
| B3 fra seconda e terza cresta | **+3,6** / +7,2 | +5,9 / +9,5 | +8/+12, bocciato sotto 4 |
| B5 saturazione del fondo | 0,15 / 0,35 | 0,42 / 0,30 | 0,3-0,6 |
| B6 sole meno ombra di nuvola | 21-23 / 15-17 | 21-24 / 15-19 | +18/+28 |

Nessun bersaglio bocciato.

## Letture e byte

- Mappa delle nuvole: 1024×1024 a 8 bit con riduzioni, 1,4 MB. Il rumore del cielo ne pesa altri 1,4; nel gioco esiste già e si può condividere.
- `sun_through`: 4 letture della mappa più la media. La media è una costante: calcolandola una volta sola si resta a 4, altrimenti sono 8.
- `far_air`: 12 tratti con 2 richieste ciascuno, cioè 96 letture per raggio (192 se la media non è messa da parte). Con `FAR_STEPS 8` sono 64, con errore peggiore 19% invece di 13%.
- Preparare la mappa: 3 letture per punto, circa 3 milioni. Serve quando cambia il sole; per il solo vento basta spostarla con `nubi_shift`.
- Tempo sulla GTX 1660 Super: **non misurato**.

## Limiti

- Vista `valle`: B2 è +16 col sole basso e +5 col sole alto, sotto il bersaglio. `misura.py` la dà come non valida perché vicino c'è solo prato illuminato, senza un nero da cui staccarsi. Non è una promozione.
- Vista `creste`, sole basso: dal medio piano alla prima cresta il salto è +23, più del voluto. Sono materiali diversi.
- B4 (contrasto del fondo) qui non vale: le creste di prova hanno una tinta piatta.
- Nuvole piatte a 300 m: niente spessore. Col sole sotto 6° l'ombra si spegne piano.
- `far_air` da sola non vede l'ombra delle montagne: lontano l'aria è tutta al sole, tranne sotto le nuvole.
- Le ombre che si muovono non sono state guardate in video.
