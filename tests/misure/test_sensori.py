"""I sensori: medie solo mentre la scheda lavora, e un sensore che manca non si inventa."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "misure"))
import sensori  # noqa: E402


class Sensori(unittest.TestCase):
    def riassunto(self, *righe):
        with tempfile.TemporaryDirectory() as qui:
            file = Path(qui) / "sensori.csv"
            file.write_text("\n".join([",".join(["ora", *sensori.COLONNE]), *righe]) + "\n", encoding="utf-8")
            return sensori.riassumi(file)

    def test_le_pause_non_abbassano_la_media(self):
        esito = self.riassunto("t,40,0,12,300,1000,,2,4000,9000", "t,70,90,110,1800,4000,,6,4200,9500", "t,80,100,120,1860,4300,,8,4300,9600")
        self.assertEqual(esito["gpu_gradi"], {"media": 75.0, "max": 80.0})

    def test_la_temperatura_che_manca_resta_mancante(self):
        self.assertNotIn("cpu_gradi", self.riassunto("t,70,90,110,1800,4000,,6,4200,9500"))

    def test_senza_file_non_c_e_riassunto(self):
        self.assertEqual(sensori.riassumi(Path("non_esiste.csv")), {})

    def test_legge_il_processore_e_non_la_scheda_video(self):
        albero = {"Text": "PC", "Children": [
            {"Text": "Scheda", "ImageURL": "images_icon/nvidia.png", "Children": [{"Text": "CPU Package", "Value": "99,0 °C"}]},
            {"Text": "Processore", "ImageURL": "images_icon/cpu.png", "Children": [
                {"Text": "CPU Package", "Value": "65,0 W"}, {"Text": "CPU Package", "Value": "61,5 °C"}]},
        ]}
        self.assertEqual(sensori.gradi_del_processore(albero), 61.5)


if __name__ == "__main__":
    unittest.main()
