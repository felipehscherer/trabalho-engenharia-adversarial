"""Testes de integração das rodadas adversariais (responsável: Lucas).

Não comparam com uma sequência roteirizada: verificam relações causais
(observação na rodada t -> mudança na rodada t+1) e um contrafactual.
"""
import pytest

from simulador.config import aplicar_alteracoes, carregar_config
from simulador.rodadas import executar_simulacao

CAMPOS = {
    "rodada", "celula_matriz", "scalper", "plataforma", "resultado",
    "observacao_scalper", "observacao_plataforma", "adaptacao", "metricas",
}


@pytest.fixture(scope="module")
def base():
    return executar_simulacao(carregar_config())


@pytest.fixture(scope="module")
def plataforma_fixa():
    return executar_simulacao(aplicar_alteracoes(carregar_config(), {"plataforma.adaptativa": False}))


def grupo(r, sinal):
    return r["scalper"]["estrategia"][f"contas_por_{sinal}"]


def test_um_registro_completo_por_rodada(base):
    assert [r["rodada"] for r in base] == list(range(1, 13))
    for r in base:
        assert set(r) == CAMPOS
        assert r["scalper"]["motivo"] and r["plataforma"]["motivo"]
        assert r["adaptacao"]["scalper"]["motivo"] and r["adaptacao"]["plataforma"]["motivo"]


def test_simulacao_e_deterministica(base):
    assert executar_simulacao(carregar_config()) == base


def test_estoque_nunca_e_excedido(base):
    for r in base:
        res = r["resultado"]
        assert res["ingressos_legitimos"] + res["ingressos_scalper"] <= 100


def test_primeiras_rodadas_seguem_a_matriz_do_trabalho_1(base):
    assert base[0]["celula_matriz"] == "A1/B1"   # sonda contra controle básico
    assert base[1]["celula_matriz"] == "A2/B1"   # automação contra controle básico


def test_bloqueio_por_um_sinal_reduz_o_agrupamento_nesse_sinal_na_rodada_seguinte(base):
    casos = 0
    for atual, seguinte in zip(base, base[1:]):
        for sinal in ("cartao", "dispositivo"):
            if atual["observacao_scalper"]["bloqueadas_por_sinal"][sinal] > 0:
                casos += 1
                assert grupo(seguinte, sinal) < grupo(atual, sinal), (atual["rodada"], sinal)
    assert casos >= 3  # a propriedade precisa ser exercitada, não vale por vacuidade


def test_revenda_alta_sem_contestacao_endurece_a_plataforma(base):
    casos = 0
    for r in base:
        obs = r["observacao_plataforma"]
        if obs["revenda_observada"] > 10 and max(obs["contestacoes"].values()) <= 5:
            casos += 1
            assert r["adaptacao"]["plataforma"]["regra"] in {"endurecer", "sem_alavanca"}
    assert casos >= 2


def test_contestacoes_altas_afrouxam_a_plataforma(base):
    afrouxou = [r for r in base if max(r["observacao_plataforma"]["contestacoes"].values()) > 5]
    assert afrouxou
    assert all(r["adaptacao"]["plataforma"]["regra"] == "afrouxar" for r in afrouxou)


def test_contrafactual_sem_resposta_da_plataforma_o_scalper_nao_diversifica(base, plataforma_fixa):
    assert all(r["resultado"]["contas_scalper_bloqueadas"] == 0 for r in plataforma_fixa)
    ataques = [r for r in plataforma_fixa if r["scalper"]["acao"] == "A2"]
    assert ataques and all(grupo(r, "cartao") == r["scalper"]["estrategia"]["contas"] for r in ataques)
    # Na execução base, a resposta da plataforma leva o scalper a isolar cartões.
    assert any(grupo(r, "cartao") == 1 and r["scalper"]["acao"] == "A2" for r in base)


def test_configuracao_padrao_mostra_disputa_sem_vencedor_fixo(base):
    ingressos = [r["resultado"]["ingressos_scalper"] for r in base]
    alto = [i for i, v in enumerate(ingressos) if v >= 30]
    assert alto, ingressos
    assert any(v <= 5 for v in ingressos[alto[0] + 1:]), ingressos       # a plataforma reage
    assert any(v >= 20 for v in ingressos[alto[0] + 2:]), ingressos      # e o scalper volta
    mudancas_scalper = sum(a["scalper"]["estrategia"] != b["scalper"]["estrategia"] for a, b in zip(base, base[1:]))
    mudancas_plataforma = sum(a["plataforma"]["limiares"] != b["plataforma"]["limiares"] for a, b in zip(base, base[1:]))
    assert mudancas_scalper >= 3 and mudancas_plataforma >= 3
