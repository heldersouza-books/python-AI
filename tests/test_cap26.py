# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fonte: capitulos/cap-26.md:65-255 e descrição dos dez testes.
# Revisão semântica humana pendente.

import json
import sqlite3
import unittest

from codigo.cap26.final import agente_prod


def passo(risco="baixo"):
    return {
        "papel": "coletor", "acao": "ler_estado",
        "alvo": "portal", "risco": risco,
    }


class TestAgenteProd(unittest.TestCase):
    def executar_com(self, plano, aprovacao=None):
        con = sqlite3.connect(":memory:")
        agente_prod.iniciar_memoria(con)
        resultado = agente_prod.executar(
            "ler estado", "portal está saudável",
            lambda _prompt: json.dumps({"passos": plano}),
            con, aprovacao)
        con.close()
        return resultado

    def test_plano_valido_e_execucao_simulada(self):
        passos = agente_prod.validar_plano(
            json.dumps({"passos": [passo()]}))
        self.assertEqual(passos, [passo()])
        resultado = self.executar_com([passo()])
        self.assertEqual(resultado["estado"], "concluido")
        self.assertEqual(
            resultado["executados"], ["coletor:ler_estado:portal"])

    def test_rejeita_json_invalido_e_objeto_errado(self):
        for texto in ("{", "[]", "null"):
            with self.subTest(texto=texto):
                with self.assertRaises((ValueError, TypeError)):
                    agente_prod.validar_plano(texto)

    def test_rejeita_campo_extra_no_plano_e_no_passo(self):
        with self.assertRaises(ValueError):
            agente_prod.validar_plano(json.dumps({
                "passos": [passo()], "surpresa": True,
            }))
        item = {**passo(), "extra": "não"}
        with self.assertRaises(ValueError):
            agente_prod.validar_plano(json.dumps({"passos": [item]}))

    def test_rejeita_papel_acao_e_risco_fora_da_lista(self):
        for alteracao in (
            {"papel": "admin"}, {"acao": "apagar"}, {"risco": "médio"},
        ):
            with self.subTest(alteracao=alteracao):
                item = {**passo(), **alteracao}
                with self.assertRaises(ValueError):
                    agente_prod.validar_plano(json.dumps({"passos": [item]}))

    def test_rejeita_quantidade_de_passos_fora_do_teto(self):
        for quantidade in (0, 6):
            with self.subTest(quantidade=quantidade):
                with self.assertRaises(ValueError):
                    agente_prod.validar_plano(json.dumps({
                        "passos": [passo()] * quantidade,
                    }))

    def test_rejeita_alvo_vazio_longo_ou_com_segredo(self):
        for alvo in ("", "x" * (agente_prod.MAX_ALVO + 1), "token=secreto"):
            with self.subTest(alvo=alvo[:20]):
                with self.assertRaises(ValueError):
                    agente_prod.validar_plano(json.dumps({
                        "passos": [{**passo(), "alvo": alvo}],
                    }))

    def test_prompt_mascara_contexto_memoria_e_objetivo(self):
        prompt = agente_prod.montar_prompt(
            "verifique ana@example.com",
            "senha=abc 192.0.2.10",
            "token=secreto")
        self.assertIn("[EMAIL]", prompt)
        self.assertIn("[IP]", prompt)
        self.assertNotIn("abc", prompt)
        self.assertNotIn("secreto", prompt)

    def test_memoria_chaves_fechadas_e_mascara_valores(self):
        con = sqlite3.connect(":memory:")
        agente_prod.iniciar_memoria(con)
        agente_prod.guardar(con, "resumo", "contato ana@example.com")
        self.assertEqual(
            agente_prod.lembrar(con, "resumo"), ["contato [EMAIL]"])
        with self.assertRaises(ValueError):
            agente_prod.guardar(con, "senha", "não guardar")
        con.close()

    def test_risco_alto_sem_aprovacao_fica_pendente(self):
        resultado = self.executar_com([passo("alto")])
        self.assertEqual(resultado["estado"], "aguardando_aprovacao")
        self.assertEqual(resultado["executados"], [])

    def test_plano_invalido_replaneja_uma_vez_e_para(self):
        respostas = iter(("not-json", "not-json", json.dumps({"passos": [passo()]})))
        con = sqlite3.connect(":memory:")
        agente_prod.iniciar_memoria(con)
        resultado = agente_prod.executar(
            "objetivo", "contexto", lambda _prompt: next(respostas), con)
        self.assertEqual(resultado["estado"], "recusado")
        self.assertEqual(
            resultado["registro"], ["plano recusado", "plano recusado"])
        con.close()


if __name__ == "__main__":
    unittest.main()
