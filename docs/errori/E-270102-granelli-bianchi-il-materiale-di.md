# E-270102-granelli-bianchi-il-materiale-di: Granelli bianchi: il materiale di Godot cancella il colore dato alla singola particella

**Data:** 02/01/2027

**Sessione:** Sabbia viva

**Cosa è successo:** I granelli lanciati uno per uno con `emit_particle` e un colore proprio comparivano sempre bianchi, qualunque tono si scegliesse

**Causa:** `ParticleProcessMaterial` riscrive `COLOR` a ogni fotogramma con il suo colore (bianco se non è impostato), e copre quello passato con `EMIT_FLAG_COLOR`

**Impatto:** Puntini bianchi sulla sabbia, visti nei filmati di prova in cloud

**Soluzione:** Un piccolo shader `particles` (`assets/art/shaders/sand_flight.gdshader`) che muove i granelli e non tocca il colore; con `CUSTOM.x` li spegne anche dove toccano terra

**Regola nata:** Se ogni particella deve avere il suo colore, il movimento va in uno shader `particles` proprio. Il tono si controlla in un'immagine ingrandita, non solo nel codice

**Stato:** corretto
