"""Prove di tools/radar/radar.py, senza rete."""

import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "radar"))
import radar  # noqa: E402

ADESSO = datetime(2027, 1, 1, 20, 0, tzinfo=timezone.utc)
SCENA = "src/world/narrows_zone.tscn"
MODELLO = "assets/models/wren.glb"
TESTA = (
    "| File | Chi | Ramo o PR | Motivo | Dal (UTC) | Scade (UTC) |\n| --- | --- | --- | --- | --- | --- |\n"
)


def richiesta(numero, file, commit=(), base="gioco", patch=""):
    r = radar.Richiesta(numero, f"lavoro {numero}", f"ramo-{numero}", base, f"sha{numero}", ADESSO)
    r.file = {f: patch for f in file}
    r.commit = {r.sha, *commit}
    return r


class Scontri(unittest.TestCase):
    def test_prima_i_modelli_poi_i_documenti(self):
        richieste = [
            richiesta(1, ["docs/ERRORI.md", MODELLO]),
            richiesta(2, ["docs/ERRORI.md"]),
            richiesta(3, [MODELLO]),
        ]
        coppie = [(a.numero, b.numero, c[0]) for a, b, c in radar.scontri(richieste)]
        self.assertEqual(coppie, [(1, 3, MODELLO), (1, 2, "docs/ERRORI.md")])

    def test_unione_di_gruppo_e_pila_non_sono_scontri(self):
        gruppo = richiesta(2, [SCENA], commit=["sha1"])
        sopra = richiesta(3, [SCENA], base="ramo-1")
        coppie = [(a.numero, b.numero) for a, b, _ in radar.scontri([richiesta(1, [SCENA]), gruppo])]
        self.assertEqual(coppie, [])
        self.assertEqual(radar.scontri([richiesta(1, [SCENA]), sopra]), [])


class Elenco(unittest.TestCase):
    def test_scadenza_di_un_giorno_se_manca(self):
        blocchi, avvisi = radar.leggi_elenco(
            TESTA + f"| `{SCENA}` | Porto | #7 | scena | 2027-01-01 10:00 | |\n"
        )
        self.assertEqual(avvisi, [])
        self.assertEqual(blocchi[0].scade - blocchi[0].dal, timedelta(hours=24))
        self.assertEqual(radar.attivi(blocchi, ADESSO + timedelta(days=1)), [])

    def test_riga_sbagliata_si_segnala(self):
        blocchi, avvisi = radar.leggi_elenco(
            TESTA + "| a.glb | Porto | | x | 2027-01-01 | |\n| b.glb | P | r | x | ieri | |\n"
        )
        self.assertEqual(blocchi, [])
        self.assertEqual(len(avvisi), 2)

    def test_chi_e_fuori_posto_e_chi_non_ha_riga(self):
        blocchi, _ = radar.leggi_elenco(
            TESTA + "| assets/models/* | Wren | ramo-1 | corpo | 2027-01-01 10:00 | |\n"
        )
        richieste = [richiesta(1, [MODELLO]), richiesta(2, [MODELLO, SCENA, "src/a.gd"])]
        self.assertEqual(len(radar.fuori_posto(richieste, blocchi)), 1)
        self.assertEqual(radar.senza_proprietario(richieste, blocchi), {2: [SCENA]})


class Numeri(unittest.TestCase):
    def test_ripetuti(self):
        righe = radar.righe_numerate("| E-01 | a |\n| E-02 | b |\n| E-02 | c |\ntesto E-01", "E")
        self.assertEqual(radar.ripetuti(righe), {"E-02": 2})

    def test_riga_modificata_non_e_un_numero_nuovo(self):
        patch = "-| E-01 | aperto |\n+| E-01 | chiuso |\n+| E-09 | nuovo |"
        self.assertEqual(list(radar.numeri_nuovi(patch, "E")), ["E-09"])

    def test_numero_conteso_tra_due_richieste_e_col_ramo(self):
        a = richiesta(1, ["docs/ERRORI.md"], patch="+| E-09 | uno |")
        b = richiesta(2, ["docs/ERRORI.md"], patch="+| E-09 | due |")
        avvisi = radar.numeri_contesi([a, b], "docs/ERRORI.md", "E", [])
        self.assertEqual(avvisi, ["E-09: lo usano sia #1 sia #2"])
        self.assertEqual(len(radar.numeri_contesi([a], "docs/ERRORI.md", "E", [("E-09", "altro |")])), 1)
        self.assertEqual(radar.numeri_contesi([a], "docs/ERRORI.md", "E", [("E-09", "uno |")]), [])

    def test_stessa_voce_aggiornata_non_e_contesa(self):
        a = richiesta(1, ["docs/ERRORI.md"], patch="+| E-09 | 1/1 | Porto | buco | causa | Aperto |")
        righe = [("E-09", "1/1 | Porto | buco | causa trovata | Chiuso |")]
        self.assertEqual(radar.numeri_contesi([a], "docs/ERRORI.md", "E", righe), [])


if __name__ == "__main__":
    unittest.main()
