# RECONSTRUÍDO do manuscrito em 2026-12-26; NÃO é original do autor.
# Fonte: capitulos/cap-25.md:343 e prosa adjacente.
# Revisão semântica humana pendente.

import hashlib
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

if __package__:
    from . import nucleo
else:
    import nucleo


def enviar_local(caminho: Path, texto: str) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("a", encoding="utf-8") as arquivo:
        arquivo.write(nucleo.mascarar(texto)[:500] + "\n")
    caminho.chmod(0o600)


def enviar_webhook(url: str, texto: str, timeout: int = 10) -> None:
    partes = urlparse(url)
    if partes.scheme != "https" or not partes.hostname:
        raise ValueError("webhook precisa usar HTTPS")
    corpo = json.dumps({"texto": nucleo.mascarar(texto)[:500]}).encode()
    pedido = urllib.request.Request(
        url, data=corpo, headers={"Content-Type": "application/json"},
        method="POST")
    with urllib.request.urlopen(pedido, timeout=timeout) as resposta:
        if not 200 <= resposta.status < 300:
            raise OSError(f"webhook retornou HTTP {resposta.status}")


def notificar(estado_path: Path, chave: str, texto: str,
              enviar) -> bool:
    estado = nucleo.carregar_json(estado_path, {})
    if not isinstance(estado, dict):
        raise ValueError("estado de avisos inválido")
    hash_texto = hashlib.sha256(
        nucleo.mascarar(texto).encode("utf-8")).hexdigest()
    if estado.get(chave) == hash_texto:
        return False
    enviar(nucleo.mascarar(texto)[:500])
    estado[chave] = hash_texto
    nucleo.salvar_json(estado_path, estado)
    return True


def enviar_configurado(pasta: Path, texto: str) -> None:
    url = os.environ.get("WEBHOOK_URL", "")
    if url:
        enviar_webhook(url, texto)
    else:
        enviar_local(pasta / "avisos-caixa.txt", texto)
