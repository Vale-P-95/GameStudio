"""Prove del registro delle richieste: python3 -m unittest discover -s tests/registro"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/registro"))

import registro  # noqa: E402

FIRMA = {"da": "Valerio", "data": "2026-12-27", "messaggio": "https://example.com/m"}


def voce(**campi):
    base = {
        "id": "R-001",
        "titolo": "Titolo",
        "origine": "Valerio",
        "data": "2026-12-27",
        "fonte": "https://example.com",
        "richiesta": "Parole originali",
        "fatto_quando": ["Condizione"],
        "stato": "chiesto",
        "corsia": "Regia",
    }
    return {**base, **campi}


class TestRegistro(unittest.TestCase):
    def test_voce_completa_passa(self):
        self.assertEqual(registro.controlla([voce()]), [])

    def test_fatto_senza_prova_e_rifiutato(self):
        self.assertTrue(registro.controlla([voce(stato="fatto")]))
        self.assertEqual(registro.controlla([voce(stato="fatto", prove=["a.jpg"])]), [])

    def test_verificato_solo_da_valerio(self):
        fatto = voce(stato="verificato", prove=["a.jpg"])
        self.assertTrue(registro.controlla([fatto]))
        self.assertTrue(registro.controlla([{**fatto, "verifica": {**FIRMA, "da": "Claude"}}]))
        self.assertEqual(registro.controlla([{**fatto, "verifica": FIRMA}]), [])

    def test_proposta_non_parte_senza_approvazione(self):
        proposta = voce(id="O-01", stato="in_corso")
        self.assertTrue(registro.controlla([proposta]))
        self.assertEqual(registro.controlla([{**proposta, "approvazione": FIRMA}]), [])

    def test_riga_cancellata_o_ripetuta_e_rifiutata(self):
        self.assertTrue(registro.controlla([voce()], [voce(), voce(id="R-002")]))
        self.assertTrue(registro.controlla([voce(), voce()]))

    def test_pagina_html_non_esegue_il_testo(self):
        self.assertNotIn("<script>x", registro.pagina_html([voce(richiesta="<script>x</script>")]))


if __name__ == "__main__":
    unittest.main()
