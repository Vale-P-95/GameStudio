<!-- PROTOTYPE - NOT FOR PRODUCTION -->
# Grafica nuova: quattro prototipi (24/12/2026)

Scene separate con forme procedurali. Il gioco non è modificato. Tutte le misure sono del cloud
(senza scheda grafica): **nessun millisecondo vale per la GTX 1660**.

| Cartella | Che cosa fa | Risultato in breve | Prossimo passo |
| --- | --- | --- | --- |
| `ombre-orizzonte` | ombre lunghe da una mappa in pianta, Godot fermo a 60 m | draw d'ombra 21-50 contro 91-142 del gioco a 190 m | provarla sul terreno Terrain3D e misurare sul PC |
| `pennellate-stabili` | ciuffi dipinti in lontananza, ancorati alle superfici | contrasto locale lontano 4,1 -> 7,4 | giudizio di Valerio sulla resa; controllare MSAA 2x |
| `regista-fotogramma` | lavori pesanti a piccoli passi entro il fotogramma | fotogrammi oltre 16,7 ms da 229 a 2 (banco simulato) | agganciarlo all'erba (`grass_ring.gd`) |
| `lontananza-in-cartolina` | il lontano si ridisegna di rado | draw da circa 500 a 100 da fermi; si rompe dall'alto | in attesa: prima serve una misura che dica se il lontano pesa |

`fonti/` dice che cosa esiste già fuori e che cosa è nostro. Di ogni idea la base è nota; nostre sono
le varianti descritte nei singoli README.
