"""Análise de sensibilidade: roda os cenários de `config.toml` (responsáveis: Rafael e Eduardo)."""
from __future__ import annotations

from typing import Any

from simulador.config import aplicar_alteracoes
from simulador.rodadas import executar_simulacao


def executar_cenarios(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    resultados = []
    for cenario in cfg["cenario"]:
        registros = executar_simulacao(aplicar_alteracoes(cfg, cenario["alteracoes"]))
        resultados.append({
            "nome": cenario["nome"],
            "motivo": cenario["motivo"],
            "alteracoes": cenario["alteracoes"],
            "registros": registros,
            "resumo": _resumir(registros),
        })
    return resultados


def _resumir(registros: list[dict[str, Any]]) -> dict[str, Any]:
    soma = lambda campo: sum(r["resultado"][campo] for r in registros)
    return {
        "ingressos_scalper": soma("ingressos_scalper"),
        "legitimos_sem_ingresso": soma("legitimos_sem_ingresso"),
        "falsos_positivos": soma("falsos_positivos"),
        "contas_scalper_bloqueadas": soma("contas_scalper_bloqueadas"),
        "lucro_scalper": sum(r["metricas"]["lucro_scalper"] for r in registros),
        "rodadas_recuo": sum(r["scalper"]["regra"] == "recuar" for r in registros),
        "serie_scalper": [r["resultado"]["ingressos_scalper"] for r in registros],
        "posturas": "".join("2" if r["plataforma"]["postura"] == "B2" else "1" for r in registros),
    }


def tabela_sensibilidade(resultados: list[dict[str, Any]]) -> str:
    linhas = [
        "# Análise de sensibilidade",
        "",
        "Cada linha é a simulação inteira com uma alteração nas hipóteses de `config.toml`. "
        "Totais somados em todas as rodadas.",
        "",
        "| Cenário | Alteração | Ingressos do scalper por rodada | Total scalper | Legítimos sem ingresso "
        "| Falsos positivos | Contas bloqueadas | Rodadas em recuo | Lucro scalper | Postura por rodada (1=B1, 2=B2) |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for c in resultados:
        s = c["resumo"]
        alteracao = ", ".join(f"{k} = {v}" for k, v in c["alteracoes"].items()) or "—"
        linhas.append(
            f"| {c['nome']} | {alteracao} | {' · '.join(map(str, s['serie_scalper']))} | {s['ingressos_scalper']} "
            f"| {s['legitimos_sem_ingresso']} | {s['falsos_positivos']} | {s['contas_scalper_bloqueadas']} "
            f"| {s['rodadas_recuo']} | {s['lucro_scalper']:.0f} | {s['posturas']} |"
        )
    linhas += ["", "## Motivo de cada cenário", ""]
    linhas += [f"- **{c['nome']}:** {c['motivo']}" for c in resultados]
    return "\n".join(linhas) + "\n"
