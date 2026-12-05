"""Carga e validação da configuração (responsável: Felipe).

Todos os valores do modelo vivem em `config.toml`. Este módulo só lê, valida e
aplica alterações (usadas pelos cenários de sensibilidade).
"""
from __future__ import annotations

import copy
import tomllib
from pathlib import Path
from typing import Any

from simulador.modelos import MODOS, SINAIS

CAMINHO_PADRAO = Path(__file__).resolve().parent.parent / "config.toml"


class ConfigInvalida(ValueError):
    """Configuração com chave inexistente ou valor fora do domínio."""


def carregar_config(caminho: str | Path | None = None) -> dict[str, Any]:
    with open(caminho or CAMINHO_PADRAO, "rb") as arquivo:
        cfg = tomllib.load(arquivo)
    validar(cfg)
    return cfg


def aplicar_alteracoes(cfg: dict[str, Any], alteracoes: dict[str, Any]) -> dict[str, Any]:
    """Devolve uma cópia de `cfg` com alterações no formato {"secao.chave": valor}."""
    nova = copy.deepcopy(cfg)
    for caminho, valor in alteracoes.items():
        secao, _, chave = caminho.partition(".")
        if secao not in nova or chave not in nova[secao]:
            raise ConfigInvalida(f"chave inexistente na configuração: {caminho}")
        nova[secao][chave] = valor
    validar(nova)
    return nova


def validar(cfg: dict[str, Any]) -> None:
    sim, venda, plat = cfg["simulacao"], cfg["venda"], cfg["plataforma"]
    _exigir(sim["rodadas"] >= 3, "simulacao.rodadas deve ser >= 3 (exigência do enunciado)")
    _exigir(plat["limiar_minimo"] >= 2, "plataforma.limiar_minimo deve ser >= 2 (grupo de 1 conta não é vínculo)")
    _exigir(
        plat["limiar_inicial"] >= plat["limiar_minimo"],
        "plataforma.limiar_inicial deve ser >= limiar_minimo",
    )
    for chave in ("fracao_em_familia", "prob_revenda_detectada", "vantagem_fila_scalper"):
        _exigir(0.0 <= venda[chave] <= 1.0, f"venda.{chave} deve estar entre 0 e 1")
    _exigir(
        len(plat["ordem_dos_sinais"]) > 0 and set(plat["ordem_dos_sinais"]) <= set(SINAIS),
        f"plataforma.ordem_dos_sinais só aceita {SINAIS}",
    )
    _exigir(0.0 <= cfg["scalper"]["fracao_reinvestida"] <= 1.0, "scalper.fracao_reinvestida deve estar entre 0 e 1")
    _exigir(plat["modo"] in MODOS, f"plataforma.modo deve ser um de {MODOS}")
    _exigir(plat["custo_revisao"] >= 0, "plataforma.custo_revisao deve ser >= 0")


def _exigir(condicao: bool, mensagem: str) -> None:
    if not condicao:
        raise ConfigInvalida(mensagem)
