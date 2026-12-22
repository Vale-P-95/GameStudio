# Prompt Higgsfield: Leprecauno e Fate (metodo multivista, volto dalla base)

22/12/2026. Prime due creature del piccolo popolo chieste da Valerio: il leprecauno è un commerciante, le fate stanno a Stillmere.
Fonti: `design/bestiary/bestiario.md`, `design/bestiary/schede-dettaglio/villaggi-notte.md` (Leprecauno) e `stillmere.md` (Fate),
`design/mechanics/creature-di-contorno.md` (ruoli), `design/art/guida-prompt-higgsfield.md` §7, `design/art/standard-qualita-creature-3d.md`.

| Soggetto | Tavola (job, crediti) | Viste caricate, in ordine | Base 3D (job, crediti) |
| --- | --- | --- | --- |
| Leprecauno | `60c2523c-5927-469e-8aa6-68ad71c9d8bb`, 1,5 | fronte, retro, sinistra, destra | `14ef3f6a-8f16-4890-945e-9afd83411ba0`, 22 |
| Fate | `52b727aa-cf89-4582-b243-cd96adc32b40`, 1,5 | fronte, retro, sinistra | `ce4ad341-00c1-4d75-a6a8-ee19b8d231bc`, 22 |

Tavole: `seedream_5_5`, 2k, 16:9, accettate al primo tentativo. Basi: `hunyuan3d_v3_1_image_to_3d`, PBR, 500.000 facce, `Normal`.
Totale: 47 crediti, come da preventivo.

File: `assets/art/concept/creatures/<id>/<id>_tavola_multivista.jpg` e `<id>_{fronte,retro,sinistra,destra}.png`, le viste date al generatore.
Basi grezze: `/mnt/project-files/creature-test/3d/{leprecauno_base,fate_base}.glb`.

## Correzioni a mano sulle viste (gratuite, prima della base)

- Iridi coperte con un bianco piatto in tutte le viste: gli occhi si modellano dopo, sulla forma esatta che resta tra le palpebre.
- Pezzi chiari della fata (petali, polpaccio) che il ritaglio dallo sfondo aveva bucato: riempiti con l'originale.

## Lezioni

- Le quattro viste dirette e pulite danno retro, zaino e mani giusti al primo colpo: qui la terza e la quarta vista sono servite.
- **Asimmetrie:** la base ha messo una scarpa anche al piede scalzo. I dettagli diversi tra destra e sinistra vanno controllati per primi.
- **Emblemi inventati:** sul cappello è comparso uno stemma che sembrava una sigla. Cercare sempre scritte e loghi non chiesti.
- Le ali non vanno nella tavola: sottili e trasparenti, la base le farebbe spesse. In Blender sono quattro griglie con una texture.

## leprecauno-ref

```text
Orthographic character turnaround plate for a stylized 3D fantasy action RPG, made as the exact reference for building a 3D model, one single 16:9 image on a plain flat neutral mid-grey background (#8C8C8C), no floor, no cast shadows. Four full-body views of the SAME small old man in one row, left to right: front view, left side view (nose pointing to the left edge), back view, right side view (nose pointing to the right edge). All four exactly the same height and scale, shoe soles on the same baseline, generous empty space between figures, nothing overlapping, nothing cropped.
SUBJECT: a leprechaun from old Irish folktales, a solitary fairy shoemaker turned travelling merchant, 90 cm tall, about three and a half heads tall, a withered, wiry, slightly hunched little old man with a big head, big ears and big clever hands; sly, proud, sharp, not cute and not a clown. Silhouette in one phrase: a cocked hat, a red coat and a chest of drawers with legs.
FACE CLEAR: weathered nut-brown skin #B98260 with deep clean smile wrinkles, long bent nose, high cheekbones, pointed chin, thin closed mouth with one crooked corner, long ears with rounded tips; large round eyes, bright gold-green iris #C9A93A with a round dark pupil, as bright as a frog's eyes, thick lids. Hair: short iron-grey #8E8A82 locks swept back behind the ears; two thick solid grey eyebrows; clean-shaven except for one short pointed grey tuft under the chin. No strand in front of the face.
CLOTHES: a brick-red #A33A2C square-cut wool coat to the knees, with wide turned cuffs and a stand collar, thin old-gold braid on the edges; its signature: the front carries neat vertical rows of round gold coin buttons #D9A441, each button a different flat old coin, big and thick, sewn close together, three rows on the chest. Under it a cream shirt collar #E6D9B8. Thick dark-brown leather cobbler's apron #5B3B26 from the waist to the knees with one front pocket holding a small hammer. Brown knee breeches #6B5236, thick ochre knitted stockings #B8975A. ONE SHOE ONLY: on his left foot a beautiful polished black leather shoe with a big square brass buckle; on his right foot no shoe, only the ochre stocking with a neat darned patch on the toe. Hat: a small dark-brown three-cornered cocked hat #3E2C22 with a gold braid edge, worn low behind the forehead, showing the whole forehead.
PACK: on his back a sturdy small wooden chest of drawers #8A5A34, as wide as his shoulders and as tall as his torso, carried with two wide leather shoulder straps: three rows of little drawers with round brass knobs, closed, a rolled cloth tied on top, one unfinished brown shoe hanging solid against its side. It is a shoemaker's bench and a shop counter.
POSE: neutral relaxed A-pose, arms slightly away from the coat, empty hands open with separate fingers, legs apart, mouth closed, identical in every view.
LIGHTING: flat, even, shadowless studio light from the front, no rim light, no highlights painted on the surfaces, pure local colour.
STYLE: stylized storybook 3D look with clean thin sepia outlines #4A3021, painterly soft forms, saturated but harmonious colours, chunky readable shapes, crisp clean detail in face, hands, cloth and leather, no film grain, no paper texture, no vignette.
CONSTRAINTS: original design, no green clothing, no shamrock, no pot of gold, no pipe, no belt buckle on the hat, no red beard, no text, no labels, no logos, no watermark, no writing on the coins, no smoke, no glow, no particles, no extra views, no insets, no props in the hands, not resembling any existing mascot, film or game character.
```

## fate-ref

```text
Orthographic character turnaround plate for a stylized 3D fantasy action RPG, made as the exact reference for building a 3D model, one single 16:9 image on a plain flat neutral mid-grey background (#8C8C8C), no floor, no cast shadows. Four full-body views of the SAME small fairy woman in one row, left to right: front view, left side view (nose pointing to the left edge), back view, right side view (nose pointing to the right edge). All four exactly the same height and scale, toes on the same baseline, generous empty space between figures, nothing overlapping, nothing cropped.
SUBJECT: a marsh fairy of the reed beds from old Irish and British folktales, an adult woman 35 cm tall, about five and a half heads tall, slim, long-limbed and light, with a large head, long neck, long hands and long narrow bare feet; ageless, calm, curious and a little proud, kind to the polite and dangerous to the rude, not a child and not a doll. Silhouette in one phrase: a bulrush that turned into a lady.
FACE CLEAR: an adult face, wide high cheekbones, small straight nose, narrow chin, small closed mouth with a faint knowing smile; skin pale moss-ivory #DDE0C4 with a soft green blush #9DB38A on cheeks, nose tip and fingertips; very large almond eyes slightly slanted, clear green iris #5E9A6A with a dark vertical oval pupil, clean dark upper lid; long leaf-shaped pointed ears lying back; two thin solid eyebrows. The whole forehead, eyes, cheeks and mouth are free of hair.
HAIR: one compact smooth solid mass like a ripe bulrush head, warm brown #7A5232, swept up and back into a tall rounded velvety crest above and behind the head, bound at its base by a thin green reed band, with a few thick pale cream #E6D9B8 seed-fluff tufts at the back of its tip. No loose strands.
CLOTHES: a sleeveless close bodice of overlapping long sage-green #7E8F5A reed leaves with clear central veins, crossing over the chest up to the collarbones; an opaque bell-shaped skirt to mid-calf made of two layers of thick rounded water-lily petals, cream #F2EBDA turning to soft pink #D9A79A at the tips, over an under-layer of sage leaves; a belt of twisted ochre reed #C9A961 with one small round snail shell as a clasp; reed-cord bracelets on wrists and ankles. Bare back between the shoulder blades, with two small smooth ochre bumps where wings attach. NO WINGS in this plate: wings are built separately.
POSE: neutral relaxed A-pose standing on her bare feet, arms held about 35 degrees away from the body, empty hands with five separate fingers, legs slightly apart, mouth closed, identical in every view.
LIGHTING: flat, even, shadowless studio light from the front, no rim light, no highlights painted on the surfaces, pure local colour.
STYLE: stylized storybook 3D look with clean thin sepia outlines #4A3021, painterly soft forms, saturated but harmonious colours, chunky readable shapes, crisp clean detail in face, hands, leaves and petals, no film grain, no paper texture, no vignette.
CONSTRAINTS: original design, fully dressed, no wings, no wand, no crown, no jewels, no text, no labels, no logos, no watermark, no smoke, no glow, no particles, no thin transparent parts, no extra views, no insets, no props in the hands, not resembling any existing film, toy or game fairy.
```
