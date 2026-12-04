"""Testes do agente plataforma (responsável: Eduardo)."""
from simulador.modelos import ObservacaoPlataforma, PedidoVisivel
from simulador.plataforma import Plataforma


def cfg_plat(**alteracoes):
    plataforma = {
        "ordem_dos_sinais": ["cartao", "dispositivo"],
        "limiar_inicial": 3,
        "limiar_minimo": 2,
        "revenda_alvo": 10,
        "max_contestacoes": 5,
        "rodadas_ociosas_para_relaxar": 2,
        "custo_por_sinal": 5.0,
        "penalidade_falso_positivo": 2.0,
        "adaptativa": True,
        "modo": "bloquear",
        "custo_revisao": 1.0,
    }
    plataforma.update(alteracoes)
    return {"plataforma": plataforma}


def obs(revenda=0, contestacoes=None, bloqueios=None):
    zero = {"cartao": 0, "dispositivo": 0}
    return ObservacaoPlataforma(revenda, {**zero, **(contestacoes or {})}, {**zero, **(bloqueios or {})})


def test_comeca_em_b1_sem_bloquear_ninguem():
    p = Plataforma(cfg_plat())
    pedidos = [PedidoVisivel(f"S{i}", "mesmo", "mesmo") for i in range(5)]
    assert p.postura == "B1"
    assert p.detectar(pedidos) == {}


def test_revenda_acima_do_alvo_liga_o_primeiro_sinal():
    p = Plataforma(cfg_plat())
    decisao = p.adaptar(obs(revenda=11))
    assert decisao.regra == "endurecer"
    assert "11" in decisao.motivo
    assert p.limiares == {"cartao": 3}
    assert p.postura == "B2"


def test_revenda_no_alvo_nao_endurece():
    p = Plataforma(cfg_plat())
    assert p.adaptar(obs(revenda=10)).regra == "manter"
    assert p.limiares == {}


def test_detecta_grupo_no_limiar_e_poupa_grupo_menor():
    p = Plataforma(cfg_plat())
    p.adaptar(obs(revenda=11))
    pedidos = [
        PedidoVisivel("S1", "X", "d1"),
        PedidoVisivel("S2", "X", "d2"),
        PedidoVisivel("S3", "X", "d3"),
        PedidoVisivel("L1", "Y", "d4"),
        PedidoVisivel("L2", "Y", "d5"),
        PedidoVisivel("L3", "Z", "d6"),
    ]
    assert p.detectar(pedidos) == {"S1": "cartao", "S2": "cartao", "S3": "cartao"}


def test_motivo_do_bloqueio_segue_a_ordem_dos_sinais():
    p = Plataforma(cfg_plat())
    p.adaptar(obs(revenda=11))
    p.adaptar(obs(revenda=11))
    pedidos = [PedidoVisivel(f"S{i}", "X", "D") for i in range(3)]
    assert set(p.detectar(pedidos).values()) == {"cartao"}


def test_endurecimento_liga_dispositivo_e_depois_baixa_o_limiar_do_cartao():
    p = Plataforma(cfg_plat())
    p.adaptar(obs(revenda=11))
    p.adaptar(obs(revenda=11))
    assert p.limiares == {"cartao": 3, "dispositivo": 3}
    p.adaptar(obs(revenda=11))
    assert p.limiares == {"cartao": 2, "dispositivo": 3}


def test_contestacoes_afrouxam_o_sinal_e_criam_piso():
    p = Plataforma(cfg_plat())
    for _ in range(3):
        p.adaptar(obs(revenda=50))
    assert p.limiares == {"cartao": 2, "dispositivo": 3}

    decisao = p.adaptar(obs(contestacoes={"cartao": 6}))
    assert decisao.regra == "afrouxar"
    assert p.limiares == {"cartao": 3, "dispositivo": 3}

    p.adaptar(obs(revenda=50))  # cartão está no piso: baixa o dispositivo
    assert p.limiares == {"cartao": 3, "dispositivo": 2}

    p.adaptar(obs(contestacoes={"dispositivo": 6}))
    assert p.limiares == {"cartao": 3, "dispositivo": 3}

    decisao = p.adaptar(obs(revenda=50))
    assert decisao.regra == "sem_alavanca"
    assert p.limiares == {"cartao": 3, "dispositivo": 3}


def test_contestacoes_no_limite_nao_afrouxam():
    p = Plataforma(cfg_plat())
    for _ in range(3):
        p.adaptar(obs(revenda=50))
    assert p.adaptar(obs(contestacoes={"cartao": 5})).regra != "afrouxar"
    assert p.limiares["cartao"] == 2


def test_sinal_ocioso_e_desligado_apos_n_rodadas():
    p = Plataforma(cfg_plat())
    p.adaptar(obs(revenda=11))
    assert p.adaptar(obs(bloqueios={"cartao": 0})).regra == "manter"
    decisao = p.adaptar(obs(bloqueios={"cartao": 0}))
    assert decisao.regra == "relaxar"
    assert p.limiares == {}
    assert p.postura == "B1"


def test_sinal_que_bloqueia_continua_ligado():
    p = Plataforma(cfg_plat())
    p.adaptar(obs(revenda=11))
    for _ in range(3):
        assert p.adaptar(obs(bloqueios={"cartao": 4})).regra == "manter"
    assert p.limiares == {"cartao": 3}


def test_plataforma_nao_adaptativa_fica_em_b1():
    p = Plataforma(cfg_plat(adaptativa=False))
    decisao = p.adaptar(obs(revenda=99))
    assert decisao.regra == "fixa"
    assert p.limiares == {}
