"""Relatório legível das rodadas (responsáveis: Lucas e Eduardo)."""
from __future__ import annotations

from typing import Any


def _grupos(r: dict[str, Any]) -> str:
    e = r["scalper"]["estrategia"]
    contas = "1 conta" if e["contas"] == 1 else f"{e['contas']} contas"
    return f"{contas}, {e['contas_por_cartao']}/cartão, {e['contas_por_dispositivo']}/disp."


def _limiares(r: dict[str, Any]) -> str:
    lim = r["plataforma"]["limiares"]
    return ", ".join(f"{s}≥{k}" for s, k in lim.items()) or "só CPF"


def gerar_relatorio(registros: list[dict[str, Any]]) -> str:
    linhas = [
        "# Relatório das rodadas",
        "",
        "Gerado automaticamente por `python -m simulador`. Os valores do modelo são hipóteses "
        "(ver `config.toml`), não dados reais.",
        "",
        "| Rodada | Célula | Scalper | Plataforma | Ingr. legítimos | Ingr. scalper | Legítimos sem ingresso "
        "| Falsos positivos | Contas scalper bloqueadas | Lucro scalper | Decisão do scalper | O que definiu a postura |",
        "|---:|---|---|---|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for r in registros:
        res, m = r["resultado"], r["metricas"]
        linhas.append(
            f"| {r['rodada']} | {r['celula_matriz']} | {_grupos(r)} | {_limiares(r)} "
            f"| {res['ingressos_legitimos']} | {res['ingressos_scalper']} | {res['legitimos_sem_ingresso']} "
            f"| {res['falsos_positivos']} | {res['contas_scalper_bloqueadas']} | {m['lucro_scalper']:.0f} "
            f"| {r['scalper']['regra']} | {r['plataforma']['regra']} |"
        )

    linhas += [
        "",
        "## Cadeia causal",
        "",
        "Para cada rodada: o que cada lado fez, o que observou e como isso mudou a decisão seguinte.",
        "",
    ]
    for r in registros:
        obs_s, obs_p = r["observacao_scalper"], r["observacao_plataforma"]
        bloq = ", ".join(f"{n} bloqueadas por {s}" for s, n in obs_s["bloqueadas_por_sinal"].items() if n)
        linhas += [
            f"**Rodada {r['rodada']}:** scalper usou {_grupos(r)} ({r['scalper']['regra']}: {r['scalper']['motivo']}); "
            f"plataforma com {_limiares(r)} ({r['plataforma']['regra']}: {r['plataforma']['motivo']}).",
            f"- Resposta vista pelo scalper: {obs_s['compraram']} contas compraram, {obs_s['esgotadas']} pegaram esgotado"
            f"{', ' + bloq if bloq else ', nenhuma bloqueada'}.",
            f"- Sinais vistos pela plataforma: revenda {obs_p['revenda_observada']}, "
            f"contestações {obs_p['contestacoes']}, bloqueios {obs_p['bloqueios_por_sinal']}.",
            f"- Adaptação do scalper → {r['adaptacao']['scalper']['regra']}: {r['adaptacao']['scalper']['motivo']}.",
            f"- Adaptação da plataforma → {r['adaptacao']['plataforma']['regra']}: {r['adaptacao']['plataforma']['motivo']}.",
            "",
        ]
    return "\n".join(linhas)
