"""Rewrites the list at the end of assets/art/environments/library3d/README.md from the .json files:
one table per land, with the video memory of the whole set (BC7 with mipmaps, horizon maps included)."""
import glob
import json
import os

from common import OUT

LANDS = [("Piana Cava", ("hollow_",)), ("Stillmere", ("stillmere_",)), ("Cedar Deep", ("cedar_",)),
         ("Eight Vales", ("vales_",)), ("Narrows", ("narrows_",)), ("Floe", ("floe_",)),
         ("Scrivenhold", ("scriven_",)), ("Comuni", ("",))]


def megabytes(px):
    return 2 * (px ** 2 + 512 ** 2) * 4 / 3 / 2 ** 20


def main():
    rest = {os.path.basename(f)[:-5]: json.load(open(f, encoding="utf-8"))
            for f in sorted(glob.glob(os.path.join(OUT, "*.json")))}
    lines = ["## Elenco", ""]
    for land, starts in LANDS:
        mine = {n: rest.pop(n) for n in list(rest) if n.startswith(starts)}
        total = sum(megabytes(d["px"]) for d in mine.values())
        lines += ["### %s (%d materiali, %.0f MB se caricati tutti)" % (land, len(mine), total), "",
                  "| Nome | Tassello | Rilievo | Lato | Che cos'è |", "| --- | --- | --- | --- | --- |"]
        lines += ["| `%s` | %g m | %.0f cm | %d | %s |" % (n, d["tile_m"], d["depth_m"] * 100, d["px"], d["note"])
                  for n, d in mine.items()]
        lines.append("")
        print(land, len(mine), round(total))
    path = os.path.join(OUT, "README.md")
    with open(path, encoding="utf-8") as f:
        head = f.read().split("## Elenco")[0]
    with open(path, "w", encoding="utf-8") as f:
        f.write(head + "\n".join(lines).rstrip() + "\n")


if __name__ == "__main__":
    main()
