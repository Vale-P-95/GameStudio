"""The whole chain on a synthetic performer and skeleton: no video models, no LFS assets.

python -m unittest tools.mocap.studio.tests.test_pipeline
"""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from tools.mocap.studio import pipeline
from tools.mocap.studio.motion import Motion
from tools.mocap.studio.tests.test_retarget import performer, skeleton

FRAMES = 40
HIDDEN = slice(10, 20)  # frames where the synthetic video does not show the left arm


def fake_reader(settings, work: Path) -> Path:
    """Stands for studio.read: a take, its pictures (one byte = frame number) and its 2D file."""
    take = performer(FRAMES)
    for name in ("LeftArm", "LeftForeArm", "LeftHand"):
        take.conf[HIDDEN, take.index(name)] = 0.1
    take.meta.update(stage="capture", video_offset_s=0.25, source_fps=24.0,
                     times=[0.25 + i / 30 for i in range(FRAMES)])
    out = work / "lettura.npz"
    take.save(str(out))
    frames = work / "lettura.frames"
    frames.mkdir(exist_ok=True)
    for i in range(FRAMES):
        (frames / f"f{i:05d}.jpg").write_bytes(bytes([i]))
    kp = np.stack([take.pos[..., 0] * 300 + 640, 700 - take.pos[..., 1] * 300], -1)
    np.savez_compressed(work / "lettura.kp2d.npz", kp=kp, vis=(take.conf >= 0.5) * 1.0,
                        size=np.array([1280, 720]), names=np.array(take.names))
    return out


class Chain(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)
        self.skeleton = self.dir / "attore.glb"
        skeleton(self.skeleton)
        # a .glb under 1 KB is taken for a Git LFS pointer
        self.assertGreater(self.skeleton.stat().st_size, 1024)
        self.video = self.dir / "prova.mp4"
        self.video.write_bytes(b"x")

    def run_chain(self, **settings):
        options = pipeline.Settings(str(self.video), str(self.dir / "out"), character=str(self.skeleton),
                                    **settings)
        with contextlib.redirect_stdout(io.StringIO()):
            result = pipeline.run(options, reader=fake_reader)
        return self.dir / "out", result

    def check_numbering(self, out: Path, frames: int):
        panel = out / "pannello"
        self.assertEqual(Motion.load(str(out / "prova.npz")).frames, frames)
        self.assertEqual(json.loads((out / "prova.json").read_text())["frames"], frames)
        self.assertEqual(json.loads((panel / "hints.json").read_text())["frames"], frames)
        self.assertEqual(len(list((panel / "frames").iterdir())), frames)
        with np.load(panel / "kp2d.npz") as data:
            self.assertEqual(len(data["kp"]), frames)
        sync = json.loads((panel / "sync.json").read_text())
        self.assertEqual((sync["frames"], len(sync["video_seconds"])), (frames, frames))
        return sync

    def test_outputs_share_one_numbering_and_keep_the_offset(self):
        out, result = self.run_chain()
        sync = self.check_numbering(out, FRAMES)
        self.assertEqual(sync["video_offset_s"], 0.25)
        self.assertEqual(sync["reading_frame"], list(range(FRAMES)))
        self.assertIn(result["verdict"], pipeline.EXIT)
        self.assertEqual(json.loads((out / "gate.json").read_text())["verdict"], result["verdict"])
        self.assertIn(f"--result={out}", (out / "pannello" / "apri_pannello.sh").read_text())

    def test_keys_reorder_the_panel_pictures_with_the_clip(self):
        out, _ = self.run_chain(keys=((0, 0), (20, 10), (39, 29)))
        sync = self.check_numbering(out, 30)
        rows = sync["reading_frame"]
        self.assertEqual((rows[0], rows[10], rows[-1]), (0, 20, 39))
        self.assertEqual((out / "pannello" / "frames" / "f00010.jpg").read_bytes(), bytes([20]))

    def test_report_says_in_italian_what_was_guessed_and_not_measured(self):
        out, result = self.run_chain()
        report = (out / "report.md").read_text()
        self.assertIn("## Non misurate", report)
        self.assertIn("Tempi delle pose chiave", report)
        self.assertIn("| braccio sinistro | 10 su 40 | 10-19 |", report)
        self.assertNotIn("| braccio destro |", report)
        self.assertEqual(result["items"]["7_timing"]["status"], "not-measurable")

    def test_keys_with_loop_is_refused(self):
        with self.assertRaises(ValueError):
            self.run_chain(keys=((0, 0),), loop=True)

    def test_command_line(self):
        a = pipeline.parse(["v.mp4", "o", "--keys", "0:0,30:26", "--no-feet", "--skid", "l:3:9"])
        self.assertEqual(a.keys, ((0, 0), (30, 26)))
        self.assertFalse(a.feet)
        self.assertEqual(a.skids[0]["foot"], "l")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(pipeline.main(["missing.mp4", "o"]), pipeline.BROKEN)


class Helpers(unittest.TestCase):
    def test_runs(self):
        self.assertEqual(pipeline.runs(np.array([0, 1, 1, 0, 1], bool)), "1-2, 4")

    def test_missing_character(self):
        with self.assertRaises(ValueError):
            pipeline.find_character("nessuno")


if __name__ == "__main__":
    unittest.main()
