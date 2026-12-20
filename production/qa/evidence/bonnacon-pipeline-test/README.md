# Test pipeline 3D: Bonnacon (20/12/2026)

Test di Higgsfield (concept) → Blender 5.3.1 (modello) → Material Maker 1.8 (materiali) → render EEVEE.

## File

| File | Contenuto |
|---|---|
| `bonnacon_34.png`, `bonnacon_laterale.png`, `bonnacon_frontale.png` | Render EEVEE 1600×1200, sfondo grigio neutro, rig a tre luci area |
| `blender_viewport_screenshot.png` | Screenshot vero del viewport di Blender (Material Preview + wireframe), scattato tramite il bridge MCP |
| `blender_viewport_wireframe_workbench.png` | Vista solida con wireframe renderizzata in Workbench (prima soluzione, quando il MCP non partiva) |
| `materialmaker_grafo_pelo.png` | Finestra di Material Maker con il grafo `bonnacon_pelo.ptex` aperto e l'anteprima 3D del pelo (catturata con PrintWindow: il grafo è inquadrato solo in parte) |
| `../../../../assets/art/concept/creatures/bonnacon/*.png` | 4 concept Higgsfield (seedream_5_5) |
| `../../../../assets/art/creatures/bonnacon/bonnacon.blend` | Modello con materiali (0,6 MB) |
| `../../../../assets/art/creatures/bonnacon/scripts/*.py` | Script riproducibili: `00_make_ptex.py`, `01_model.py`, `02_materials.py`, `03_render.py`, `04_viewport_wire.py`, `90_preview.py` |
| `../../../../assets/art/creatures/bonnacon/materials/*.ptex` | Grafi Material Maker del pelo e del corno |
| `../../../../assets/art/creatures/bonnacon/materials/maps/T_*.png` | Mappe PBR 1024² (BC, R, N, H) generate con il **fallback Blender** |

## Numeri

- Altezza al garrese 1,80 m (scala in metri, fronte verso −Y).
- Triangoli: 19 428 in totale. Corpo con coda e orecchie 7 304, criniera 10 340, corna 1 272, occhi 336, zoccoli 176.
  Il contorno NPR (modificatore Solidify, non applicato) raddoppia corpo e corna solo nel render.
- Rifare tutto da zero (modello, mappe, render) richiede circa 30 secondi in headless.

## Esito

- **Concept Higgsfield**: ok. Il 2 (pittorico) è il riferimento, l'1 (low-poly) ha guidato le forme semplificate della criniera a ciocche.
- **Blender MCP**: funziona, ma la prima volta non partiva. L'add-on aveva l'autostart attivo, però si avvia solo se Blender ha l'accesso
  online (Preferenze → Sistema → Accesso online, oppure `blender --online-mode`); senza, resta spento in silenzio. Rilanciato Blender con
  `--online-mode`, il bridge risponde sulla porta 9876 e ci ho mandato codice Python (protocollo JSON + `\0`, tipo `execute`) per impostare il
  viewport e fare lo screenshot. Il server MCP `blender` è configurato solo nel `.mcp.json` del repo: va avviato Claude da `C:\Dev\GameStudio`
  per averlo come tool. Il modello resta costruito dagli script `blender --background`, come la skill blender-image-to-3d raccomanda.
- **Material Maker**: i grafi `.ptex` si aprono nella GUI, ma l'export da riga di comando (`--export-material --target Blender`) va in crash
  (access violation 0xC0000005) anche con un esempio di Material Maker, con Vulkan, D3D12 e OpenGL. L'export dalla GUI richiede clic
  nella finestra, impossibili con lo schermo bloccato (la GUI però apre il grafo e ne mostra l'anteprima 3D, vedi screenshot). Le mappe usate sono quindi generate in Blender con lo stesso schema dei grafi (perlin stirato + fbm, stessi gradienti),
  da rumore 4D su toro, quindi ripetibili senza cuciture. Per sostituirle basta esportare i `.ptex` da Material Maker (File → Export → Blender) in
  `materials/maps/` e rilanciare `02_materials.py`: lo script usa per prime le mappe con prefisso `bonnacon_pelo` e `bonnacon_corno`.
- **Posteriore annerito**: maschera vertex color `Maschera` (R = carbonizzato, G = muso), con braci emissive da rumore.
- **Fumo**: non fatto (andrebbe in Godot come particellare).
