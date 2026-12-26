# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fonte: fundamentos/fund-04.md:264,318 e descrição do teste sem rede.
# Revisão semântica humana pendente.

import json
import unittest
from pathlib import Path

from codigo.fund04.final import llm_local


class LlmLocalTests(unittest.TestCase):
    def test_mascaras_e_validacao_ipv4(self):
        texto = "contato ana@example.com IP 192.0.2.10 senha=secreta"
        resultado = llm_local.mascarar(texto)
        self.assertIn("[EMAIL]", resultado)
        self.assertIn("[IP]", resultado)
        self.assertIn("senha=[SENHA]", resultado)
        self.assertTrue(llm_local.eh_ip("0.0.0.0"))
        self.assertTrue(llm_local.eh_ip("255.255.255.255"))
        self.assertFalse(llm_local.eh_ip("256.0.0.1"))
        self.assertFalse(llm_local.eh_ip("999.999.999.999"))

    def test_corpo_enviado_mascarado_e_temperatura_zero(self):
        capturado = {}

        def transporte(corpo, timeout):
            capturado.update(corpo)
            capturado["timeout"] = timeout
            return {"response": "  resposta local  "}

        resultado = llm_local.chamar_llm(
            "ana@example.com 192.0.2.10 senha=secreta",
            modelo="modelo-falso", transporte=transporte)
        self.assertEqual(resultado, "resposta local")
        self.assertEqual(capturado["model"], "modelo-falso")
        self.assertEqual(capturado["options"]["temperature"], 0)
        self.assertIn("[EMAIL]", capturado["prompt"])
        self.assertIn("[IP]", capturado["prompt"])
        self.assertNotIn("ana@example.com", capturado["prompt"])
        self.assertNotIn("secreta", capturado["prompt"])

    def test_recusa_resposta_sem_texto(self):
        with self.assertRaises(ValueError):
            llm_local.chamar_llm(
                "backup", modelo="modelo-falso",
                transporte=lambda _corpo, _timeout: {"response": " "})


if __name__ == "__main__":
    unittest.main()
