"""Orquestrador das rodadas e registro de evidências (responsável: Lucas).

Ciclo de cada rodada:
  1. ação: scalper e plataforma decidem ao mesmo tempo (sem ver a decisão do outro);
  2. resposta: o ambiente processa a fila aplicando os bloqueios da plataforma;
  3. observação: cada agente recebe só o que consegue ver;
  4. adaptação: cada agente atualiza suas crenças/parâmetros para a próxima rodada.
"""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from simulador import ambiente
from simulador.modelos import SINAIS, Decisao
from simulador.plataforma import Plataforma
from simulador.scalper import Scalper, custo_estrategia


def executar_simulacao(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    scalper, plataforma = Scalper(cfg), Plataforma(cfg)
    legitimos = ambiente.criar_legitimos(cfg)
    decisao_plataforma = Decisao("inicial", "configuração inicial: só fila e limite por CPF (B1)")
    registros = []

    for rodada in range(1, cfg["simulacao"]["rodadas"] + 1):
        estrategia, decisao_scalper = scalper.decidir(rodada)
        limiares = dict(plataforma.limiares)
        postura = plataforma.postura

        contas = legitimos + ambiente.criar_contas_scalper(estrategia)
        bloqueios = plataforma.detectar(ambiente.pedidos_visiveis(contas))
        desfechos = ambiente.executar_venda(cfg, rodada, contas, bloqueios, plataforma.modo)

        obs_s = ambiente.observacao_scalper(desfechos)
        obs_p = ambiente.observacao_plataforma(cfg, rodada, desfechos)
        adapt_s = scalper.observar(rodada, estrategia, obs_s)
        adapt_p = plataforma.adaptar(obs_p)

        registros.append({
            "rodada": rodada,
            "celula_matriz": f"{estrategia.acao_matriz}/{postura}",
            "scalper": {
                "estrategia": asdict(estrategia),
                "acao": estrategia.acao_matriz,
                "regra": decisao_scalper.regra,
                "motivo": decisao_scalper.motivo,
            },
            "plataforma": {
                "postura": postura,
                "limiares": limiares,
                "regra": decisao_plataforma.regra,
                "motivo": decisao_plataforma.motivo,
            },
            "resultado": _resultado(desfechos, plataforma.modo),
            "observacao_scalper": _resumo_obs_scalper(obs_s),
            "observacao_plataforma": asdict(obs_p),
            "adaptacao": {"scalper": asdict(adapt_s), "plataforma": asdict(adapt_p)},
            "metricas": _metricas(cfg, estrategia, desfechos, limiares),
        })
        decisao_plataforma = adapt_p
    return registros


def _resultado(desfechos, modo) -> dict[str, Any]:
    legit = [d for d in desfechos if d.origem == "legitimo"]
    scalp = [d for d in desfechos if d.origem == "scalper"]
    return {
        "ingressos_legitimos": sum(d.ingressos for d in legit),
        "ingressos_scalper": sum(d.ingressos for d in scalp),
        "legitimos_sem_ingresso": sum(d.status != "comprou" for d in legit),
        "falsos_positivos": sum(d.status == "bloqueado" for d in legit),
        "contas_scalper_bloqueadas": sum(d.status == "bloqueado" for d in scalp),
        "legitimos_retidos": sum(d.motivo_bloqueio is not None and d.status != "bloqueado" for d in legit),
        "contas_revisadas": sum(d.motivo_bloqueio is not None for d in desfechos) if modo == "reter" else 0,
    }


def _resumo_obs_scalper(obs) -> dict[str, Any]:
    return {
        "compraram": sum(d.status == "comprou" for d in obs.desfechos),
        "esgotadas": sum(d.status == "esgotado" for d in obs.desfechos),
        "bloqueadas_por_sinal": {s: sum(d.motivo_bloqueio == s for d in obs.desfechos) for s in SINAIS},
        "ingressos": sum(d.ingressos for d in obs.desfechos),
    }


def _metricas(cfg, estrategia, desfechos, limiares) -> dict[str, float]:
    plat = cfg["plataforma"]
    res = _resultado(desfechos, plat["modo"])
    custo = custo_estrategia(estrategia, cfg)
    custo_defesa = len(limiares) * plat["custo_por_sinal"]
    custo_revisao = res["contas_revisadas"] * plat["custo_revisao"]
    return {
        "custo_scalper": custo,
        "lucro_scalper": res["ingressos_scalper"] * cfg["scalper"]["agio_por_ingresso"] - custo,
        "custo_defesa": custo_defesa,
        "custo_revisao": custo_revisao,
        "utilidade_plataforma": res["ingressos_legitimos"] - custo_defesa - custo_revisao
        - res["falsos_positivos"] * plat["penalidade_falso_positivo"],
    }


def salvar_evidencias(registros: list[dict[str, Any]], pasta: str | Path) -> Path:
    from simulador.evolucao import gravar_evolucao
    from simulador.relatorio import gerar_relatorio

    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    with open(pasta / "rodadas.jsonl", "w", encoding="utf-8") as arq:
        for r in registros:
            arq.write(json.dumps(r, ensure_ascii=False) + "\n")
    (pasta / "relatorio.md").write_text(gerar_relatorio(registros), encoding="utf-8")
    gravar_evolucao(registros, pasta / "evolucao.svg")
    return pasta
