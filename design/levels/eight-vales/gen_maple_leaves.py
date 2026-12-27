"""Le fronde dell'acero vermiglio (concept `04-eight-vales-bambu.jpg`): quattro rametti con foglie palmate a sette
punte, nello stesso schema 2 x 2 degli altri alberi di TreeLibrary. Le dipinge `tools/blender/trees/tree_textures.py`,
come querce, cespugli e ontani: una metà in luce e una in ombra, nervature, orlo acceso e bordo seppia sottile, foglie
chiare in punta. Qui restano solo i colori e le misure dell'acero.

Uso:  python3 gen_maple_leaves.py [cartella]        (richiede numpy e Pillow)
Scrive assets/art/3d/environments/trees/textures/tree_maple_leaves.png (2048 x 2048 con trasparenza).
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/blender/trees"))
import tree_textures  # noqa: E402

OUT = ROOT / "assets/art/3d/environments/trees/textures"
SEED = 4808
MAPLE = {
    "leaf": "palm", "leaf_len": 0.128, "leaf_wide": 1.0, "shoots": 14, "gap": 0.040,
    # dal fondo della chioma alla cima al sole
    "shade": (118, 24, 30), "mid": (178, 38, 28), "light": (232, 80, 38), "glow": (252, 160, 76),
    "bark": [(70, 34, 30), (104, 52, 40), (140, 76, 54), (170, 104, 76)],
    # colore medio dell'atlante: le tinte di Eight Vales (`leaf_tints`) contano su questo
    "mean": (155.7, 52.7, 32.6),
}


def main():
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    tree_textures.spray_atlas(MAPLE, SEED).save(out / "tree_maple_leaves.png")
    print("ok: tree_maple_leaves.png")


if __name__ == "__main__":
    main()
