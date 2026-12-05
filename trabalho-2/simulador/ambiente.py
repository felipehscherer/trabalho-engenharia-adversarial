"""Ambiente da abertura de venda (responsável: Felipe).

Monta as contas, processa a fila com estoque finito e limite por CPF, e gera
observações assimétricas para cada agente. O ambiente é o único que conhece a
origem verdadeira de cada conta.
"""
from __future__ import annotations

import random
from typing import Any

from simulador.modelos import (
    SINAIS,
    Conta,
    Desfecho,
    Estrategia,
    ObservacaoPlataforma,
    ObservacaoScalper,
    PedidoVisivel,
)


def criar_legitimos(cfg: dict[str, Any]) -> list[Conta]:
    """Compradores legítimos; as primeiras duplas compartilham cartão e dispositivo (famílias)."""
    venda = cfg["venda"]
    total = venda["compradores_legitimos"]
    duplas = int(total * venda["fracao_em_familia"]) // 2
    contas = []
    for i in range(total):
        id_ = f"L{i + 1:03d}"
        if i < duplas * 2:
            familia = f"L-F{i // 2 + 1:02d}"
            cartao, dispositivo = f"{familia}-cartao", f"{familia}-disp"
        else:
            cartao, dispositivo = f"{id_}-cartao", f"{id_}-disp"
        contas.append(Conta(id_, f"cpf-{id_}", cartao, dispositivo, "legitimo"))
    return contas


def criar_contas_scalper(estrategia: Estrategia) -> list[Conta]:
    contas = []
    for i in range(estrategia.contas):
        id_ = f"S{i + 1:03d}"
        cartao = f"S-C{i // estrategia.contas_por_cartao + 1:02d}"
        dispositivo = f"S-D{i // estrategia.contas_por_dispositivo + 1:02d}"
        contas.append(Conta(id_, f"cpf-{id_}", cartao, dispositivo, "scalper"))
    return contas


def pedidos_visiveis(contas: list[Conta]) -> list[PedidoVisivel]:
    return [PedidoVisivel(c.id, c.cartao, c.dispositivo) for c in contas]


def executar_venda(
    cfg: dict[str, Any], rodada: int, contas: list[Conta], bloqueios: dict[str, str], modo: str = "bloquear"
) -> list[Desfecho]:
    """Processa a fila (ordem sorteada com a semente) e devolve os desfechos na ordem da fila.

    No modo "reter", a revisão usa a origem real da conta: o scalper é cancelado
    e o legítimo compra normalmente, guardando o sinal que o reteve.
    """
    venda = cfg["venda"]
    fila = list(contas)
    random.Random(f"{cfg['simulacao']['semente']}-{rodada}-fila").shuffle(fila)
    fila = _adiantar_scalper(cfg, rodada, fila)
    estoque = venda["estoque"]
    desfechos = []
    for conta in fila:
        if conta.id in bloqueios and (modo == "bloquear" or conta.origem == "scalper"):
            desfechos.append(Desfecho(conta.id, conta.origem, "bloqueado", 0, bloqueios[conta.id]))
            continue
        desejado = venda["limite_por_cpf"] if conta.origem == "scalper" else 1
        comprados = min(desejado, estoque)
        estoque -= comprados
        status = "comprou" if comprados > 0 else "esgotado"
        desfechos.append(Desfecho(conta.id, conta.origem, status, comprados, bloqueios.get(conta.id)))
    return desfechos


def _adiantar_scalper(cfg: dict[str, Any], rodada: int, fila: list[Conta]) -> list[Conta]:
    """Vantagem da automação: cada conta do scalper fura a fila com probabilidade `vantagem_fila_scalper`.

    As contas adiantadas vão para a frente, na ordem do sorteio; as demais seguem como estavam.
    Com 0, a fila é exatamente o sorteio.
    """
    vantagem = cfg["venda"]["vantagem_fila_scalper"]
    rng = random.Random(f"{cfg['simulacao']['semente']}-{rodada}-vantagem")
    adiantadas = [c for c in fila if c.origem == "scalper" and rng.random() < vantagem]
    ids = {c.id for c in adiantadas}
    return adiantadas + [c for c in fila if c.id not in ids]


def observacao_scalper(desfechos: list[Desfecho]) -> ObservacaoScalper:
    return ObservacaoScalper(tuple(d for d in desfechos if d.origem == "scalper"))


def observacao_plataforma(cfg: dict[str, Any], rodada: int, desfechos: list[Desfecho]) -> ObservacaoPlataforma:
    """Revenda vista (amostra dos ingressos do scalper), contestações de legítimos e bloqueios por sinal."""
    rng = random.Random(f"{cfg['simulacao']['semente']}-{rodada}-revenda")
    prob = cfg["venda"]["prob_revenda_detectada"]
    ingressos_scalper = sum(d.ingressos for d in desfechos if d.origem == "scalper")
    revenda = sum(1 for _ in range(ingressos_scalper) if rng.random() < prob)
    contestacoes = {s: 0 for s in SINAIS}
    bloqueios = {s: 0 for s in SINAIS}
    for d in desfechos:
        if d.motivo_bloqueio:
            bloqueios[d.motivo_bloqueio] += 1
        if d.status == "bloqueado":
            if d.origem == "legitimo":
                contestacoes[d.motivo_bloqueio] += 1
    return ObservacaoPlataforma(revenda, contestacoes, bloqueios)
