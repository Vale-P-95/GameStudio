# Posa da fermo di Wren con la spada (2/1/2027)

Due tavole `gpt_image_2_6`, 16:9, 1k, qualità medium: **2 crediti** (saldo da 137,42 a 135,42), approvati da Valerio il 2/1/2027 alle 17:03 UTC. A 2k il preventivo era 1,75 l'una, oltre il tetto. Nessun altro tentativo, nessun video. **Approvate entrambe da Valerio il 2/1/2027 (D-156):** B quando è tranquillo, A quando c'è un pericolo.

| Variante | Job | File |
| --- | --- | --- |
| A, in allerta | `67d0f3f2-4388-4195-83bd-dc81d2f88af8` | `assets/art/concept/characters/wren/posa-spada/chr_wren_posa-spada_a_01.jpg` |
| B, calmo | `7f5bff7f-02b2-4a22-9271-d1fe7020f873` | `assets/art/concept/characters/wren/posa-spada/chr_wren_posa-spada_b_01.jpg` |

[Posa di oggi accanto alle due varianti](../../../production/qa/evidence/wren-posa-spada/0-oggi-e-varianti.jpg). La posa di oggi è fotografata nel gioco con la presa della PR 1135.

Riferimenti allegati, in `/mnt/project-files/wren/posa-spada-2027-01-02/`: `riferimento-1-wren.png` (Wren nel gioco senza giacca, D-138 e D-144) e `riferimento-2-spada-presa.png` (tavola della spada e presa approvata, D-155). `wren/tavole-definitive` e `wren/definitivo-godot` hanno ancora la giacca: per il vestito non si usano.

## Controllo

- **Tornano:** cinque dita, presa a una mano sotto la guardia, spada di circa 0,92 m (A, di lato) e 0,93 m (B, di lato) misurata sull'altezza di Wren, vestiti e lati di bracciale, borsa e fodero. Nessuna scritta.
- **A, da correggere sul modello:** di fronte punta della spada e piedi non combaciano con lato e retro. Vale la vista di lato: piede sinistro avanti. Punta a circa 50 cm da terra invece di 30. Gambe più larghe del chiesto.
- **B, da correggere sul modello:** il peso sulla gamba dietro si vede poco; la bocca del fodero è disegnata chiusa da un tappo di bronzo. Punta a circa 23 cm da terra invece di 15.

## Prompt

Uguale per le due, cambia solo il blocco `POSE`.

```text
PURPOSE: pose reference plate for a realistic third-person medieval fantasy action RPG. An animator will copy this standing pose onto the 3D model, so joints, weight and sword angle must read clearly.

REFERENCES: image 1 is the character, already in the game: same man, same face, hair, body and clothes (front, back, and two close views). Ignore his old stiff pose and the sheathed sword there. Image 2 is his sword and scabbard (top) and the exact way his right hand holds the grip (bottom).

SUBJECT: a lean man of 20, 1.80 m tall. He wears only: close-fitting unbleached linen shirt with sleeves rolled to the elbow, sage green ribbed quilted sleeveless doublet with short stand collar, brown leather belt with round iron buckle, small leather pouch on his right hip, leather bracer on his LEFT forearm, dark brown wool trousers, brown leather boots with turned-down cuffs. One empty dark leather scabbard hangs on his LEFT hip, pointing down and back. One sword only, 1.0 m long overall, in his RIGHT hand: dark grey leaf-shaped steel blade, short bronze crossguard, dark leather grip wrapped with cord, bronze pommel.

[POSE]

LAYOUT: one single 16:9 image, three full-body views of the SAME man frozen in the SAME pose, in one row, same scale, feet on one baseline, wide empty space between them, nothing cropped or overlapping. Left: front view, his right hand and the sword appear on the left of the picture. Centre: exact side view from his RIGHT side, he faces the right edge of the picture, sword arm nearest to the viewer, the full blade visible pointing right and down. Right: back view, the sword hand appears on the right of the picture. Camera at waist height, long lens, no perspective distortion.

LIGHT: soft even studio light, plain flat mid-grey background, faint contact shadow under the boots.

STYLE: realistic, physically plausible, natural human anatomy, five fingers on each hand, grounded worn materials, no drawn outlines, no painterly strokes.
CONSTRAINTS: no jacket, no text, no labels, no arrows, no logos, no watermark, no existing franchise designs, original design.
```

**A**

```text
POSE, wary and ready: he has just heard something and is about to move. Feet a little wider than the shoulders, LEFT foot half a step forward and pointing ahead, RIGHT foot behind and turned outward, both soles flat. About 60 percent of the weight on the bent RIGHT back leg, both knees soft, hips slightly lowered. Torso turned about 25 degrees toward the sword side and leaning slightly forward, shoulders low. RIGHT arm: elbow bent and behind the hip line, hand beside the right hip, a hand's width away from the body, wrist straight, one-handed grip just under the crossguard. Blade slopes forward and down, the tip ahead of the feet and about 30 cm above the floor, clear of both legs. LEFT hand open and relaxed in front of the waist, elbow bent, fingers loosely apart. Head level, eyes straight ahead.
```

**B**

```text
POSE, calm and sure of himself: he holds his ground and watches, saving strength. Feet shoulder width apart, RIGHT foot half a step forward with its knee relaxed, LEFT foot behind and turned outward, both soles flat. About 70 percent of the weight rests on the nearly straight LEFT back leg, so the left hip sits higher and the right hip drops, a natural contrapposto. Torso upright, chest facing ahead, right shoulder a little lower than the left. RIGHT arm hangs long and loose, elbow only slightly bent, hand in front of the right thigh and clear of it, wrist straight, one-handed grip just under the crossguard. Blade slopes forward and down, the tip ahead of the right foot and about 15 cm above the floor, clear of both legs. LEFT hand rests on the mouth of the empty scabbard at the left hip, thumb over its bronze rim, steadying it, left elbow relaxed and slightly back. Head level, eyes straight ahead.
```
