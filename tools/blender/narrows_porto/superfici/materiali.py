"""Scrive i .tres delle superfici nuove e il loro indice. Da lanciare dalla radice del repository.

    python3 tools/blender/narrows_porto/superfici/materiali.py

Una voce = un materiale che i modelli possono portare (il nome della superficie in Blender). Più voci usano le stesse
immagini: una variante non costa memoria. Il lato, in metri, va in LATI di pezzi_veri.py.
"""

from pathlib import Path

QUI = Path("assets/art/environments/narrows_porto")
RES = "res://assets/art/environments/narrows_porto"
# immagini: (lato in metri, pixel, trama, ripetizioni della trama, forza)
IMMAGINI = {
    "muro_rosa": (2.0, 2048, "pietra", 9, 0.55), "granito": (1.5, 2048, "pietra", 6, 0.5), "blocchi_pilone": (1.5, 2048, "pietra", 6, 0.5),
    "ardesia_vecchia": (1.5, 2048, "pietra", 7, 0.45), "roccia_viva": (1.8, 2048, "pietra", 7, 0.7), "fango": (1.5, 1024, "pietra", 6, 0.5),
    "assi_mare": (1.0, 2048, "legno", 4, 0.6), "assi_calpestate": (1.0, 2048, "legno", 4, 0.55), "trave_vecchia": (1.2, 2048, "legno", 5, 0.6),
    "legno_marcio": (0.8, 2048, "legno", 3, 0.7), "corteccia_vite": (0.5, 1024, "legno", 2, 0.6), "ferro_forgiato": (0.5, 1024, "pietra", 3, 0.12), "ferro_rugginoso": (0.5, 1024, "pietra", 3, 0.2),
    "tela_cerata": (1.2, 2048, "tela", 3, 1.4), "canapa_grossa": (0.16, 1024, "legno", 1, 0.0),
}
ROSA, ROSSO, OCRA = (0.520, 0.402, 0.372), (0.340, 0.140, 0.110), (0.480, 0.355, 0.185)
VERDE, CATRAME, VERDERAME = (0.235, 0.385, 0.330), (0.050, 0.042, 0.038), (0.225, 0.345, 0.300)
MARE = dict(marea=0.92, denti=0.7)
# nome: (immagini, per che cosa, parametri)
MATERIALI = {
    "intonaco_rosa": ("muro_rosa", "locanda: muri all'aperto", dict(mescola=True, vernice=ROSA, vernice_resta=0.66, vernice_ruvida=0.88, colature=0.35, sole=0.25, muschio=0.10)),
    "intonaco_rosa_riparo": ("muro_rosa", "locanda: sotto la gronda e la pergola", dict(mescola=True, vernice=ROSA, vernice_resta=0.88, vernice_ruvida=0.86, colature=0.12, sole=0.05)),
    "intonaco_rosa_rovinato": ("muro_rosa", "locanda: spigoli, zoccolo, lato mare", dict(mescola=True, vernice=ROSA, vernice_resta=0.44, tinta=(0.88, 0.87, 0.86), vernice_ruvida=0.9, colature=0.55, sole=0.3, muschio=0.30, licheni=0.25)),
    "ardesia_licheni": ("ardesia_vecchia", "tetti di locanda e veleria", dict(licheni=0.62, muschio=0.30, colature=0.15, sole=0.2)),
    "trave_vecchia": ("trave_vecchia", "travi, pali, macchine pesanti", dict(colature=0.25, sole=0.15)),
    "quercia_carico": ("trave_vecchia", "montacarichi: travi che portano", dict(colature=0.25, tinta=(1.95, 1.95, 1.85), sole=0.3)),
    "trave_al_sole": ("trave_vecchia", "pergola, albero di carico, timpani", dict(tinta=(0.93, 0.96, 1.0), sole=1.7, licheni=0.25)),
    "corteccia_vite": ("corteccia_vite", "tronco e tralci della pergola", dict(licheni=0.25, muschio=0.12, sole=0.2)),
    "assi_mare": ("assi_mare", "veleria: pareti e imposte", dict(tinta=(0.79, 0.81, 0.83), colature=0.45, macchie=0.5, sole=0.2)),
    "assi_mare_umide": ("assi_mare", "veleria: piede delle pareti, lato nord", dict(tinta=(0.72, 0.70, 0.67), colature=0.7, macchie=0.7, sole=0.0, muschio=0.42, licheni=0.2)),
    "tela_cerata": ("tela_cerata", "veleria: vela stesa e teli", dict(colature=0.25, macchie=0.3, sole=0.25)),
    "tela_cerata_bagnata": ("tela_cerata", "teli sotto la pioggia o sul relitto", dict(bagnato=0.6, tinta=(0.92, 0.92, 0.94), colature=0.4, sole=0.0)),
    "tela_ocra": ("tela_cerata", "veleria: la vela tinta di fresco, stesa al sole", dict(rilievo=1.6, vernice=(0.57, 0.39, 0.215), vernice_resta=1.3, vernice_ruvida=0.78, colature=0.12, macchie=0.10, sole=0.0)),
    "granito": ("granito", "basamenti di veleria e locanda", dict(licheni=0.38, muschio=0.18, colature=0.35)),
    "blocchi_pilone": ("blocchi_pilone", "ponte di corda: piloni", dict(licheni=0.35, muschio=0.30, colature=0.55, **MARE)),
    "blocchi_al_sole": ("blocchi_pilone", "ponte di corda: piloni sulla cima, asciutti e chiari", dict(tinta=(1.34, 1.27, 1.20), licheni=0.35, muschio=0.18, colature=0.45)),
    "assi_calpestate": ("assi_calpestate", "ponte: assi dove si passa", dict(tinta=(0.85, 0.87, 0.89), colature=0.1, macchie=0.45, sole=0.35)),
    "canapa_grossa": ("canapa_grossa", "ponte: gomene portanti e corrimano", dict(macchie=0.35, colature=0.0, sole=0.25)),
    "fasciame_rosso": ("assi_mare", "relitto: scafo dipinto di rosso", dict(tinta=(1.04, 0.97, 0.88), vernice=(0.58, 0.25, 0.185), vernice_resta=0.60, vernice_legno=1.0, vernice_ruvida=0.72, colature=0.4, sole=0.2, **MARE)),
    "fasciame_ocra": ("assi_mare", "relitto: fascia ocra", dict(tinta=(1.04, 0.97, 0.88), vernice=(0.74, 0.56, 0.27), vernice_resta=0.56, vernice_legno=1.0, vernice_ruvida=0.74, colature=0.45, sole=0.2, **MARE)),
    "fasciame_nudo": ("assi_mare", "relitto: legno senza vernice, con marea", dict(tinta=(1.04, 0.97, 0.88), colature=0.45, macchie=0.5, sole=0.2, licheni=0.35, **MARE)),
    "legno_marcio": ("legno_marcio", "relitto: interno, chiglia, coste rotte", dict(muschio=0.30, colature=0.2, sole=0.0, bagnato=0.15, **MARE)),
    "fasciame_pece": ("assi_mare", "relitto: opera viva, pece sbiadita", dict(tinta=(1.0, 0.86, 0.70), vernice=(0.36, 0.29, 0.215), vernice_resta=0.60, vernice_legno=1.0, vernice_ruvida=0.7, colature=0.4, sole=0.0, muschio=0.16, **MARE)),
    "stiva_legno": ("assi_mare", "relitto: assi e pagliolo visti da dentro", dict(tinta=(1.06, 0.87, 0.70), colature=0.35, macchie=0.6, sole=0.0)),
    "trave_relitto": ("assi_mare", "relitto: coste, bagli e traverse al riparo", dict(tinta=(1.30, 1.09, 0.87), colature=0.35, macchie=0.6, sole=0.0)),
    "ferro_nave": ("ferro_forgiato", "relitto: cardini, fasce e chiodi mangiati dal sale", dict(metallo=0.1, tinta=(1.50, 1.22, 1.02), ruvido=1.2, colature=0.3, sole=0.0)),
    "legno_nave": ("assi_mare", "relitto: murate, puntelli, dritti e telai al sole", dict(tinta=(1.06, 0.98, 0.87), colature=0.4, macchie=0.55, sole=0.12, licheni=0.28)),
    "cabina_rossa": ("assi_mare", "relitto: pareti della cabina", dict(tinta=(1.0, 0.86, 0.70), vernice=(0.50, 0.19, 0.135), vernice_resta=0.72, vernice_legno=1.0, vernice_ruvida=0.7, colature=0.4, sole=0.0)),
    "cabina_ocra": ("assi_mare", "relitto: fasce della cabina", dict(tinta=(1.0, 0.86, 0.70), vernice=(0.68, 0.47, 0.19), vernice_resta=0.66, vernice_legno=1.0, vernice_ruvida=0.72, colature=0.45, sole=0.0)),
    "ferro_forgiato": ("ferro_forgiato", "staffe, fasce, catene, chiodi", dict(mescola=True, metallo=0.9, colature=0.1, sole=0.0)),
    "ferro_carico": ("ferro_forgiato", "montacarichi: catene, ganci, fasce lucidate dall'uso", dict(mescola=True, metallo=0.9, colature=0.1, tinta=(1.6, 1.5, 1.42), sole=0.0)),
    "ferro_arrugginito": ("ferro_rugginoso", "chiodi e ferri del relitto", dict(mescola=True, colature=0.3, sole=0.0)),
    "larice_marea": ("assi_mare", "pontile della spiaggia: assi e travi", dict(tinta=(0.95, 0.87, 0.77), colature=0.3, sole=0.12, muschio=0.12, marea=-0.04, denti=0.5)),
    "larice_palo": ("assi_mare", "pontile della spiaggia: pali, con il piede bagnato", dict(tinta=(0.95, 0.87, 0.77), colature=0.35, sole=0.12, muschio=0.20, marea=0.10, denti=0.95)),
    "quercia_catrame": ("assi_calpestate", "cancello dello scivolo", dict(tinta=(1.50, 1.33, 1.16), ruvido=1.15, vernice=(0.225, 0.175, 0.138), vernice_resta=0.16, vernice_legno=1.0, vernice_ruvida=0.80, colature=0.25, macchie=0.2, sole=0.1)),
    "ferro_cancello": ("ferro_forgiato", "bandelle, chiodi e ganci del cancello: ferro consumato, si stacca dal legno scuro", dict(mescola=True, tinta=(1.16, 1.12, 1.08), metallo=0.4, colature=0.1, sole=0.0)),
    "scafo_miele": ("assi_calpestate", "panca con vista", dict(tinta=(1.12, 1.03, 0.90), ruvido=0.72, vernice=VERDE, vernice_resta=0.42, vernice_legno=1.0, vernice_ruvida=0.6, colature=0.0, macchie=0.2, sole=0.05)),
    "scafo_seduta": ("assi_calpestate", "panca con vista: dove ci si siede; assi cambiate del pontile", dict(tinta=(1.28, 1.10, 0.88), ruvido=0.72, colature=0.0, macchie=0.15, sole=0.0)),
    "roccia_viva": ("roccia_viva", "scogli e rupe della secca", dict(mescola=True, licheni=0.40, muschio=0.22, colature=0.35, **MARE)),
    "muschio_fitto": ("granito", "pietra coperta, gocciolatoi, lato nord", dict(muschio=1.9, colature=0.4, sole=0.0)),
    "fango": ("fango", "secca e piede dei pali", dict(mescola=True, bagnato=0.45, colature=0.0, sole=0.0)),
    "bronzo_verde": ("ferro_forgiato", "pulegge, serratura, campana", dict(metallo=0.9, tinta=(0.98, 0.88, 0.70), vernice=VERDERAME, vernice_resta=0.66, vernice_ruvida=0.9, colature=0.2, sole=0.0)),
    "piombo": ("ferro_forgiato", "toppe dello scafo", dict(tinta=(1.12, 1.16, 1.20), vernice=(0.375, 0.395, 0.415), vernice_resta=1.6, vernice_ruvida=0.55, colature=0.25, sole=0.1)),
    "stiva_calce": ("assi_mare", "nave nera: fodera della stiva passata a calce", dict(tinta=(1.06, 0.90, 0.74), vernice=(0.80, 0.77, 0.70), vernice_resta=0.74, vernice_legno=1.0, vernice_ruvida=0.95, colature=0.45, macchie=0.55, sole=0.0)),
    "pannello_avorio": ("assi_mare", "nave nera: pannelli alti della cabina, vernice avorio", dict(tinta=(1.06, 0.84, 0.62), vernice=(0.72, 0.65, 0.50), vernice_resta=0.80, vernice_legno=1.0, vernice_ruvida=0.70, colature=0.40, macchie=0.5, sole=0.0)),
    "rovere_cabina": ("assi_calpestate", "nave nera: telai, mobili e cuccetta della cabina", dict(tinta=(0.92, 0.80, 0.65), ruvido=0.80, colature=0.1, macchie=0.3, sole=0.0)),
    "macina": ("granito", "nave nera: macine da mulino", dict(tinta=(1.26, 1.19, 1.06), licheni=0.10, colature=0.15, macchie=0.45, sole=0.0)),
    "mattone": ("granito", "nave nera: focolare di bordo", dict(tinta=(1.16, 0.96, 0.84), colature=0.1, macchie=0.7, sole=0.0)),
    "vimini_nassa": ("canapa_grossa", "nave nera: nasse e ceste di vimini", dict(tinta=(1.08, 1.02, 0.84), colature=0.0, macchie=0.4, sole=0.0)),
}


def pesa(px, canali=1):
    return px * px * 4 / 3 / 1048576 * canali  # BC7: un byte a pixel, più le mipmap


def valore(v):
    if isinstance(v, bool):
        return str(v).lower()
    return "Color(%s, 1)" % ", ".join(f"{x:g}" for x in v) if isinstance(v, tuple) else repr(float(v))


def scrivi(nome, immagine, parametri):
    lato, _, trama, volte, forza = IMMAGINI[immagine]
    usa = {"ca": f"{immagine}_ca", "nr": f"{immagine}_nr", "grana": f"grana_{trama}", "segni": "segni"}
    if parametri.get("vernice_resta"):
        usa["scaglie"] = "scaglie"
    if parametri.get("denti"):
        usa.update(denti_ca="denti_di_cane_ca", denti_nr="denti_di_cane_nr")
    righe = ['[gd_resource type="ShaderMaterial" format=3]', "", f'[ext_resource type="Shader" path="{RES}/superficie_porto.gdshader" id="1_shader"]']
    righe += [f'[ext_resource type="Texture2D" path="{RES}/superfici/{f}.webp" id="{i}_{k}"]' for i, (k, f) in enumerate(usa.items(), 2)]
    righe += ["", "[resource]", "render_priority = 0", f'resource_name = "{nome}"', 'shader = ExtResource("1_shader")']
    righe += [f'shader_parameter/{k} = ExtResource("{i}_{k}")' for i, k in enumerate(usa, 2)]
    tutti = dict(grana_volte=volte, grana_forza=forza, lato=lato, **parametri)
    righe += [f"shader_parameter/{k} = {valore(v)}" for k, v in tutti.items()]
    (QUI / f"{nome}.tres").write_text("\n".join(righe) + "\n", encoding="utf-8")


def indice():
    comuni = pesa(1024, 3) + pesa(2048, 2)
    somma = sum(pesa(v[1], 2) for v in IMMAGINI.values()) + pesa(1024, 2)
    f = ["# Superfici nuove del porto: indice", "", "Generato da `tools/blender/narrows_porto/superfici/materiali.py`: non modificarlo a mano.", "",
         "**Come si usano:** il nome della superficie in Blender è il nome del materiale, le UV sono metri divisi per il lato (`LATI` in `pezzi_veri.py`), la vena del",
         "legno corre lungo V, la gomena lungo U. Il colore dei vertici tinge il pezzo; l'alfa dei vertici a 0 lo bagna. I parametri (vernice, licheni, muschio, marea...)",
         "si cambiano in un nuovo `.tres`, senza immagini nuove.", "", "![Tutti i materiali](../../../../../production/qa/evidence/narrows-porto/materiali-nuovi-indice-2027-01-01.jpg)", "",
         "| Materiale | Per che cosa | Lato (m) | Immagini | MB |", "| --- | --- | --- | --- | --- |"]
    visti = set()
    for nome, (im, uso, _) in MATERIALI.items():
        lato, px, *_ = IMMAGINI[im]
        f.append(f"| `{nome}` | {uso} | {lato:g} | {im}, {px} | {'0 (già contate)' if im in visti else f'{pesa(px, 2):.1f}'} |")
        visti.add(im)
    f += ["", f"Denti di cane (strato sopra pietra e legno, sotto la marea): {pesa(1024, 2):.1f} MB. Comuni a tutti (tre trame, licheni e muschio, scaglie): {comuni:.1f} MB.",
          "", f"**Totale con tutto in memoria: {somma + comuni:.0f} MB per {len(MATERIALI)} materiali** (BC7 con mipmap, calcolato). Un materiale del porto di prima ne pesa circa 48.", ""]
    (QUI / "superfici" / "README.md").write_text("\n".join(f), encoding="utf-8")
    print(len(MATERIALI), "materiali,", round(somma + comuni, 1), "MB")


if __name__ == "__main__":
    for nome, (im, _, p) in MATERIALI.items():
        scrivi(nome, im, p)
    (QUI / "superfici").mkdir(exist_ok=True)
    indice()
