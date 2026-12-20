# Test pipeline 3D: Bonnacon (20/12/2026)

Test di Higgsfield (concept) → Blender 5.3.1 (modello) → Material Maker 1.8 (materiali) → render EEVEE.

## File

| File | Contenuto |
|---|---|
| `bonnacon_34.png`, `bonnacon_laterale.png`, `bonnacon_frontale.png` | Render EEVEE 1600×1200, sfondo grigio neutro, rig a tre luci area |
| `blender_viewport_wireframe_workbench.png` | Vista solida con wireframe (Workbench). Sostituisce lo screenshot del viewport: lo schermo del PC era bloccato |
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
- **Blender MCP**: non usato. Il Blender aperto sul PC non ascoltava sulla porta 9876 (autostart dell'add-on non attivo), e il server MCP
  `blender` è configurato solo nel `.mcp.json` del repo, quindi la sessione lanciata da un'altra cartella non lo vedeva. Ho modellato con script
  `blender --background`, come la skill blender-image-to-3d raccomanda comunque per la riproducibilità.
- **Material Maker**: i grafi `.ptex` si aprono nella GUI, ma l'export da riga di comando (`--export-material --target Blender`) va in crash
  (access violation 0xC0000005) anche con un esempio di Material Maker, con Vulkan, D3D12 e OpenGL. L'export dalla GUI non era possibile
  con lo schermo bloccato. Le mappe usate sono quindi generate in Blender con lo stesso schema dei grafi (perlin stirato + fbm, stessi gradienti),
  da rumore 4D su toro, quindi ripetibili senza cuciture. Per sostituirle basta esportare i `.ptex` da Material Maker (File → Export → Blender) in
  `materials/maps/` e rilanciare `02_materials.py`: lo script usa per prime le mappe con prefisso `bonnacon_pelo` e `bonnacon_corno`.
- **Posteriore annerito**: maschera vertex color `Maschera` (R = carbonizzato, G = muso), con braci emissive da rumore.
- **Fumo**: non fatto (andrebbe in Godot come particellare).
