# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fonte: fundamentos/fund-05.md:313 e seções 20-305.
# Revisão semântica humana pendente.

import contextlib
import io
import runpy
import tempfile
import unittest
from pathlib import Path


ARQUIVO = Path(__file__).parent / "codigo/fund05/final/fund05.py"


class Fund05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with contextlib.redirect_stdout(io.StringIO()):
            cls.mod = runpy.run_path(str(ARQUIVO))

    def test_separar_nivel_e_limpar_linha(self):
        self.assertEqual(
            self.mod["separar_nivel"]("ERRO: disco: cheio"),
            ("ERRO", "disco: cheio"))
        self.assertEqual(
            self.mod["limpar_linha"](" AVISO\t disco lento "),
            "AVISO disco lento")

    def test_filtrar_e_mapear_chamados(self):
        chamados = [
            {"id": 1, "titulo": "Rede", "prioridade": 1},
            {"id": 2, "titulo": "Senha", "prioridade": 3},
        ]
        self.assertEqual(self.mod["titulos_urgentes"](chamados), ["Rede"])
        self.assertEqual(self.mod["mapa_titulos"](chamados), {
            1: "Rede", 2: "Senha",
        })

    def test_gerador_de_erros_e_arquivo_linha_a_linha(self):
        erros = list(self.mod["linhas_de_erro"]([
            " INFO: ok", " ERRO: disco ", "ERRO: rede",
        ]))
        self.assertEqual(erros, ["ERRO: disco", "ERRO: rede"])
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "app.log"
            caminho.write_text("INFO: ok\nERRO: disco\n", encoding="utf-8")
            linhas = list(self.mod["linhas_do_arquivo"](caminho))
        self.assertEqual(linhas, ["INFO: ok\n", "ERRO: disco\n"])

    def test_decorador_preserva_resultado_e_nao_registra_argumento(self):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            resposta = self.mod["resumir_com_llm"]("conteudo-secreto")
        self.assertEqual(resposta, "Resumo: conteudo-secreto")
        self.assertIn("[log] resumir_com_llm", saida.getvalue())
        self.assertNotIn("conteudo-secreto", saida.getvalue())

    def test_tarefa_urgente_e_agente_com_duble(self):
        urgente = self.mod["TarefaUrgente"](7, "Disco cheio")
        self.assertEqual(
            urgente.rotulo(), "[URGENTE] CH-0007 Disco cheio (aberta)")
        agente = self.mod["Agente"]("nuvora")
        resposta = agente.executar(urgente, lambda texto: "Resumo: " + texto)
        self.assertEqual(resposta, "nuvora: Resumo: Disco cheio")
        self.assertTrue(urgente.concluida)

    def test_regex_localiza_e_mascara_dados(self):
        texto = "ERRO em 192.0.2.10 para ana@example.com"
        self.assertEqual(self.mod["extrair_ips"](texto), ["192.0.2.10"])
        self.assertTrue(self.mod["tem_ip"](texto))
        self.assertEqual(
            self.mod["mascarar"](texto),
            "ERRO em [IP] para [EMAIL]")


if __name__ == "__main__":
    unittest.main()
