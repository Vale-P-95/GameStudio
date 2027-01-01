"""Controlli del registro errori: un file per errore, identificativi unici."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RADICE / "tools" / "errori"))

import errori  # noqa: E402


class Registro(unittest.TestCase):
    def test_registro_senza_problemi(self):
        self.assertEqual(errori.problemi(), [])

    def test_barra_protetta_resta_nella_cella(self):
        self.assertEqual(errori.celle(r"| E-1 | a \| b | c |"), ["E-1", "a | b", "c"])

    def test_collegamenti_relativi_salgono_di_una_cartella(self):
        testo = errori.approfondisci_collegamenti("[r](REGOLE.md) [w](https://x.y) [s](#a)")
        self.assertEqual(testo, "[r](../REGOLE.md) [w](https://x.y) [s](#a)")

    def test_numero_ripetuto_riceve_una_lettera(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            registro = base / "ERRORI.md"
            riga = "| E-7 | 1/1 | s | {} | c | i | so | r | Chiuso |\n"
            registro.write_text(riga.format("primo") + riga.format("secondo"), encoding="utf-8")
            vecchi = errori.REGISTRO, errori.CARTELLA, errori.RADICE
            errori.REGISTRO, errori.CARTELLA = registro, base / "errori"
            try:
                subprocess.run(["git", "init", "-q", tmp], check=True)
                errori.RADICE = base
                errori.cmd_assorbi(None)
                nomi = sorted(p.name for p in errori.CARTELLA.glob("*.md"))
                self.assertEqual(nomi, ["E-7.md", "E-7b.md"])
                self.assertNotIn("| E-7", registro.read_text(encoding="utf-8"))
            finally:
                errori.REGISTRO, errori.CARTELLA, errori.RADICE = vecchi


if __name__ == "__main__":
    unittest.main()
