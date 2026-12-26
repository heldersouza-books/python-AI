"""teste_local.py - Cap. 24 - Entrega confiável.

Prova o núcleo de saúde sem tocar no disco real: um Mock devolve a
medição inventada na fronteira (disco) e a lógica do capítulo
classifica, grava o relatório em pasta temporária e é conferida.

Saída esperada (capitulos/cap-24.md, Etapa 3):
  Com espaço: ok 25.0
  Sem espaço: falha 5.0
  Limite padrão: 10
"""

import json
import tempfile
from collections import namedtuple
from pathlib import Path
from unittest.mock import Mock

if __package__:
    from . import autoops_saude as saude
else:
    import autoops_saude as saude


# Mesmo formato que shutil.disk_usage devolve no uso real
Uso = namedtuple("Uso", "total used free")


def main() -> int:
    with tempfile.TemporaryDirectory() as temporaria:
        base = Path(temporaria)

        # Disco falso com espaço: 25 de 100 livres
        pasta_com = base / "com-espaco"
        medir_com = Mock(return_value=Uso(total=100, used=75, free=25))

        # Sem passar limite: vale o padrão do módulo
        com_espaco = saude.relatorio(pasta_com, uso_disco=medir_com)

        # Disco falso sem espaço: 5 de 100 livres
        pasta_sem = base / "sem-espaco"
        medir_sem = Mock(return_value=Uso(total=100, used=95, free=5))
        sem_espaco = saude.relatorio(pasta_sem, uso_disco=medir_sem)

        # O relatório gravado em disco confere com o devolvido
        gravado = json.loads(
            (pasta_com / "saude.json").read_text(encoding="utf-8"))

    # Cada Mock mediu uma única vez, na pasta do seu relatório
    medir_com.assert_called_once_with(pasta_com)
    medir_sem.assert_called_once_with(pasta_sem)

    # Porcentagens calculadas pela lógica do capítulo
    assert com_espaco["livre_percentual"] == 25.0, com_espaco
    assert sem_espaco["livre_percentual"] == 5.0, sem_espaco

    # Classificação conferida nos dois lados do limite
    assert com_espaco["resultado"] == "ok", com_espaco
    assert sem_espaco["resultado"] == "falha", sem_espaco

    # Limite padrão conferido nos dois relatórios e no arquivo
    assert com_espaco["limite"] == 10, com_espaco
    assert sem_espaco["limite"] == 10, sem_espaco
    assert gravado == com_espaco, gravado

    # Saída exatamente como prometida no capítulo
    print(
        f"Com espaço: {com_espaco['resultado']} "
        f"{com_espaco['livre_percentual']}")
    print(
        f"Sem espaço: {sem_espaco['resultado']} "
        f"{sem_espaco['livre_percentual']}")
    print(f"Limite padrão: {com_espaco['limite']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
