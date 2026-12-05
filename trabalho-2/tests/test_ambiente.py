"""Testes do ambiente da venda (responsável: Felipe)."""
import random
from collections import Counter

from simulador import ambiente
from simulador.config import aplicar_alteracoes, carregar_config
from simulador.rodadas import executar_simulacao
from simulador.modelos import Conta, Desfecho, Estrategia


def cfg_venda(**alteracoes):
    venda = {
        "estoque": 100,
        "limite_por_cpf": 2,
        "compradores_legitimos": 10,
        "fracao_em_familia": 0.2,
        "prob_revenda_detectada": 0.6,
        "vantagem_fila_scalper": 0.0,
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


def fila_mista():
    """10 legítimos e 10 contas do scalper intercalados."""
    contas = []
    for i in range(1, 11):
        contas.append(legitima(i))
        contas.append(Conta(f"S{i:03d}", f"cpf-S{i:03d}", f"x{i}", f"y{i}", "scalper"))
    return contas


def test_sem_vantagem_de_fila_a_ordem_e_o_sorteio_de_sempre():
    contas = fila_mista()
    esperada = list(contas)
    random.Random("1-3-fila").shuffle(esperada)  # semente 1, rodada 3
    desfechos = ambiente.executar_venda(cfg_venda(vantagem_fila_scalper=0.0), 3, contas, {})
    assert [d.conta_id for d in desfechos] == [c.id for c in esperada]


def test_vantagem_total_poe_todas_as_contas_do_scalper_na_frente():
    desfechos = ambiente.executar_venda(cfg_venda(vantagem_fila_scalper=1.0), 3, fila_mista(), {})
    assert [d.origem for d in desfechos] == ["scalper"] * 10 + ["legitimo"] * 10


def test_vantagem_parcial_adianta_so_parte_das_contas_do_scalper():
    """Com 0,5, algumas contas do scalper furam a fila e outras não (sorteio com a semente)."""
    def scalper_na_frente(vantagem):
        desfechos = ambiente.executar_venda(cfg_venda(vantagem_fila_scalper=vantagem), 3, fila_mista(), {})
        origens = [d.origem for d in desfechos]
        return origens.index("legitimo")  # contas do scalper antes do primeiro legítimo

    assert scalper_na_frente(0.0) < scalper_na_frente(0.5) < scalper_na_frente(1.0) == 10


def test_com_vantagem_total_o_scalper_leva_quase_todo_o_estoque_contra_b1():
    cfg = aplicar_alteracoes(carregar_config(), {"venda.vantagem_fila_scalper": 1.0})
    rodada2 = executar_simulacao(cfg)[1]
    assert rodada2["celula_matriz"] == "A2/B1"
    assert rodada2["resultado"]["ingressos_scalper"] == 96   # 48 contas × 2, todas antes dos legítimos
    assert rodada2["resultado"]["legitimos_sem_ingresso"] == 86
