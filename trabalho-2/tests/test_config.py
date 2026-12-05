"""Testes da configuração (responsável: Felipe)."""
import re

import pytest

from simulador.config import CAMINHO_PADRAO, ConfigInvalida, aplicar_alteracoes, carregar_config


def test_carrega_valores_do_arquivo_padrao():
    cfg = carregar_config()
    assert cfg["venda"]["estoque"] == 100
    assert cfg["venda"]["limite_por_cpf"] == 2
    assert cfg["plataforma"]["ordem_dos_sinais"] == ["cartao", "dispositivo"]
    assert cfg["cenario"][0]["nome"] == "base"


@pytest.mark.parametrize(
    "chave, valor, trecho",
    [
        ("simulacao.rodadas", 2, "rodadas"),
        ("plataforma.limiar_minimo", 1, "limiar_minimo"),
        ("plataforma.limiar_inicial", 1, "limiar_inicial"),
        ("venda.fracao_em_familia", 1.5, "fracao_em_familia"),
        ("venda.prob_revenda_detectada", -0.1, "prob_revenda_detectada"),
        ("venda.vantagem_fila_scalper", 1.5, "vantagem_fila_scalper deve estar entre 0 e 1"),
        ("plataforma.ordem_dos_sinais", ["cartao", "cpf"], "ordem_dos_sinais"),
    ],
)
def test_rejeita_valores_invalidos(chave, valor, trecho):
    with pytest.raises(ConfigInvalida, match=trecho):
        aplicar_alteracoes(carregar_config(), {chave: valor})


def test_aplicar_alteracoes_nao_modifica_original():
    cfg = carregar_config()
    nova = aplicar_alteracoes(cfg, {"scalper.agio_por_ingresso": 40.0})
    assert nova["scalper"]["agio_por_ingresso"] == 40.0
    assert cfg["scalper"]["agio_por_ingresso"] == 150.0


def test_alteracao_com_chave_inexistente_falha():
    with pytest.raises(ConfigInvalida, match="scalper.agio_errado"):
        aplicar_alteracoes(carregar_config(), {"scalper.agio_errado": 1})


def test_todo_parametro_tem_comentario_explicando_o_motivo():
    """Cada hipótese precisa de comentário logo acima (exigência da documentação)."""
    linhas = CAMINHO_PADRAO.read_text(encoding="utf-8").splitlines()
    sem_comentario = []
    secao = ""
    for i, linha in enumerate(linhas):
        if linha.startswith("["):
            secao = linha
        if secao == "[[cenario]]":
            continue
        if re.match(r"^[a-z_]+\s*=", linha):
            anterior = linhas[i - 1].strip()
            if not anterior.startswith("#"):
                sem_comentario.append(linha)
    assert sem_comentario == []


@pytest.mark.parametrize("fracao", [-0.1, 1.1])
def test_fracao_reinvestida_fora_de_0_a_1_e_rejeitada(fracao):
    with pytest.raises(ConfigInvalida, match="fracao_reinvestida deve estar entre 0 e 1"):
        aplicar_alteracoes(carregar_config(), {"scalper.fracao_reinvestida": fracao})
