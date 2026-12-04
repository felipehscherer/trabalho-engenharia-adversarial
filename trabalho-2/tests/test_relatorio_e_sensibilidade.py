"""Testes do relatório, da sensibilidade e da CLI (responsáveis: Lucas e Eduardo)."""
import json

import pytest

from simulador.__main__ import main
from simulador.config import ConfigInvalida, carregar_config
from simulador.relatorio import gerar_relatorio
from simulador.rodadas import executar_simulacao
from simulador.sensibilidade import executar_cenarios, tabela_sensibilidade


@pytest.fixture(scope="module")
def cenarios():
    return {c["nome"]: c for c in executar_cenarios(carregar_config())}


def test_relatorio_tem_uma_linha_por_rodada_e_a_cadeia_causal():
    registros = executar_simulacao(carregar_config())
    texto = gerar_relatorio(registros)
    assert "| Rodada |" in texto
    for r in registros:
        assert f"\n| {r['rodada']} | {r['celula_matriz']} |" in texto
    assert "## Cadeia causal" in texto
    bloqueada = next(r for r in registros if r["observacao_scalper"]["bloqueadas_por_sinal"]["cartao"])
    assert f"Rodada {bloqueada['rodada']}:" in texto
    assert "bloqueadas por cartao" in texto


def test_cenarios_rodam_na_ordem_do_arquivo(cenarios):
    nomes = [c["nome"] for c in carregar_config()["cenario"]]
    assert list(cenarios) == nomes


def test_plataforma_fixa_entrega_mais_ingressos_ao_scalper(cenarios):
    fixa, base = cenarios["plataforma fixa (contrafactual)"], cenarios["base"]
    assert fixa["resumo"]["contas_scalper_bloqueadas"] == 0
    assert fixa["resumo"]["ingressos_scalper"] > base["resumo"]["ingressos_scalper"]


def test_agio_baixo_faz_o_scalper_recuar(cenarios):
    regras = [r["scalper"]["regra"] for r in cenarios["ágio baixo"]["registros"]]
    assert "recuar" in regras
    assert "recuar" not in [r["scalper"]["regra"] for r in cenarios["base"]["registros"]]


def test_reinvestimento_faz_o_agio_alto_deixar_de_ser_igual_a_base(cenarios):
    serie = lambda nome: cenarios[nome]["resumo"]["serie_scalper"]
    assert serie("ágio alto") == serie("base")
    assert serie("ágio alto com reinvestimento") != serie("ágio alto")


def test_tabela_de_sensibilidade_lista_todos_os_cenarios(cenarios):
    texto = tabela_sensibilidade(list(cenarios.values()))
    for nome in cenarios:
        assert f"| {nome} |" in texto


def test_cenario_com_chave_errada_falha():
    cfg = carregar_config()
    cfg["cenario"] = [{"nome": "x", "motivo": "x", "alteracoes": {"scalper.nao_existe": 1}}]
    with pytest.raises(ConfigInvalida):
        executar_cenarios(cfg)


def test_cli_grava_evidencias(tmp_path):
    main(["--saida", str(tmp_path), "--rodadas", "3"])
    linhas = (tmp_path / "rodadas.jsonl").read_text(encoding="utf-8").splitlines()
    assert [json.loads(l)["rodada"] for l in linhas] == [1, 2, 3]
    assert "| 3 |" in (tmp_path / "relatorio.md").read_text(encoding="utf-8")
    assert not (tmp_path / "sensibilidade.md").exists()


def test_cli_com_sensibilidade(tmp_path):
    main(["--saida", str(tmp_path), "--sensibilidade"])
    assert "| ágio baixo |" in (tmp_path / "sensibilidade.md").read_text(encoding="utf-8")


def test_cli_funciona_em_terminal_windows_cp1252(tmp_path):
    """Regressão: '→' na saída quebrava no console padrão do Windows."""
    import os
    import subprocess
    import sys
    from pathlib import Path

    raiz = Path(__file__).resolve().parent.parent
    env = {**os.environ, "PYTHONIOENCODING": "cp1252"}
    proc = subprocess.run(
        [sys.executable, "-m", "simulador", "--saida", str(tmp_path), "--rodadas", "3"],
        cwd=raiz, env=env, capture_output=True,
    )
    assert proc.returncode == 0, proc.stderr.decode("cp1252", "replace")
    assert b"Rodada  3" in proc.stdout
