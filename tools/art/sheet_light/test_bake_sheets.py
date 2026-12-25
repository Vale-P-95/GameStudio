"""Tests of bake_sheets.py on small models made here: no file of the game is needed.

    python3 -I tools/art/sheet_light/test_bake_sheets.py
"""
import contextlib
import importlib.util
import io
import json
import pathlib
import shutil
import sys
import tempfile
import unittest

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("bake_sheets", HERE / "bake_sheets.py")
sys.dont_write_bytecode = True
baker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(baker)

KIT = "M_HP_HouseKit"
WIDE, TALL, TOP, APART = 2.0, 1.5, 2.0, 0.01


def paint(corners, cell):
    """UV of flat triangles inside a zone of the atlas."""
    x0, y0, x1, y1 = baker.CELLS[cell]
    share = np.stack([(corners[..., 0] + 2) / 4, (3 - corners[..., 1]) / 4], -1)
    return (np.array([x0, y0]) + share * [x1 - x0, y1 - y0]) / 4096


def grid(across, down, z=0.0, turned=False):
    """An upright cloth, WIDE x TALL, hanging from height TOP."""
    x, y = np.linspace(-WIDE / 2, WIDE / 2, across + 1), np.linspace(TOP, TOP - TALL, down + 1)
    at = lambda i, j: [x[i], y[j], z]
    tri = [t for i in range(across) for j in range(down)
           for t in ([at(i, j), at(i, j + 1), at(i + 1, j + 1)], [at(i, j), at(i + 1, j + 1), at(i + 1, j)])]
    q = np.array(tri, float)
    return q[:, ::-1] if turned else q


def block(low, high):
    corner = np.array([[x, y, z] for x in (0, 1) for y in (0, 1) for z in (0, 1)], float) * (np.array(high) - low) + low
    sides = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return corner[np.array([k for a, b, c, d in sides for k in ((a, b, c), (a, c, d))])]


def pair(across=8, down=6):
    return [(grid(across, down, APART), "cloth"), (grid(across, down, 0.0, True), "cloth")]


BAR = (block([-1.1, 1.98, -0.03], [1.1, 2.04, 0.04]), "wood")


def write(path, parts, material=KIT, node=None):
    q = np.concatenate([p for p, _ in parts])
    uv = np.concatenate([paint(p, cell) for p, cell in parts])
    normal = np.repeat(baker.unit(baker.cross_of(q))[:, None], 3, 1)
    raw = dict(POSITION=q.reshape(-1, 3).astype("f4"), NORMAL=normal.reshape(-1, 3).astype("f4"),
               TEXCOORD_0=uv.reshape(-1, 2).astype("f4"), COLOR_0=np.full((3 * len(q), 4), 200, "u1"))
    surface = baker.Surface(material, raw, {"COLOR_0": True}, np.arange(3 * len(q)).reshape(-1, 3))
    path.parent.mkdir(parents=True, exist_ok=True)
    baker.save(dict(materials=[dict(name=material)], nodes=[dict(mesh=0, name="kit", **(node or {}))]), [surface], path)


class Baking(unittest.TestCase):
    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp(prefix="test_sheets_"))
        self.addCleanup(shutil.rmtree, self.root)
        (self.root / "recipes").mkdir()

    def model(self, parts, far=None, **more):
        write(self.root / "land/rag/rag.glb", parts, **more)
        if far:
            write(self.root / "land/rag/rag_LOD1.glb", far)

    def run_tool(self, *words, **recipe):
        given = dict(kind="banner", cloth={"cells": ["cloth"]}, budget=8.0) | recipe
        (self.root / "recipes/test.json").write_text(json.dumps(dict(land="land", pieces=dict(rag=given))))
        said = io.StringIO()
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            code = baker.main(["--models", str(self.root), "--recipes", str(self.root / "recipes"), "--out", str(self.root / "out"),
                               *(words or ("bake", "rag"))])
        # A bake that fails leaves its work in a folder of its own, to be looked at.
        for line in said.getvalue().splitlines():
            if "nothing written (what came out is in " in line:
                shutil.rmtree(line.split(" is in ")[1].rstrip("):"))
        return code, said.getvalue()

    def result(self, suffix=""):
        doc, surfaces = baker.load(self.root / f"out/rag/rag{suffix}.glb")
        return doc, {s.name: s for s in surfaces}

    def refused(self, word, **recipe):
        code, said = self.run_tool(**recipe)
        self.assertEqual(code, 2, said)
        self.assertIn(word, said)
        self.assertFalse((self.root / "out").exists())
        self.assertFalse(list(pathlib.Path(tempfile.gettempdir()).glob("sheet_rag_*")))

    def test_twin_sheet_hangs_and_wood_stays(self):
        self.model([*pair(), BAR], far=[*pair(1, 1), BAR])
        code, said = self.run_tool()
        self.assertEqual(code, 0, said)
        doc, now = self.result()
        self.assertEqual(set(now), {KIT, "M_SHEET"})
        self.assertFalse({"images", "textures"} & set(doc))
        wood = now[KIT]
        np.testing.assert_array_equal(wood.P[wood.F], BAR[0].astype("f4"))
        sheet = now["M_SHEET"]
        self.assertGreater(len(sheet.F), 4 * 96 // 2)
        self.assertGreater(np.ptp(sheet.P[:, 2]), 2 * APART, "no fold at all")
        self.assertAlmostEqual(sheet.P[:, 1].max(), TOP, delta=0.02)
        small, large = baker.stretch(sheet.P[sheet.F], sheet.raw["TEXCOORD_1"].astype(float)[sheet.F])
        self.assertGreater(np.quantile(small, 0.02), 0.8)
        self.assertLess(np.quantile(large, 0.98), 1.25)
        note = json.loads((self.root / "out/rag/rag.json").read_text())
        self.assertEqual(note, {"look": "linen", "paint": KIT})

    def test_hem_is_written_in_the_colour(self):
        self.model([*pair(), BAR])
        self.assertEqual(self.run_tool()[0], 0)
        sheet = self.result()[1]["M_SHEET"]
        hem = np.round(sheet.real("COLOR_0")[:, 3] * 255).astype(int) >> 4
        low = sheet.P[:, 1] < TOP - TALL + 0.004
        self.assertEqual(hem[low].max(), 0)
        middle = (np.abs(sheet.P[:, 0]) < 0.5) & (np.abs(sheet.P[:, 1] - TOP + TALL / 2) < 0.3)
        self.assertEqual(hem[middle].min(), 15)

    def test_far_level_keeps_its_triangles(self):
        far = [*pair(1, 1), BAR]
        self.model([*pair(), BAR], far=far)
        self.assertEqual(self.run_tool()[0], 0)
        now = self.result("_LOD1")[1]
        self.assertEqual(sum(len(s.F) for s in now.values()), sum(len(q) for q, _ in far))
        sheet = now["M_SHEET"]
        was = np.concatenate([q for q, cell in far if cell == "cloth"]).astype("f4").reshape(-1, 3)
        np.testing.assert_allclose(np.unique(sheet.P, axis=0), np.unique(was, axis=0))

    def test_same_bytes_every_time(self):
        self.model([*pair(), BAR])
        self.run_tool()
        first = (self.root / "out/rag/rag.glb").read_bytes()
        self.run_tool()
        self.assertEqual(first, (self.root / "out/rag/rag.glb").read_bytes())

    def test_still_keeps_the_shape(self):
        self.model([*pair(), BAR])
        self.assertEqual(self.run_tool(kind="still")[0], 0)
        self.assertEqual(len(self.result()[1]["M_SHEET"].F), 2 * 96)

    def test_single_face(self):
        self.model([(grid(8, 6, APART), "cloth"), BAR])
        self.refused("no back face")
        code, said = self.run_tool(single="take")
        self.assertEqual(code, 0, said)

    def test_closed_shell(self):
        thin = grid(8, 6, APART), grid(8, 6, 0.0, True)
        rim = []
        x, y = np.linspace(-WIDE / 2, WIDE / 2, 9), np.linspace(TOP, TOP - TALL, 7)
        ring = [(k, y[0]) for k in x[::-1]] + [(x[0], k) for k in y[1:]] + [(k, y[-1]) for k in x[1:]] + [(x[-1], k) for k in y[::-1][1:]]
        for (a, b), (c, d) in zip(ring, ring[1:]):
            rim += [[[a, b, 0], [c, d, 0], [c, d, APART]], [[a, b, 0], [c, d, APART], [a, b, APART]]]
        self.model([(np.concatenate([*thin, np.array(rim)]), "cloth"), BAR])
        self.assertIn("shell", self.run_tool("list", "land/rag")[1])
        code, said = self.run_tool()
        self.assertEqual(code, 0, said)

    def test_thick_box(self):
        self.model([(block([-0.5, 0.5, -0.4], [0.5, 1.4, 0.4]), "cloth"), *pair(), BAR])
        self.refused("thick")
        code, said = self.run_tool(thick="skip", exclude=[])
        self.assertIn("left as it is, thick", said)

    def test_recipes_that_cannot_work(self):
        self.model(pair())
        self.refused("nothing holds")
        self.refused("no piece at", cloth={"pieces": [[9, 9, 9, 1]]})
        self.refused("no cloth found", cloth={"cells": ["turf"]})
        self.refused("unknown fields", slak=1.1)
        self.refused("kind must be", kind="flag")
        self.refused("look must be", look="silk")

    def test_a_colour_can_be_left_out(self):
        self.model([*pair(), BAR])
        grey = 200 / 255
        self.refused("no cloth found", exclude_colour=[[grey, grey, grey]])
        self.assertEqual(self.run_tool(exclude_colour=[[1, 1, 1]])[0], 0)

    def test_files_that_cannot_be_read(self):
        self.model(pair())
        (self.root / "land/rag/rag.glb").write_text("version https://git-lfs.github.com/spec/v1\n")
        self.refused("pointer of Git LFS")
        (self.root / "land/rag/rag.glb").unlink()
        self.refused("does not exist")

    def test_failed_check_writes_nothing(self):
        self.model([*pair(), BAR])
        code, said = self.run_tool(max_bytes=1000)
        self.assertEqual(code, 1, said)
        self.assertIn("max_bytes", said)
        self.assertFalse((self.root / "out").exists())

    def test_check_sees_wood_that_moved(self):
        self.model([*pair(), BAR])
        self.assertEqual(self.run_tool(kind="still")[0], 0)
        source, target = self.root / "land/rag/rag.glb", self.root / "out/rag/rag.glb"
        doc, surfaces = baker.load(target)
        next(s for s in surfaces if s.name == KIT).raw["POSITION"][0] += 0.01
        baker.save(doc, surfaces, target)
        r = baker.recipes(self.root / "recipes")["rag"]
        cloth = baker.find_cloth(baker.all_pieces(baker.load(source)[1]), r, 0)
        wrong, _ = baker.check(source, target, cloth, {}, r, 0, 0)
        self.assertTrue(any("must stay as it is" in m for m in wrong), wrong)


if __name__ == "__main__":
    unittest.main()
