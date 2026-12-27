"""teste_local.py — Capítulo 16: Backup e conformidade de rede.

Prova o desenho sem rede: um equipamento falso com problema e segredo
na configuração, um que aceita a correção e um teimoso que ignora a
primeira correção para forçar a volta atrás. Coleta, máscara, avaliação
e plano são os de rede.py.

Saída esperada (capítulo 16):
    hostname orbital-rtr01
    enable <mascarado>
    ip http server
    problemas: ['ntp server ntp.example.com', 'logging host log.example.com', 'ip http server']
    correção: corrigido
    restantes: []
    teimoso: voltou-atrás
"""

import rede


# Configuração fictícia com segredo e três problemas
CONFIG_INICIAL = [
    "hostname orbital-rtr01",
    "enable secret segredo-ficticio",
    "ip http server",
]

# Referência aprovada, sem segredo
REFERENCIA = "\n".join(rede.OBRIGATORIAS) + "\n"


# Equipamento falso: guarda a configuração e aplica comandos
class EquipamentoFalso:
    def __init__(self, teimoso=False):
        self.linhas = list(CONFIG_INICIAL)
        self.teimoso = teimoso
        self.aplicacoes = 0

    def send_command(self, comando, read_timeout=None):
        assert comando == "show running-config"
        return "\n".join(self.linhas) + "\n"

    def send_config_set(self, comandos, read_timeout=None):
        self.aplicacoes += 1

        # O teimoso ignora a primeira correção
        if self.teimoso and self.aplicacoes == 1:
            return ""
        for comando in comandos:
            if comando.startswith("no "):
                linha = comando[3:]
                if linha in self.linhas:
                    self.linhas.remove(linha)
            elif comando not in self.linhas:
                self.linhas.append(comando)
        return ""


def main() -> None:

    # Coleta mascarada: o segredo não aparece
    equipamento = EquipamentoFalso()
    antes = rede.coletar(equipamento)
    assert "segredo-ficticio" not in antes
    print(antes, end="")

    # Problemas contra a referência aprovada
    problemas = rede.avaliar(antes, REFERENCIA)
    print("problemas:", problemas)

    # Correção conferida com nova coleta
    resultado = rede.executar_plano(equipamento, antes, REFERENCIA)
    assert resultado["estado"] == "corrigido"
    print("correção:", resultado["estado"])
    print("restantes:", resultado["restantes"])

    # Teimoso: não conferiu, volta atrás e prova
    teimoso = EquipamentoFalso(teimoso=True)
    antes_teimoso = rede.coletar(teimoso)
    resultado_teimoso = rede.executar_plano(
        teimoso, antes_teimoso, REFERENCIA)
    assert resultado_teimoso["estado"] == "voltou-atrás"
    assert resultado_teimoso["restantes"] == problemas
    print("teimoso:", resultado_teimoso["estado"])


if __name__ == "__main__":
    main()
