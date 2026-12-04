"""Testes do agente scalper (responsável: Rafael).

Com a configuração base (custo_conta=30, custo_cartao=40, custo_dispositivo=20,
orcamento=1500, max_contas=60), os números esperados são:
- tudo agrupado: 30n + 40 + 20 <= 1500  -> n = 48
- 1 conta por cartão: 70n + 20 <= 1500   -> n = 21
- 1 conta por cartão e por dispositivo: 90n <= 1500 -> n = 16
- 2 contas por cartão: 30n + 40*ceil(n/2) + 20 <= 1500 -> n = 29
"""
from simulador.modelos import Desfecho, Estrategia, ObservacaoScalper
from simulador.scalper import Scalper, custo_estrategia


def cfg_sc(**alteracoes):
    scalper = {
        "agio_por_ingresso": 150.0,
        "custo_conta": 30.0,
        "custo_cartao": 40.0,
        "custo_dispositivo": 20.0,
        "orcamento": 1500.0,
        "max_contas": 60,
        "contas_iniciais": 1,
        "rodadas_para_reagrupar": 2,
        "memoria_de_bloqueio": 4,
        "adaptativo": True,
        "fracao_reinvestida": 0.0,
    }
    scalper.update(alteracoes)
    return {"venda": {"limite_por_cpf": 2}, "scalper": scalper}


def observacao(estrategia, status, motivo=None, compraram=None):
    """Todas as contas com o mesmo status; `compraram` limita quantas compraram."""
    desfechos = []
    for i in range(estrategia.contas):
        st = status
        if status == "comprou" and compraram is not None and i >= compraram:
            st = "esgotado"
        ingressos = 2 if st == "comprou" else 0
        desfechos.append(Desfecho(f"S{i + 1:03d}", "scalper", st, ingressos, motivo if st == "bloqueado" else None))
    return ObservacaoScalper(tuple(desfechos))


def rodar(scalper, rodada, status, motivo=None):
    estrategia, _ = scalper.decidir(rodada)
    scalper.observar(rodada, estrategia, observacao(estrategia, status, motivo))
    return estrategia


def test_custo_da_estrategia_soma_contas_cartoes_e_dispositivos():
    assert custo_estrategia(Estrategia(5, 2, 5), cfg_sc()) == 5 * 30 + 3 * 40 + 1 * 20


def test_compra_comum_nao_tem_custo_de_ataque():
    assert custo_estrategia(Estrategia(1, 1, 1), cfg_sc()) == 0


def test_primeira_rodada_e_uma_sonda_com_compra_comum():
    estrategia, decisao = Scalper(cfg_sc()).decidir(1)
    assert estrategia == Estrategia(1, 1, 1)
    assert estrategia.acao_matriz == "A1"
    assert decisao.regra == "sondar"


def test_sem_bloqueio_escala_ate_o_orcamento_agrupando_tudo():
    s = Scalper(cfg_sc())
    rodar(s, 1, "comprou")
    estrategia, decisao = s.decidir(2)
    assert estrategia == Estrategia(48, 48, 48)
    assert estrategia.acao_matriz == "A2"
    assert decisao.regra == "atacar"


def test_bloqueio_por_cartao_isola_cartoes():
    s = Scalper(cfg_sc())
    rodar(s, 1, "comprou")
    estrategia = rodar(s, 2, "bloqueado", "cartao")
    assert estrategia == Estrategia(48, 48, 48)
    assert s.ultima_adaptacao.regra == "isolar_cartao"
    assert s.decidir(3)[0] == Estrategia(21, 1, 21)


def test_bloqueio_por_dispositivo_isola_dispositivos():
    s = Scalper(cfg_sc())
    rodar(s, 1, "comprou")
    rodar(s, 2, "bloqueado", "cartao")
    assert rodar(s, 3, "bloqueado", "dispositivo") == Estrategia(21, 1, 21)
    assert s.decidir(4)[0] == Estrategia(16, 1, 1)


def test_reagrupa_apos_rodadas_sem_bloqueio_e_volta_ao_ultimo_ok_se_bloqueado():
    s = Scalper(cfg_sc())
    rodar(s, 1, "comprou")
    rodar(s, 2, "bloqueado", "cartao")
    assert rodar(s, 3, "comprou") == Estrategia(21, 1, 21)
    assert rodar(s, 4, "comprou") == Estrategia(21, 1, 21)
    estrategia, decisao = s.decidir(5)
    assert estrategia == Estrategia(29, 2, 29)
    assert decisao.regra == "reagrupar"
    s.observar(5, estrategia, observacao(estrategia, "bloqueado", "cartao"))
    assert s.ultima_adaptacao.regra == "isolar_cartao"  # o último que passou era 1 conta por cartão
    assert s.decidir(6)[0] == Estrategia(21, 1, 21)


def test_memoria_de_bloqueio_limita_o_reagrupamento_ate_expirar():
    s = Scalper(cfg_sc())
    rodar(s, 1, "comprou")
    rodar(s, 2, "bloqueado", "cartao")          # bloqueado com 48 -> isola
    rodar(s, 3, "comprou")
    rodar(s, 4, "comprou")
    assert rodar(s, 5, "comprou").contas_por_cartao == 2
    rodar(s, 6, "comprou")
    assert rodar(s, 7, "bloqueado", "cartao").contas_por_cartao == 4  # bloqueado com 4
    assert s.ultima_adaptacao.regra == "voltar_ao_ultimo_ok_cartao"   # volta a 2, que passou
    rodar(s, 8, "comprou")
    rodar(s, 9, "comprou")
    assert rodar(s, 10, "bloqueado", "cartao").contas_por_cartao == 3  # testa 3 (< 4 lembrado)
    rodar(s, 11, "comprou")
    rodar(s, 12, "comprou")
    assert rodar(s, 13, "comprou").contas_por_cartao == 2   # lembra que 3 bloqueou (há 3 rodadas)
    assert rodar(s, 14, "comprou").contas_por_cartao == 2   # há 4 rodadas: ainda lembra
    assert rodar(s, 15, "comprou").contas_por_cartao == 4   # há 5 rodadas: esqueceu, volta a testar


def test_margem_negativa_faz_o_scalper_recuar_para_compra_comum():
    s = Scalper(cfg_sc(agio_por_ingresso=10.0))
    rodar(s, 1, "comprou")
    estrategia, decisao = s.decidir(2)
    assert estrategia == Estrategia(1, 1, 1)
    assert decisao.regra == "recuar"


def test_taxa_de_sucesso_observada_reduz_a_margem_esperada():
    s = Scalper(cfg_sc(agio_por_ingresso=20.0))
    rodar(s, 1, "comprou")
    estrategia, _ = s.decidir(2)
    assert estrategia == Estrategia(48, 48, 48)   # 2*20*1.0 = 40 > 31.25 por conta
    s.observar(2, estrategia, observacao(estrategia, "comprou", compraram=10))
    estrategia, decisao = s.decidir(3)            # taxa 10/48: 8.3 < 31.25 por conta
    assert estrategia == Estrategia(1, 1, 1)
    assert decisao.regra == "recuar"


def test_scalper_nao_adaptativo_mantem_o_agrupamento():
    s = Scalper(cfg_sc(adaptativo=False))
    rodar(s, 1, "comprou")
    rodar(s, 2, "bloqueado", "cartao")
    assert s.decidir(3)[0] == Estrategia(48, 48, 48)


def scalper_isolado_apos_venda(**alteracoes):
    """16 contas isoladas (custo 1440) compram 32 ingressos a 232,5: lucro 7440 - 1440 = 6000."""
    s = Scalper(cfg_sc(agio_por_ingresso=232.5, **alteracoes))
    s.tamanho = {"cartao": 1, "dispositivo": 1}
    estrategia = Estrategia(16, 1, 1)
    s.observar(2, estrategia, observacao(estrategia, "comprou"))
    return s


def test_lucro_reinvestido_aumenta_o_orcamento_e_o_numero_de_contas():
    estrategia, decisao = scalper_isolado_apos_venda(fracao_reinvestida=0.5).decidir(3)
    assert estrategia == Estrategia(50, 1, 1)   # (1500 + 0,5 * 6000) / 90 = 50
    assert "orçamento 4500 = 1500 + 50% do lucro 6000" in decisao.motivo


def test_sem_fracao_reinvestida_o_orcamento_nao_muda():
    estrategia, decisao = scalper_isolado_apos_venda().decidir(3)
    assert estrategia == Estrategia(16, 1, 1)
    assert "orçamento 4500" not in decisao.motivo


def test_so_o_lucro_da_rodada_anterior_conta_e_prejuizo_nao_reduz_o_orcamento():
    s = scalper_isolado_apos_venda(fracao_reinvestida=0.5)
    estrategia = rodar(s, 3, "bloqueado", "cartao")     # 50 contas barradas: lucro -4500
    assert estrategia == Estrategia(50, 1, 1)
    assert s.decidir(4)[0] == Estrategia(16, 1, 1)      # volta ao orçamento base, nunca abaixo
