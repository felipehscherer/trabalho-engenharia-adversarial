"""Agente scalper, o adversário (responsável: Rafael).

Objetivo: maximizar o lucro = ingressos × ágio − custo de contas, cartões e
dispositivos. Ações: quantas contas usar e quantas contas dividem o mesmo
cartão/dispositivo (agrupar é barato, isolar é caro).

Crenças (atualizadas só com o que ele observa das próprias contas):
- tamanho de grupo permitido por sinal (None = sem restrição conhecida);
- último tamanho que passou e último que foi bloqueado (com memória limitada);
- taxa de sucesso das contas não bloqueadas (estoque esgotando antes).

Regras de decisão:
- rodada 1: SONDAR com compra comum (T1 §3.3, rodada 1);
- conta bloqueada pelo sinal s -> volta ao último tamanho que passou em s, ou
  ISOLA s (1 conta por atributo);
- N rodadas sem bloqueio em s -> REAGRUPAR (dobra o grupo para economizar),
  sem chegar ao tamanho bloqueado que ainda lembra;
- escolhe o maior número de contas que cabe no orçamento; se a margem
  esperada por conta for <= 0, RECUA para compra comum (A1);
- orçamento da rodada = base + fração do lucro da rodada anterior
  (prejuízo não reduz o base).
"""
from __future__ import annotations

import math
from typing import Any

from simulador.modelos import SINAIS, Decisao, Estrategia, ObservacaoScalper

COMPRA_COMUM = Estrategia(1, 1, 1)


def custo_estrategia(estrategia: Estrategia, cfg: dict[str, Any]) -> float:
    """Custo da abertura. Compra comum usa a própria identidade: custo de ataque zero."""
    if estrategia == COMPRA_COMUM:
        return 0.0
    sc = cfg["scalper"]
    n = estrategia.contas
    return (
        n * sc["custo_conta"]
        + math.ceil(n / estrategia.contas_por_cartao) * sc["custo_cartao"]
        + math.ceil(n / estrategia.contas_por_dispositivo) * sc["custo_dispositivo"]
    )


class Scalper:
    def __init__(self, cfg: dict[str, Any]):
        self.cfg = cfg
        self.sc = cfg["scalper"]
        self.tamanho: dict[str, int | None] = {s: None for s in SINAIS}
        self.ultimo_ok: dict[str, int | None] = {s: None for s in SINAIS}
        self.bloqueio_lembrado: dict[str, tuple[int, int] | None] = {s: None for s in SINAIS}  # (tamanho, rodada)
        self.rodadas_sem_bloqueio = {s: 0 for s in SINAIS}
        self.taxa_sucesso = 1.0
        self.lucro_anterior = 0.0
        self.orcamento = self.sc["orcamento"]
        self.ultima_adaptacao = Decisao("inicial", "sem observações ainda")

    # ------------------------------------------------------------- decisão
    def decidir(self, rodada: int) -> tuple[Estrategia, Decisao]:
        if rodada == 1:
            n = self.sc["contas_iniciais"]
            if n == 1:
                return COMPRA_COMUM, Decisao("sondar", "primeira abertura: compra comum para observar as defesas")
            return self._estrategia_com(n), Decisao("sondar", f"primeira abertura com {n} contas")

        reagrupou = self._reagrupar(rodada)
        estrategia = self._maior_estrategia_no_orcamento()
        receita = self.cfg["venda"]["limite_por_cpf"] * self.sc["agio_por_ingresso"] * self.taxa_sucesso
        if estrategia is None:
            return COMPRA_COMUM, Decisao("recuar", "orçamento não cobre nem duas contas")
        custo_medio = custo_estrategia(estrategia, self.cfg) / estrategia.contas
        if receita <= custo_medio:
            return COMPRA_COMUM, Decisao(
                "recuar",
                f"receita esperada por conta {receita:.1f} (taxa de sucesso {self.taxa_sucesso:.2f}) "
                f"<= custo por conta {custo_medio:.1f}: volta à compra comum",
            )
        margem = f"margem esperada por conta {receita - custo_medio:.1f}"
        base = self.sc["orcamento"]
        if self.orcamento > base:
            margem += (f"; orçamento {self.orcamento:.0f} = {base:.0f} + "
                       f"{self.sc['fracao_reinvestida']:.0%} do lucro {self.lucro_anterior:.0f}")
        if reagrupou:
            return estrategia, Decisao("reagrupar", f"{'; '.join(reagrupou)}; {margem}")
        return estrategia, Decisao("atacar", f"{estrategia.contas} contas no orçamento; {margem}")

    def _reagrupar(self, rodada: int) -> list[str]:
        mudancas = []
        for s in SINAIS:
            atual = self.tamanho[s]
            if atual is None or self.rodadas_sem_bloqueio[s] < self.sc["rodadas_para_reagrupar"]:
                continue
            lembrado = self.bloqueio_lembrado[s]
            if lembrado and rodada - lembrado[1] > self.sc["memoria_de_bloqueio"]:
                self.bloqueio_lembrado[s] = lembrado = None
            alvo = atual * 2 if lembrado is None else min(atual * 2, lembrado[0] - 1)
            if alvo > atual:
                self.tamanho[s] = alvo
                self.rodadas_sem_bloqueio[s] = 0
                mudancas.append(
                    f"{s}: {self.sc['rodadas_para_reagrupar']} rodadas sem bloqueio, testa {alvo} contas por {s} (antes {atual})"
                )
        return mudancas

    def _estrategia_com(self, n: int) -> Estrategia:
        return Estrategia(n, min(self.tamanho["cartao"] or n, n), min(self.tamanho["dispositivo"] or n, n))

    def _maior_estrategia_no_orcamento(self) -> Estrategia | None:
        for n in range(self.sc["max_contas"], 1, -1):
            estrategia = self._estrategia_com(n)
            if custo_estrategia(estrategia, self.cfg) <= self.orcamento:
                return estrategia
        return None

    # ---------------------------------------------------------- observação
    def observar(self, rodada: int, estrategia: Estrategia, obs: ObservacaoScalper) -> Decisao:
        bloqueadas = {s: sum(d.motivo_bloqueio == s for d in obs.desfechos) for s in SINAIS}
        livres = [d for d in obs.desfechos if d.status != "bloqueado"]
        if livres:
            self.taxa_sucesso = sum(d.status == "comprou" for d in livres) / len(livres)
        ingressos = sum(d.ingressos for d in obs.desfechos)
        self.lucro_anterior = ingressos * self.sc["agio_por_ingresso"] - custo_estrategia(estrategia, self.cfg)
        self.orcamento = self.sc["orcamento"] + self.sc["fracao_reinvestida"] * max(0.0, self.lucro_anterior)

        partes, regras = [], []
        for s in SINAIS:
            g = estrategia.grupo(s)
            if bloqueadas[s]:
                if not self.sc["adaptativo"]:
                    partes.append(f"{bloqueadas[s]} contas bloqueadas por {s}, mas o scalper não adapta")
                    regras.append("nao_adapta")
                    continue
                ok = self.ultimo_ok[s]
                novo = ok if ok is not None and ok < g else 1
                if ok is not None and ok >= g:
                    self.ultimo_ok[s] = None  # a plataforma endureceu: o que passava não passa mais
                self.tamanho[s] = novo
                self.bloqueio_lembrado[s] = (g, rodada)
                self.rodadas_sem_bloqueio[s] = 0
                regra = f"isolar_{s}" if novo == 1 else f"voltar_ao_ultimo_ok_{s}"
                regras.append(regra)
                partes.append(f"{bloqueadas[s]} contas bloqueadas por {s} com {g} por {s}: passa a usar {novo}")
            elif livres:
                self.ultimo_ok[s] = g
                self.rodadas_sem_bloqueio[s] += 1

        if not regras:
            regras.append("manter")
            partes.append(f"nenhum bloqueio; taxa de sucesso {self.taxa_sucesso:.2f}")
        self.ultima_adaptacao = Decisao("+".join(regras), "; ".join(partes))
        return self.ultima_adaptacao
