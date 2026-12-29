"""Il giro delle misure: riparte da dove si ferma, non tocca il lavoro altrui, dice che cosa manca."""

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

FILE = Path(__file__).resolve().parents[2] / "tools" / "misure" / "giro_misure.py"
SPEC = importlib.util.spec_from_file_location("giro_misure", FILE)
giro_misure = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(giro_misure)

SCRIVE = "import pathlib,sys; p=pathlib.Path(sys.argv[1]); p.write_text('# Prova\\n\\n## Vista\\n'); c=p.with_name('volte'); c.write_text((c.read_text() if c.exists() else '')+'x')"


class Giro(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        base = Path(self.temp.name)
        self.copia, self.uscita = base / "copia", base / "uscita"
        self.copia.mkdir()
        self.git("init", "-q")
        (self.copia / "a.gd").write_text("uno")
        (self.copia / "a.import").write_text("uno")
        self.git("add", ".")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "uno")
        self.commit = self.git("rev-parse", "HEAD").strip()
        # Al posto di Godot un programma che accetta tutto e finisce bene.
        self.godot = str(base / "godot")
        Path(self.godot).write_text("#!/bin/sh\nexit 0\n")
        Path(self.godot).chmod(0o755)

    def tearDown(self):
        self.temp.cleanup()

    def git(self, *parole):
        return subprocess.run(["git", "-C", str(self.copia), *parole], check=True, capture_output=True, text=True).stdout

    def voce(self, nome, comando=None, **altro):
        return {
            "nome": nome, "titolo": nome, "ramo": "main", "commit": self.commit, "minuti": 1, "attesi": ["costi.md"],
            "pagina": "costi.md", "comando": comando or [sys.executable, "-c", SCRIVE, "{uscita}/costi.md"], **altro,
        }

    def fai(self, voci, **altro):
        return giro_misure.giro(voci, self.copia, self.godot, self.uscita, pausa=(0, 0), **altro)

    def volte(self, nome):
        return len((self.uscita / nome / "volte").read_text())

    def test_senza_posto_per_tutto_il_giro_non_parte(self):
        with self.assertRaises(giro_misure.Fermo) as fermo:
            self.fai([self.voce("enorme", spazio_gb=10**6)])
        self.assertIn("--spazio", str(fermo.exception))
        self.assertFalse((self.uscita / "enorme").exists())

    def test_il_file_che_godot_riscrive_non_ferma_il_giro_e_resta_com_era(self):
        riscritto = self.copia / giro_misure.RISCRITTO
        riscritto.write_text("uno")
        self.git("add", ".")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "due")
        riscritto.write_text("due")
        self.assertTrue(self.fai([self.voce("buona", commit=self.git("rev-parse", "HEAD").strip())]))
        self.assertEqual(riscritto.read_text(), "due")
        self.assertIn(giro_misure.RISCRITTO, self.git("status", "--porcelain"))

    def test_in_una_copia_parziale_arrivano_i_file_delle_misure(self):
        for nome in ("tools/godot/misura.tscn", "altro/b.txt"):
            (self.copia / nome).parent.mkdir(parents=True, exist_ok=True)
            (self.copia / nome).write_text("x")
        self.git("add", ".")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "due")
        self.git("sparse-checkout", "set", "--no-cone", "/a.gd")
        elenco = self.copia.parent / "percorsi.txt"
        elenco.write_text("# nota\n/tools/godot/\n")
        giro_misure.completa(self.copia, elenco)
        self.assertTrue((self.copia / "a.gd").exists())
        self.assertTrue((self.copia / "tools/godot/misura.tscn").exists())
        self.assertFalse((self.copia / "altro/b.txt").exists())

    def test_a_giro_finito_parte_il_comando_dato_per_ultimo(self):
        elenco = self.copia.parent / "elenco.json"
        elenco.write_text("[]")
        fatto = self.copia.parent / "fatto"
        parole = ["giro", "--godot", self.godot, "--copia", str(self.copia), "--uscita", str(self.uscita), "--elenco", str(elenco)]
        parole += ["--poi", sys.executable, "-c", f"open({str(fatto)!r}, 'w')"]
        with mock.patch.object(sys, "argv", parole), mock.patch.object(giro_misure, "raffredda"):
            self.assertEqual(giro_misure.main(), 0)
        self.assertTrue(fatto.exists())

    def test_la_temperatura_si_legge_anche_con_i_decimali(self):
        letto = mock.Mock(stdout="621.47, 88.60\n")
        with mock.patch.object(giro_misure.subprocess, "run", return_value=letto):
            self.assertEqual(giro_misure.scheda(), {"driver": "621.47", "gradi": 89})

    def test_a_scheda_troppo_calda_si_ferma_solo_la_misura(self):
        with (
            mock.patch.object(giro_misure, "OGNI", 0.1),
            mock.patch.object(giro_misure, "scheda", return_value={"driver": "x", "gradi": 89}),
            tempfile.TemporaryDirectory() as qui,
        ):
            comando = [sys.executable, "-c", "import time; time.sleep(30)"]
            fine = giro_misure.lancia(comando, Path(qui), Path(qui) / "registro.log", 60)
        self.assertEqual(fine, "scheda a 89 °C")

    def test_libera_solo_le_importazioni_che_nessuno_nomina(self):
        cache = self.copia / ".godot" / "imported"
        cache.mkdir(parents=True)
        usata, passata, altra = (cache / nome for nome in (f"a.png-{'a' * 32}.ctex", f"a.png-{'b' * 32}.ctex", "nota.txt"))
        for file in (usata, passata, altra):
            file.write_text("x")
        (self.copia / "a.import").write_text(f'path="res://.godot/imported/{usata.name}"')
        giro_misure.conto_dello_spazio([], self.copia, self.uscita)
        self.assertTrue(passata.exists())
        giro_misure.conto_dello_spazio([], self.copia, self.uscita, libera=True)
        self.assertEqual([usata.exists(), passata.exists(), altra.exists()], [True, False, True])

    def test_una_misura_fallita_non_ferma_le_altre_e_si_riprende_da_li(self):
        rotta = self.voce("rotta", [sys.executable, "-c", "raise SystemExit(3)"])
        self.assertFalse(self.fai([rotta, self.voce("buona")]))
        testo = (self.uscita / "riepilogo.md").read_text(encoding="utf-8")
        self.assertIn("codice 3", testo)
        self.assertIn("## Prova", testo)
        self.assertIn("### Vista", testo)
        self.assertTrue(self.fai([self.voce("rotta"), self.voce("buona")]))
        self.assertEqual((self.volte("rotta"), self.volte("buona")), (1, 1))
        self.fai([self.voce("buona")], da_capo=True)
        self.assertEqual(self.volte("buona"), 2)

    def test_un_file_vecchio_non_vale_come_risultato(self):
        self.fai([self.voce("m")])
        muta = self.voce("m", [sys.executable, "-c", "pass"])
        self.assertFalse(self.fai([muta], da_capo=True))
        self.assertIn("non ha scritto costi.md", (self.uscita / "riepilogo.md").read_text(encoding="utf-8"))

    def test_il_lavoro_non_salvato_ferma_la_misura_i_file_generati_no(self):
        (self.copia / "a.import").write_text("due")
        self.assertTrue(self.fai([self.voce("m")]))
        (self.copia / "a.gd").write_text("due")
        self.assertFalse(self.fai([self.voce("altra")]))
        self.assertEqual((self.copia / "a.gd").read_text(), "due")
        self.assertIn("a.gd", (self.uscita / "riepilogo.md").read_text(encoding="utf-8"))

    def test_alla_fine_la_copia_torna_dov_era(self):
        ramo = self.git("rev-parse", "--abbrev-ref", "HEAD").strip()
        vecchio = self.commit
        (self.copia / "a.gd").write_text("due")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qam", "due")
        legge = "import pathlib,sys; pathlib.Path(sys.argv[1]).write_text(pathlib.Path('a.gd').read_text())"
        self.assertTrue(self.fai([self.voce("m", [sys.executable, "-c", legge, "{uscita}/costi.md"], commit=vecchio)]))
        self.assertEqual((self.uscita / "m" / "costi.md").read_text(), "uno")
        self.assertEqual(self.git("rev-parse", "--abbrev-ref", "HEAD").strip(), ramo)
        self.assertEqual((self.copia / "a.gd").read_text(), "due")

    def test_un_driver_nuovo_fa_rifare_la_misura(self):
        voce = self.voce("m")
        esito = {"riuscita": True, "commit": self.commit, "driver": "610.10"}
        self.assertTrue(giro_misure.gia_fatta(voce, esito, "610.10"))
        self.assertFalse(giro_misure.gia_fatta(voce, esito, "621.47"))


if __name__ == "__main__":
    unittest.main()
