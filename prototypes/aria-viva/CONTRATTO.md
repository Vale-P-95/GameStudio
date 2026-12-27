# Aria viva: patto fra i prototipi

Tutti i pezzi si provano sulla stessa valle (`comune/valle.gd`) e devono poter lavorare insieme. Chi scrive un pezzo tocca **solo la sua cartella**.
Studi da leggere per sezione: `docs/ricerche/aria-volume/01…04`. Comando: `./scatto.sh <script.gd> -- argomenti` (disegno software: 640×360, poche viste alla volta).

## Grandezze (metri, secondi, luce lineare)

- `sigma(p)`: estinzione per metro. Albedo dell'aria 1 (nebbia d'acqua) salvo la polvere, che ha una tinta propria.
- Luce che arriva all'occhio lungo un raggio: `∫ T(t) · sigma · (Sole · fase(mu) · visto(p) · nuvola(p) + Cielo(p)) dt`; `T = exp(-∫ sigma dt)`.
- Fase: due lobi HG, normalizzati a 1 sulla sfera. `mu = dot(direzione del raggio, verso il sole)`: con mu = 1 si guarda il sole ed è il massimo.
- L'aria è **lungo il raggio**, non lungo la profondità della camera.
- Dentro una tratta omogenea si integra in forma chiusa; `(1-exp(-x))/x` con la serie per x piccolo.

## Pezzi e che cosa offrono agli altri

| Cartella | Pezzo | Offre |
|---|---|---|
| `flusso/` | aria pesante che scorre (acque basse) | `aria_pesante.glslinc`: `float heavy_sigma(vec3 p)`; texture `RGBA16F` = (quota della cima meno `ref`, densità 1/m, u, v) e finestra `vec4(origine x, z, lato, ref)` |
| `nubi/` | nuvole che oscurano suolo e aria, foschia di distanza | `nubi.glslinc`: `float sun_through(vec3 p)` 0…1; `lontano.glslinc`: formula chiusa della foschia ad altezza e due tinte (al sole, in ombra) |
| `vapore/` | sorgenti locali: vapore, polvere, fumo basso, stanze | `vapore.glslinc`: `vec4 local_air(vec3 p)` = (tinta, sigma), da un buffer di al massimo 64 sbuffi |
| `volume/` | volume di celle nostro, messo nella storia della nebbia del motore | consuma i tre sopra; ombra vera dall'atlante del sole |
| `frazione/` | alternativa: frazione illuminata con pochi passi + formula chiusa | stesso ingresso, stessa uscita, per il confronto |
| `riferimento/` | la verità: 512 passi per punto, lentissima | immagini per misurare l'errore degli altri due |
| `terra/` | aggancio al gioco vero | quota del suolo e degli ostacoli in una texture `RG32F` (suolo, cima) che segue la camera; vento, sole e tinte dal ciclo del giorno |

I file `.glslinc` sono testo GLSL puro senza `#version` né `layout`: chi li usa li inserisce nel proprio codice e passa texture e costanti come argomenti o macro documentate in testa al file.

## Regole

- Godot 4.7.2, Forward+, `RenderingDevice` e `CompositorEffect`. Niente addon. Codice, commenti e nomi in inglese; README e testi per Valerio in italiano semplice.
- Tipi statici, commento di documentazione sulle funzioni pubbliche, `gdlint` e `gdformat --check` puliti, risorse della scheda liberate.
- Ogni pezzo ha `README.md` (che cosa fa, come si prova, misurato, limiti) e una prova numerica che esce con errore se fallisce.
- Budget sulla GTX 1660 Super in QHD per tutta l'aria: circa 1 ms e 60 MB. Dal cloud si danno solo conteggi (celle, letture, byte) e stime dichiarate come stime.
- Niente velo grigio: neri del primo piano al massimo +2 di chiarezza (0-100); aria al sole più chiara di quella in ombra di 18-28, con due tinte diverse; ombra che vira al blu, non al grigio.
- Bordi: niente gradini, scie, aloni o sfarfallio. Si guarda anche in movimento.
- Prima di dire "fatto" si aprono le immagini e si guardano davvero; i difetti si scrivono.
