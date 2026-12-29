"""Il registro delle misure: riassunto di un giro, classifica e confronto."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "misure"))

import registro  # noqa: E402


def riga(voce, gpu):
    return {"luce": "narrows_noon", "punto": "x-12.0_y23.0_z-52.0_verso90", "voce": voce, "gpu_ms": gpu, "memoria_mb": 3000.0, "gradi": 70.0, "mhz": 1900.0}


def giro(nome, intero, senza_pini, **altro):
    dati = {"misura": "2560 × 1440", "righe": [riga("tutto acceso", intero), riga("pini", senza_pini)]}
    return {"id": nome, "titolo": nome, "prove": False} | registro.riassumi([dati]) | altro


class Registro(unittest.TestCase):
    def test_il_risparmio_e_il_fotogramma_intero_meno_quello_senza(self):
        uno = giro("2026-01-01-a", 20.0, 15.0)
        self.assertEqual(uno["viste"], [{"vista": "A rupe", "luce": "giorno", "ris": "QHD", "ms": 20.0, "memoria_mb": 3000}])
        self.assertEqual(uno["voci"][0]["risparmio_ms"], 5.0)
        self.assertEqual((uno["gradi_max"], uno["mhz_min"]), (70.0, 1900.0))

    def test_la_classifica_tiene_la_misura_piu_recente_e_ignora_le_prove(self):
        giri = [giro("2026-01-01-a", 20.0, 15.0), giro("2026-01-02-b", 20.0, 18.0), giro("2026-01-03-c", 20.0, 10.0, prove=True)]
        righe = registro.classifica(giri, "QHD")
        self.assertIn("| 1 | pini | 2,00 |", righe[2])
        self.assertIn("2026-01-02-b", righe[2])

    def test_il_confronto_dice_lo_scarto_dal_giro_prima(self):
        righe = registro.confronto([giro("2026-01-01-a", 20.0, 15.0), giro("2026-01-02-b", 18.5, 15.0)], "QHD")
        self.assertIn("20,00 | 18,50 (-1,50)", righe[2])

    def test_la_pagina_si_rifa_dai_giri_salvati(self):
        with tempfile.TemporaryDirectory() as cartella:
            registro.salva(giro("2026-01-01-a", 20.0, 15.0), Path(cartella))
            pagina = registro.pagina(registro.leggi(Path(cartella)))
            self.assertIn("| A rupe | giorno | 20,00 | 50 | – | – |", pagina)
            with self.assertRaises(ValueError):
                registro.salva({"id": "../fuori"}, Path(cartella))


if __name__ == "__main__":
    unittest.main()
