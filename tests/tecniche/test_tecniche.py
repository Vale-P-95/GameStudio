"""Schede delle tecniche: lettura, controlli e indice."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "tecniche"))
import tecniche  # noqa: E402

BUONA = """# Pioggia
### Gronde
- **Che cosa fa:** Fa colare l'acqua.
- **Stato:** in gioco. A Floe.
- **Dove sta:** `a.gd`
  e altrove
- **Costo:** non misurato.
- **Fonte:** nostra.
"""


class Schede(unittest.TestCase):
    def _leggi(self, testo: str) -> list:
        return [("pioggia", *tecniche.leggi(testo, "pioggia"))]

    def test_leggi_campo_su_piu_righe(self) -> None:
        nome, schede = tecniche.leggi(BUONA, "pioggia")
        self.assertEqual((nome, len(schede), schede[0]["stato"]), ("Pioggia", 1, "in gioco"))
        self.assertIn("e altrove", tecniche.valore_di(schede[0], "Dove sta"))

    def test_scheda_completa_senza_errori(self) -> None:
        self.assertEqual(tecniche.errori(self._leggi(BUONA)), [])

    def test_costo_mancante_stato_ignoto_e_collegamento_rotto(self) -> None:
        rotta = BUONA.replace("- **Costo:** non misurato.\n", "").replace("in gioco. A", "boh A").replace("nostra", "[x](#niente)")
        self.assertEqual(len(tecniche.errori(self._leggi(rotta))), 3)

    def test_titolo_doppio(self) -> None:
        self.assertEqual(len(tecniche.errori(self._leggi(BUONA + BUONA.split("\n", 1)[1]))), 1)

    def test_indice_si_rifa_uguale(self) -> None:
        nuovo = tecniche.indice_md(self._leggi(BUONA))
        testo = tecniche.con_indice(f"su\n{tecniche.INIZIO}\nvecchio\n{tecniche.FINE}\ngiù\n", nuovo)
        self.assertEqual(testo, tecniche.con_indice(testo, nuovo))
        self.assertIn('id="gronde"', testo)
        self.assertTrue(testo.startswith("su\n") and testo.endswith("\ngiù\n"))


if __name__ == "__main__":
    unittest.main()
