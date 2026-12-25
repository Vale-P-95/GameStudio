# Riferimento: la verità sull'aria

> PROTOTIPO, non va nel gioco. Stato: **finito**, serve a giudicare gli altri prototipi.

**Che cosa prova.** Quanto sbaglia un'aria veloce. Per saperlo serve un'aria giusta: qui ogni punto dello schermo fa 512 passi fino alla superficie (o fino a 400 m) e a ogni passo chiede al motore "qui arriva il sole?". È lentissima apposta.

## Come si usa

```
./scatto.sh riferimento/scatta.gd -- bosco casa valle muro      # foto e dati in out/riferimento/
./scatto.sh riferimento/nuda.gd                                 # le stesse viste senz'aria
SIZE=320x180 ./scatto.sh riferimento/verifica.gd                # esce con errore se qualcosa non torna
```

Altri comandi di `scatta.gd`: `passi=512`, `aria=res://mia.glslinc`, `uscita=res://cartella`, `fotogrammi=10 avanza=0.2` (la camera scorre a destra di 0,2 m ogni foto). Con il PC occupato conviene una vista alla volta.

Per ogni vista escono:

| File | Contenuto |
|---|---|
| `bosco.png` | la foto finita |
| `bosco_aria.bin` | 4 numeri a 32 bit per punto, dall'alto: luce dell'aria (r, g, b) e trasmittanza |
| `bosco_scena.bin` | la scena senz'aria, in luce lineare |
| `bosco_distanza.bin` | metri dall'occhio alla superficie (1e9 = cielo) |
| `bosco_luce.exr` | luce e trasmittanza, da aprire in Krita o Blender |
| `bosco.json` | misure, sole, cielo, fase e impronta dell'aria usata |

## Provare l'aria di un altro pezzo

Si passa il testo GLSL con le tre funzioni del patto (`heavy_sigma`, `sun_through`, `local_air`):

- solo formule: basta `aria=res://...`;
- con texture o buffer: da script, `truth.air = testo` con le proprie risorse dichiarate su `set = 1`, e `truth.air_uniforms` che restituisce l'elenco dei `RDUniform`. L'esempio che funziona è `FROM_CARD` in `verifica.gd`;
- la macro `SUNWARD` dà la direzione verso il sole;
- in più, facoltativa: `#define HAS_SKY_THROUGH` e `float sky_through(vec3 p)`, quanta luce del cielo arriva lì (dentro una stanza ne arriva poca). **Non è nel patto:** chi confronta un metodo che non la conosce la toglie dall'aria di prova.

**Il confronto è onesto solo se i numeri sono gli stessi** su tutti e due i lati (sono nel `.json`):

- sole = colore lineare × energia × π; cielo = colore d'ambiente lineare × energia;
- fase = `mix(HG(0.75), HG(-0.2), 0.35)`;
- portata 400 m, ombre fino a 160 m, oltre tutto illuminato.

## Misurato

Verifica contro risultati calcolati a mano, a 320×180 (errori in parti di 1):

`verifica.gd` passa anche quando la lancia il controllore indipendente (`controlli/matematica.md`), che segnala due buchi: non si accorge se mancano `sun_through` o `sky_through`. I singoli errori si leggono a schermo lanciandola.

Le ultime due prove "sbagliate apposta" servono a sapere che il controllo se ne accorge.

**Quanto è esatta la verità.** 512 passi contro 2048, a 640×360: errore medio della luce 0,04–0,10%, al 95% dei punti 0,18–0,40%, trasmittanza sotto 0,0004. In chiarezza vista: 0,07 su 100 al 95%, 0,6 nel punto peggiore. Sotto questi valori un metodo non si può giudicare.

Tempo nel cloud, disegno software con il processore condiviso: 20–30 s a vista da soli, molto di più in compagnia.

## Limiti

- L'ombra è quella dell'atlante del motore: stessa grana (4096 punti, 4 cascate) e stessi errori. È giusto per giudicare i metodi, che leggono lo stesso atlante; non è un'ombra perfetta.
- Oltre 160 m l'aria risulta tutta al sole, anche dietro i monti.
- L'aria non fa ombra a sé stessa e la luce rimbalza una volta sola: così dice il patto.
- L'aria di prova mostra i conti, non lo stile: in `muro` il raggio si accende entrando nella nebbia bassa, in `valle` c'è troppo poca differenza fra sole e ombra.
- Camera e sole devono stare fermi mentre lavora. Va agganciato prima del primo fotogramma. Vale per Godot 4.7.2: trova l'atlante con un trucco sugli interni del motore (studio 03, §3).
- `out/nuda/muro.png` e `creste.png` erano di prima dell'ultima modifica alla valle: per i confronti usare `out/riferimento/nuda/`.
