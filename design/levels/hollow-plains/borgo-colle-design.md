# Borgo sotto la rovina: un colle vero

Disegno per la voce 6 di `design/art/revisione-grafica-2026-12-22.md`. Concept:
`assets/art/concept/environments/hollow-plains-insieme-borgo-sotto-rovina.jpg`. Profilo: `borgo-colle-profilo.png`.
La scena si tocca solo dopo l'unione delle PR 435 e 436, che modificano le Pianure.

## Perché oggi sembra un disco

La cima è già 34 m sopra la pianura, ma la salita si spalma su circa 150 m (media 13 gradi), i muri
seguono anelli quasi concentrici e `no_cliffs` (raggio 46 m) toglie la roccia da tutto il colle.

## Cosa cambia

1. **Sperone di roccia.** A monte e sui fianchi il terreno cade a picco (18 m in circa 15 m in pianta):
   `CliffDressing` lo veste di roccia. `no_cliffs` si restringe ai soli ripiani costruiti.
2. **Pianta allungata e irregolare.** Una dorsale lungo le mura di cresta, due speroni di roccia con alberi
   spinosi, niente anelli.
3. **Mastio su un masso** 8 m sopra la corte (oggi 4,6): è il punto più alto visto da ogni strada.
4. **Ripiani a valle più netti**: corte 49, case 43 e 40, orti 35, piede 30 (quote in metri). Ogni salto
   di 5 m ha due rampe di scale sfalsate, con pianerottolo.
5. **Arco grande sul filo del cielo**, al bordo della corte, come nel concept.
6. **Intorno**: piede del colle con massi e cespugli, così non c'è il bordo netto con la pianura.

## Cosa resta

Case, colombaia, arnie, orti, ruscello, sentiero e posizioni in pianta: cambiano solo le quote.

## Da concordare

- Interni (porte delle case): ogni casa mantiene posizione e imbardata, cambia la quota.
- Telecamera e scale: rampe `stairs_worn_curve` (salto 3,25 m) in coppia; verificare passo e camera.

## Verifiche prima dell'unione

Percorso a capsula dal sentiero al mastio e ritorno, ogni porta raggiungibile, schermate accanto al concept.
