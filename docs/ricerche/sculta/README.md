# Prova di Sculta (24/12/2026)

**Esito: non lo adottiamo.** Per la produzione resta Blender. Sculta si può riprovare se cresce, o per una bozza veloce di un meccanismo.

![Confronto](confronto.jpg)

## Che cos'è e da dove viene

- Repo ufficiale: <https://github.com/wrong-nebula/sculta> (commit `1c43ab1`, versione 0.5.0), compilato nel cloud con `cargo build --release -p sculta-cli`. Non è stato installato sul PC.
- Licenza GPL-3.0-or-later. Usarlo come programma esterno non rende GPL il gioco, e i GLB che produce con geometria nostra restano nostri (vedi <https://www.gnu.org/licenses/gpl-faq.html#GPLOutput>). Non copiare nel repo il suo codice, né le sue macro di libreria.
- Scrive modelli con un linguaggio proprio; non dipinge né calcola texture, non fa scheletri e rimanda a Blender per questi.

## Come è stata fatta la prova

Due soggetti: la casa A di Hollow Plains (contro `tools/blender/hollow_plains_house_kit.py`) e il carro a vela della tavola 222 (scritto da zero in entrambi i modi: `carro.sculta`, `carro_blender.py`).
Stesso atlante 4K (`hp_house_kit`), stesso materiale, stessa linea seppia `land_line.gdshader`, stesse luci, in Godot 4.7.2 con renderer software (Compatibility, non Forward+).

| Misura | Blender | Sculta |
|---|---|---|
| Carro: lunghezza dello script | 7.200 caratteri | 4.500 caratteri (1,6 volte meno) |
| Carro: tempo di esecuzione | 1,5 s | meno di 0,1 s |
| Carro: triangoli, superfici | 5.682, 1 | 6.320, 1 |
| Casa: triangoli | 52.210 | circa 74.000 (casa più 5 gruppi d'erba) |
| Casa: tempo di esecuzione | 20 s per tutto il kit (6 case, 3 LOD, esterni) | circa 1 s per una casa, senza LOD né collisione |
| Qualità del carro | uguale | uguale |
| Qualità della casa | migliore: pietre irregolari con giunti a inchiostro, venatura del legno, camino | più squadrata e piatta, pietre come mattoni |

Il confronto sulla casa non è alla pari per impegno: il kit Blender ha avuto molti più giri di rifinitura.
I token totali non sono misurati. La lunghezza dello script è solo una parte del consumo, accanto a letture, immagini di controllo e correzioni.
I vantaggi dichiarati dagli autori (3,5 volte meno token) vengono da pezzi meccanici semplici e non li abbiamo visti a questa misura.

## Trappole trovate

- Un'unione di pezzi che si toccano **perde le UV senza avvisare**: il GLB esce con UV a scatola su tutto l'atlante. Servono pezzi separati o `inst()`.
- `box_uv(rect=..., axis=...)`: con `axis` il riquadro dell'atlante viene ignorato.
- Limiti per esecuzione: 8.192 chiamate di macro, 32.768 passi di comprensione, 512 copie per `inst()`. L'erba della casa va divisa in più file.
- `casa.sculta` è la versione finale dopo gli aggiramenti, con i pezzi di legno scritti uno per riga. L'erba non è inclusa.

## Perché non adottarlo

Il risparmio misurato è piccolo, Blender non è il collo di bottiglia, i nostri script riusano le librerie di `village_kit` che Sculta non può usare, e due catene di modellazione vanno mantenute entrambe.
