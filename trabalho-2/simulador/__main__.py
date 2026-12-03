"""Linha de comando: `python -m simulador [--config ARQ] [--rodadas N] [--saida PASTA] [--sensibilidade]`."""
from __future__ import annotations

import argparse
from pathlib import Path

from simulador.config import aplicar_alteracoes, carregar_config
from simulador.rodadas import executar_simulacao, salvar_evidencias
from simulador.sensibilidade import executar_cenarios, tabela_sensibilidade

PASTA_PADRAO = Path(__file__).resolve().parent.parent / "resultados"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Simulação adversarial scalper × plataforma")
    parser.add_argument("--config", help="arquivo TOML (padrão: config.toml)")
    parser.add_argument("--rodadas", type=int, help="sobrescreve simulacao.rodadas")
    parser.add_argument("--saida", default=str(PASTA_PADRAO), help="pasta das evidências")
    parser.add_argument("--sensibilidade", action="store_true", help="roda também os cenários alternativos")
    args = parser.parse_args(argv)

    cfg = carregar_config(args.config)
    if args.rodadas is not None:
        cfg = aplicar_alteracoes(cfg, {"simulacao.rodadas": args.rodadas})

    registros = executar_simulacao(cfg)
    pasta = salvar_evidencias(registros, args.saida)
    for r in registros:
        res = r["resultado"]
        print(
            f"Rodada {r['rodada']:>2} {r['celula_matriz']}: scalper {res['ingressos_scalper']:>3} ingressos, "
            f"legítimos sem ingresso {res['legitimos_sem_ingresso']:>2}, falsos positivos {res['falsos_positivos']:>2} | "
            f"scalper -> {r['adaptacao']['scalper']['regra']}, plataforma -> {r['adaptacao']['plataforma']['regra']}"
        )
    if args.sensibilidade:
        (pasta / "sensibilidade.md").write_text(tabela_sensibilidade(executar_cenarios(cfg)), encoding="utf-8")
    print(f"Evidências gravadas em {pasta}")


if __name__ == "__main__":
    main()
