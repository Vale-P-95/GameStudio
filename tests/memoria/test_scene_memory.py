"""Prove del conto della memoria video di una scena (tools/ci/scene_memory.py)."""

import io
import json
import struct
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/ci"))
import scene_memory as sm  # noqa: E402


def png(largo: int, alto: int, tipo: int = 2) -> bytes:
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I4sIIBB", 13, b"IHDR", largo, alto, 8, tipo) + b"\0" * 8


def glb(immagini: dict[str, bytes]) -> bytes:
    viste, voci, dati = [], [], b""
    for nome, byte in immagini.items():
        voci.append({"name": nome, "bufferView": len(viste)})
        viste.append({"byteOffset": len(dati), "byteLength": len(byte)})
        dati += byte
    capo = json.dumps({"images": voci, "bufferViews": viste}).encode()
    return (b"glTF" + struct.pack("<II", 2, 0) + struct.pack("<I", len(capo)) + b"JSON" + capo
            + struct.pack("<I", len(dati)) + b"BIN\0" + dati)


class Pesi(unittest.TestCase):
    """I valori attesi sono quelli letti sulla GTX 1660 Super l'1/1/2027."""

    def test_bc7_4k_con_mipmap(self):
        self.assertEqual(sm.peso(4096, 4096, False, {"compress/high_quality": "true"}), 22369648)

    def test_bc1_pesa_la_meta(self):
        voci = {"compress/high_quality": "false"}
        self.assertEqual(sm.peso(4096, 4096, False, voci) * 2, sm.peso(4096, 4096, True, voci))

    def test_le_luci_delle_stanze_occupano_quattro_byte(self):
        voci = {"compress/mode": "3", "mipmaps/generate": "false", "slices/horizontal": "1", "slices/vertical": "8"}
        self.assertEqual(sm.peso(1024, 785 * 8, False, voci), 1024 * 785 * 8 * 4)

    def test_le_fette_compresse_salgono_alla_potenza_di_due(self):
        voci = {"compress/high_quality": "true", "slices/horizontal": "12", "slices/vertical": "8"}
        self.assertEqual(sm.peso(1920, 2400, True, voci), sm.peso(256, 512, True, {}) * 96)

    def test_un_puntatore_lfs_non_passa_per_un_immagine(self):
        with self.assertRaises(ValueError):
            sm.misura(b"version https://git-lfs.github.com/spec/v1\n")


class Conto(unittest.TestCase):
    def setUp(self):
        cartella = tempfile.TemporaryDirectory()
        self.addCleanup(cartella.cleanup)
        self.dove = Path(cartella.name)
        (self.dove / "sedia.glb").write_bytes(glb({"T_Sedia_BC": png(1024, 1024)}))
        (self.dove / "sedia_T_Sedia_BC.png").write_bytes(png(512, 512))

    def test_le_immagini_di_un_modello_contano_una_volta_e_a_misura_piena(self):
        mesh = {f"{self.dove}/sedia.glb": {"vertex": sm.MB}}
        sola = sm.conta({"textures": [], "meshes": mesh})
        estratta = sm.conta({"textures": [f"{self.dove}/sedia_T_Sedia_BC.png"], "meshes": mesh})
        self.assertEqual(sola, estratta)
        self.assertAlmostEqual(sum(sola.values()), 1.0 + sm.peso(1024, 1024, False, {}) / sm.MB, 2)

    def esegui(self, tetto: float) -> tuple[int, str]:
        elenco, caricati = self.dove / "elenco.json", self.dove / "caricati.json"
        elenco.write_text(json.dumps({"tetto_mb": tetto, "voci": {"vecchia": 3.0}}))
        caricati.write_text(json.dumps({"textures": [], "meshes": {f"{self.dove}/sedia.glb": {"vertex": sm.MB}}}))
        detto = io.StringIO()
        with mock.patch.object(sm, "ELENCO", elenco), redirect_stdout(detto):
            return sm.main([str(caricati)]), detto.getvalue()

    def test_sotto_il_tetto_passa_e_dice_che_cosa_e_cresciuto(self):
        esito, detto = self.esegui(10)
        self.assertEqual(esito, 0)
        self.assertIn("sedia.glb", detto)
        self.assertIn("-3.0 MB", detto)

    def test_sopra_il_tetto_si_ferma(self):
        esito, detto = self.esegui(2)
        self.assertEqual(esito, 1)
        self.assertIn("::error::", detto)


if __name__ == "__main__":
    unittest.main()
