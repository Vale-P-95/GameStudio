"""PROTOTYPE - NOT FOR PRODUCTION
Puts the pictures of prova.gd side by side, before and after: python3 tavola.py"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

here = Path(__file__).parent
shots = here.parent / "uscita/rocce"
ROWS = (("mura_vicino", "Mura del borgo, 3 m, luce a tre toni"),
        ("secco_vicino", "Muretto a secco, 1,5 m, luce a tre toni"),
        ("secco_gioco", "Muretto a secco, 5 m, luce a tre toni"),
        ("muretto_vicino", "Muretto della piazza, 1,5 m, luce a tre toni"),
        ("fontana_vicino", "Fontana, 1,5 m, luce a tre toni"),
        ("motore_secco_vicino", "Muretto a secco, 1,5 m, con la luce che il kit ha oggi nel gioco"),
        ("masso_gioco", "Masso isolato, 5 m: NON pronto, serve prima un materiale"))
W, H, BAR = 960, 540, 30
sheet = Image.new("RGB", (2 * W, len(ROWS) * (H + BAR)), "#2B1D14")
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype("DejaVuSans.ttf", 18) if Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf").exists() else ImageFont.load_default(18)
for j, (view, words) in enumerate(ROWS):
    for i, look in enumerate(("prima", "dopo")):
        at = (i * W, j * (H + BAR))
        sheet.paste(Image.open(shots / f"{view}_{look}.png").convert("RGB").resize((W, H), Image.LANCZOS), (at[0], at[1] + BAR))
        draw.text((at[0] + 10, at[1] + 5), f"{look.upper()} - {words}", "#F6E8C8", font)
for quality in (84, 78, 70, 60):
    sheet.save(here / "tavola.jpg", quality=quality, optimize=True)
    if (here / "tavola.jpg").stat().st_size < 1_450_000:
        break
