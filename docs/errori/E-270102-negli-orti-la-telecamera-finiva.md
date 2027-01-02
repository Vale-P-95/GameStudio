# E-270102-negli-orti-la-telecamera-finiva: Negli orti la telecamera finiva addosso a Wren: gli stenditoi del pesce contavano come muri

**Data:** 02/01/2027

**Sessione:** Correggere camera negli orti e piante

**Cosa è successo:** Accanto agli stenditoi del pesce la vista saltava davanti al telaio e la testa di Wren riempiva lo schermo

**Causa:** Il telaio ha due traverse lunghe: il ventaglio di raggi in piano di `CameraArm` le prendeva per un muro. Da un ostacolo sottile, poi, la sfera passava davanti anche se restava meno di un metro da Wren

**Impatto:** Nei prati degli orti 55 viste su 2.088 sotto 1 m

**Soluzione:** `CameraArm._is_rod_at()`: una scatola con i due lati corti entro 26 cm è un'asta e non ferma la vista; davanti a una cosa sottile si passa solo se resta almeno 1,2 m. Ora 4 viste su 2.088

**Regola nata:** Staccionate, corrimani e stenditoi vanno con collisioni a scatole sottili, mai con una scatola unica che li chiude tutti

**Stato:** Chiuso; da riprovare sul PC
