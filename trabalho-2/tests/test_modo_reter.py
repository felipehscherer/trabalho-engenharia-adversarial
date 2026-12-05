"""Testes do modo "reter para revisão" da plataforma (responsável: Eduardo).

No modo reter (T1 §3.3, rodada 3), a conta sinalizada não é barrada na fila:
a compra fica retida e passa por revisão. A do scalper é cancelada; a do
legítimo é liberada, sem contestação, mas cada revisão custa à plataforma.
"""
import pytest

from simulador import ambiente
from simulador.config import ConfigInvalida, aplicar_alteracoes, carregar_config
from simulador.modelos import Conta
from simulador.rodadas import executar_simulacao


def cfg_venda():
    venda = {"estoque": 3, "limite_por_cpf": 2, "prob_revenda_detectada": 1.0, "vantagem_fila_scalper": 0.0}
    return {"venda": venda, "simulacao": {"semente": 1}}


def contas_mistas():
    return [
        Conta("L001", "cpf-L001", "F", "dF", "legitimo"),
        Conta("L002", "cpf-L002", "F", "dF", "legitimo"),
        Conta("S001", "cpf-S001", "X", "dX", "scalper"),
        Conta("S002", "cpf-S002", "X", "dX", "scalper"),
    ]


SINALIZADAS = {"L001": "cartao", "L002": "cartao", "S001": "cartao", "S002": "cartao"}


def por_id(desfechos):
    return {d.conta_id: d for d in desfechos}


@pytest.fixture(scope="module")
def reter():
    return executar_simulacao(aplicar_alteracoes(carregar_config(), {"plataforma.modo": "reter"}))


@pytest.fixture(scope="module")
def base():
    return executar_simulacao(carregar_config())


def test_no_modo_reter_legitimo_sinalizado_termina_com_ingresso():
    d = por_id(ambiente.executar_venda(cfg_venda(), 1, contas_mistas(), SINALIZADAS, modo="reter"))
    assert (d["L001"].status, d["L001"].ingressos, d["L001"].motivo_bloqueio) == ("comprou", 1, "cartao")
    assert (d["L002"].status, d["L002"].ingressos, d["L002"].motivo_bloqueio) == ("comprou", 1, "cartao")


def test_no_modo_reter_conta_do_scalper_e_cancelada_sem_ingresso():
    d = por_id(ambiente.executar_venda(cfg_venda(), 1, contas_mistas(), SINALIZADAS, modo="reter"))
    assert (d["S001"].status, d["S001"].ingressos, d["S001"].motivo_bloqueio) == ("bloqueado", 0, "cartao")
    assert (d["S002"].status, d["S002"].ingressos, d["S002"].motivo_bloqueio) == ("bloqueado", 0, "cartao")


def test_modo_bloquear_continua_barrando_o_legitimo():
    d = por_id(ambiente.executar_venda(cfg_venda(), 1, contas_mistas(), SINALIZADAS))
    assert (d["L001"].status, d["L001"].ingressos) == ("bloqueado", 0)


def test_no_modo_reter_legitimo_liberado_nao_contesta_mas_conta_como_sinalizado():
    desfechos = ambiente.executar_venda(cfg_venda(), 1, contas_mistas(), SINALIZADAS, modo="reter")
    obs = ambiente.observacao_plataforma(cfg_venda(), 1, desfechos)
    assert obs.contestacoes == {"cartao": 0, "dispositivo": 0}
    assert obs.bloqueios_por_sinal == {"cartao": 4, "dispositivo": 0}
    assert obs.revenda_observada == 0


def test_modo_desconhecido_e_rejeitado():
    with pytest.raises(ConfigInvalida, match="plataforma.modo deve ser"):
        aplicar_alteracoes(carregar_config(), {"plataforma.modo": "ignorar"})


def test_custo_de_revisao_negativo_e_rejeitado():
    with pytest.raises(ConfigInvalida, match="plataforma.custo_revisao deve ser"):
        aplicar_alteracoes(carregar_config(), {"plataforma.custo_revisao": -1.0})


def test_simulacao_no_modo_reter_nao_tem_falso_positivo_nem_contestacao(reter):
    retidos = sum(r["resultado"]["legitimos_retidos"] for r in reter)
    assert retidos >= 3  # a propriedade precisa ser exercitada, não passar por vacuidade
    for r in reter:
        assert r["resultado"]["falsos_positivos"] == 0
        assert r["observacao_plataforma"]["contestacoes"] == {"cartao": 0, "dispositivo": 0}


def test_custo_de_revisao_entra_na_utilidade(reter):
    custo = carregar_config()["plataforma"]["custo_revisao"]
    revisadas = [r for r in reter if r["resultado"]["contas_revisadas"] > 0]
    assert len(revisadas) >= 3
    for r in reter:
        res, m = r["resultado"], r["metricas"]
        assert m["custo_revisao"] == res["contas_revisadas"] * custo
        assert m["utilidade_plataforma"] == res["ingressos_legitimos"] - m["custo_defesa"] - m["custo_revisao"]


def test_modo_bloquear_nao_tem_custo_de_revisao(base):
    assert all(r["metricas"]["custo_revisao"] == 0 for r in base)
    assert all(r["resultado"]["legitimos_retidos"] == 0 for r in base)
    assert sum(r["resultado"]["falsos_positivos"] for r in base) > 0
