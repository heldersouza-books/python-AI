"""teste_local.py — Capítulo 15: Manutenção de vários servidores.

Prova o desenho sem rede: um cliente SSH falso com um servidor que
responde, um que recusa a conexão e um sem identidade conhecida, que
nunca recebe conexão. A rodada é a executar de servidores.py, com o
comando fixo tempo-ligado da lista combinada.

Saída esperada (capítulo 15):
    srv-teste-01.example.com 0 up 3 days
    srv-teste-02.example.com None ConnectionRefusedError
    srv-teste-03.example.com None ValueError
"""

import servidores


# Servidores fictícios da rodada
HOSTS = [
    "srv-teste-01.example.com",
    "srv-teste-02.example.com",
    "srv-teste-03.example.com",
]

# Configuração fictícia, sem chave de verdade
CONFIG = {
    "usuario": "operador",
    "chave": "chave-ficticia",
    "known_hosts": "known_hosts-ficticio",
}

# Hosts que o cliente falso tentou conectar
conexoes = []


# Identidades conhecidas: o terceiro servidor não está na lista
class ChavesFalsas:
    def __init__(self, host):
        self.host = host

    def lookup(self, host):
        if host == "srv-teste-03.example.com":
            return None
        return object()


# Saída falsa do comando, com o código de saída
class SaidaFalsa:
    def __init__(self, texto):
        self.texto = texto
        self.channel = self

    def read(self, teto):
        return self.texto.encode("utf-8")[:teto]

    def recv_exit_status(self):
        return 0


# Cliente SSH falso: responde, recusa ou nem é chamado
class ClienteFalso:
    def __init__(self):
        self.host = None

    def get_host_keys(self):
        return ChavesFalsas(self.host)

    def connect(self, hostname=None, **kwargs):
        conexoes.append(hostname)
        self.host = hostname
        assert kwargs["allow_agent"] is False
        assert kwargs["look_for_keys"] is False
        if hostname == "srv-teste-02.example.com":
            raise ConnectionRefusedError("conexão recusada")

    def exec_command(self, comando, timeout=None):
        # Só o comando fixo da lista combinada
        assert comando == servidores.COMANDOS["tempo-ligado"]
        return None, SaidaFalsa("up 3 days\n"), SaidaFalsa("")

    def close(self):
        pass


def main() -> None:

    # Rodada real do capítulo, com a fábrica falsa no lugar do SSH
    resultados = servidores.executar(
        HOSTS, "tempo-ligado", CONFIG, paralelo=2,
        fabrica=lambda config: ClienteFalso())

    # O sem identidade nunca recebeu conexão
    assert "srv-teste-03.example.com" not in conexoes
    assert [r["host"] for r in resultados] == HOSTS

    # Um resultado por servidor, na ordem da lista
    for resultado in resultados:
        detalhe = resultado.get("saida", "").strip() \
            or resultado.get("erro", "")
        print(resultado["host"], resultado.get("codigo"), detalhe)


if __name__ == "__main__":
    main()
