"""Testes da consulta de auditoria, sem rede. Rodar: python3 testes/test_consultar_auditoria.py"""
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from consultar_auditoria import avaliar, limpo  # noqa: E402


class Avaliar(unittest.TestCase):
    def test_niveis(self):
        casos = [
            ([], 4),
            ([{"provider": "A", "status": "pass", "riskLevel": "SAFE"}], 0),
            ([{"provider": "A", "status": "pass"}], 0),
            ([{"provider": "A", "status": "pass"}, {"provider": "B", "status": "fail", "riskLevel": "HIGH"}], 1),
            ([{"provider": "A", "status": "warn"}], 1),
            ([{"provider": "A"}], 1),
            ([{"provider": "A", "status": "pass", "riskLevel": "critical"}], 2),
        ]
        for auditorias, esperado in casos:
            with self.subTest(auditorias=auditorias):
                self.assertEqual(avaliar(auditorias)[0], esperado)

    def test_resposta_externa_nao_controla_o_terminal(self):
        self.assertNotIn("\x1b", limpo("\x1b[2Jtexto\u202e"))


if __name__ == "__main__":
    unittest.main()
