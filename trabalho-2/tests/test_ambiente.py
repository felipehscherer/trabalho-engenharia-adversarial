"""Testes do ambiente da venda (responsável: Felipe)."""
from collections import Counter

from simulador import ambiente
from simulador.modelos import Conta, Desfecho, Estrategia


def cfg_venda(**alteracoes):
    venda = {
        "estoque": 100,
        "limite_por_cpf": 2,
        "compradores_legitimos": 10,
        "fracao_em_familia": 0.2,
        "prob_revenda_detectada": 0.6,
    }
    venda.update(alteracoes)
    return {"venda": venda, "simulacao": {"semente": 1}}


def legitima(i, cartao=None, dispositivo=None):
    return Conta(f"L{i:03d}", f"cpf-L{i:03d}", cartao or f"c{i}", dispositivo or f"d{i}", "legitimo")


def test_legitimos_tem_uma_dupla_que_compartilha_cartao_e_dispositivo():
    contas = ambiente.criar_legitimos(cfg_venda())
    assert len(contas) == 10
    assert {c.origem for c in contas} == {"legitimo"}
    assert len({c.cpf for c in contas}) == 10
    assert Counter(Counter(c.cartao for c in contas).values()) == {2: 1, 1: 8}
    assert Counter(Counter(c.dispositivo for c in contas).values()) == {2: 1, 1: 8}


def test_fracao_em_familia_arredonda_para_duplas_completas():
    contas = ambiente.criar_legitimos(cfg_venda(fracao_em_familia=0.3))  # 3 contas -> 1 dupla
    assert Counter(Counter(c.cartao for c in contas).values()) == {2: 1, 1: 8}


def test_contas_do_scalper_seguem_o_agrupamento_da_estrategia():
    contas = ambiente.criar_contas_scalper(Estrategia(5, 2, 5))
    assert [c.id for c in contas] == ["S001", "S002", "S003", "S004", "S005"]
    assert [c.cartao for c in contas] == ["S-C01", "S-C01", "S-C02", "S-C02", "S-C03"]
    assert {c.dispositivo for c in contas} == {"S-D01"}
    assert {c.origem for c in contas} == {"scalper"}
    assert len({c.cpf for c in contas}) == 5


def test_venda_respeita_bloqueio():
    contas = [legitima(1), Conta("S001", "cpf-S001", "x", "y", "scalper")]
    desfechos = ambiente.executar_venda(cfg_venda(estoque=5), 1, contas, {"S001": "cartao"})
    por_id = {d.conta_id: d for d in desfechos}
    assert por_id["S001"] == Desfecho("S001", "scalper", "bloqueado", 0, "cartao")
    assert por_id["L001"] == Desfecho("L001", "legitimo", "comprou", 1, None)


def test_conta_do_scalper_compra_o_limite_por_cpf():
    contas = [Conta("S001", "cpf-S001", "x", "y", "scalper")]
    (desfecho,) = ambiente.executar_venda(cfg_venda(estoque=5), 1, contas, {})
    assert (desfecho.status, desfecho.ingressos) == ("comprou", 2)


def test_compra_parcial_quando_resta_menos_que_o_limite():
    contas = [Conta("S001", "cpf-S001", "x", "y", "scalper")]
    (desfecho,) = ambiente.executar_venda(cfg_venda(estoque=1), 1, contas, {})
    assert (desfecho.status, desfecho.ingressos) == ("comprou", 1)


def test_estoque_esgota_na_ordem_da_fila():
    contas = [legitima(i) for i in range(1, 7)]
    desfechos = ambiente.executar_venda(cfg_venda(estoque=4), 1, contas, {})
    assert [d.status for d in desfechos] == ["comprou"] * 4 + ["esgotado"] * 2
    assert sum(d.ingressos for d in desfechos) == 4


def test_ordem_da_fila_depende_da_semente_e_da_rodada():
    contas = [legitima(i) for i in range(1, 21)]
    ordem = lambda rodada: [d.conta_id for d in ambiente.executar_venda(cfg_venda(), rodada, contas, {})]
    assert ordem(1) == ordem(1)
    assert ordem(1) != ordem(2)
    assert sorted(ordem(1)) == sorted(c.id for c in contas)


def test_observacao_da_plataforma_conta_revenda_contestacoes_e_bloqueios():
    desfechos = [
        Desfecho("L001", "legitimo", "bloqueado", 0, "cartao"),
        Desfecho("L002", "legitimo", "bloqueado", 0, "dispositivo"),
        Desfecho("S001", "scalper", "comprou", 2, None),
        Desfecho("S002", "scalper", "bloqueado", 0, "cartao"),
    ]
    obs = ambiente.observacao_plataforma(cfg_venda(prob_revenda_detectada=1.0), 1, desfechos)
    assert obs.revenda_observada == 2
    assert obs.contestacoes == {"cartao": 1, "dispositivo": 1}
    assert obs.bloqueios_por_sinal == {"cartao": 2, "dispositivo": 1}
    nada = ambiente.observacao_plataforma(cfg_venda(prob_revenda_detectada=0.0), 1, desfechos)
    assert nada.revenda_observada == 0


def test_observacao_do_scalper_so_mostra_as_proprias_contas():
    desfechos = [
        Desfecho("L001", "legitimo", "comprou", 1, None),
        Desfecho("S001", "scalper", "comprou", 2, None),
        Desfecho("S002", "scalper", "bloqueado", 0, "cartao"),
    ]
    obs = ambiente.observacao_scalper(desfechos)
    assert [d.conta_id for d in obs.desfechos] == ["S001", "S002"]


def test_pedido_visivel_nao_expoe_a_origem_da_conta():
    (pedido,) = ambiente.pedidos_visiveis([Conta("S001", "cpf", "x", "y", "scalper")])
    assert (pedido.conta_id, pedido.cartao, pedido.dispositivo) == ("S001", "x", "y")
    assert not hasattr(pedido, "origem")
