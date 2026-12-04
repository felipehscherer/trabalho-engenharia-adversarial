"""Agente plataforma, o defensor (responsável: Eduardo).

Objetivo: distribuir o estoque a compradores legítimos com pouco custo e pouco
atrito. Ações: ligar/desligar sinais de vínculo entre contas e ajustar o
limiar (quantas contas no mesmo cartão/dispositivo disparam o bloqueio).

Regras de adaptação, avaliadas nesta ordem após cada rodada:
1. contestações > máximo  -> AFROUXAR o sinal mais contestado (+1 no limiar)
   e criar um piso: a plataforma não volta a esse limiar.
2. revenda > alvo         -> ENDURECER: liga o próximo sinal; se todos ligados,
   baixa o maior limiar acima do piso; se não houver, SEM_ALAVANCA.
3. sinal sem bloquear ninguém por N rodadas -> RELAXAR (desliga, poupa custo).
4. caso contrário         -> MANTER.

Modo (o que acontece com a conta sinalizada):
- "bloquear": barrada na fila; o legítimo barrado contesta (regra 1).
- "reter": compra retida para revisão (T1 §3.3, rodada 3). O scalper é
  cancelado e o legítimo é liberado, sem contestação, mas cada revisão custa
  `custo_revisao` na utilidade. Sem contestação, a regra 1 não dispara.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any

from simulador.modelos import Decisao, ObservacaoPlataforma, PedidoVisivel


class Plataforma:
    def __init__(self, cfg: dict[str, Any]):
        self.cfg = cfg["plataforma"]
        self.modo: str = self.cfg["modo"]
        self.limiares: dict[str, int] = {}
        self.pisos = {s: self.cfg["limiar_minimo"] for s in self.cfg["ordem_dos_sinais"]}
        self.rodadas_ociosas = {s: 0 for s in self.cfg["ordem_dos_sinais"]}

    @property
    def postura(self) -> str:
        """Postura equivalente na matriz 2×2 do Trabalho 1: B1 básico, B2 reforçado."""
        return "B2" if self.limiares else "B1"

    def detectar(self, pedidos: list[PedidoVisivel]) -> dict[str, str]:
        """Devolve {conta_id: sinal} das contas em grupos com tamanho >= limiar."""
        bloqueios: dict[str, str] = {}
        for sinal in self.cfg["ordem_dos_sinais"]:
            if sinal not in self.limiares:
                continue
            grupos: dict[str, list[str]] = defaultdict(list)
            for p in pedidos:
                grupos[getattr(p, sinal)].append(p.conta_id)
            for ids in grupos.values():
                if len(ids) >= self.limiares[sinal]:
                    for conta_id in ids:
                        bloqueios.setdefault(conta_id, sinal)
        return bloqueios

    def adaptar(self, obs: ObservacaoPlataforma) -> Decisao:
        if not self.cfg["adaptativa"]:
            return Decisao("fixa", "plataforma configurada para não adaptar (contrafactual)")

        for sinal in self.limiares:
            ocioso = obs.bloqueios_por_sinal.get(sinal, 0) == 0
            self.rodadas_ociosas[sinal] = self.rodadas_ociosas[sinal] + 1 if ocioso else 0

        mais_contestado = max(self.limiares, key=lambda s: obs.contestacoes.get(s, 0), default=None)
        if mais_contestado and obs.contestacoes[mais_contestado] > self.cfg["max_contestacoes"]:
            return self._afrouxar(mais_contestado, obs.contestacoes[mais_contestado])

        if obs.revenda_observada > self.cfg["revenda_alvo"]:
            return self._endurecer(obs.revenda_observada)

        ociosos = [s for s in self.limiares if self.rodadas_ociosas[s] >= self.cfg["rodadas_ociosas_para_relaxar"]]
        if ociosos:
            sinal = ociosos[-1]
            del self.limiares[sinal]
            return Decisao(
                "relaxar",
                f"sinal {sinal} não bloqueou ninguém por {self.rodadas_ociosas[sinal]} rodadas "
                f"e a revenda ({obs.revenda_observada}) está no alvo: desliga para poupar custo",
            )
        return Decisao(
            "manter",
            f"revenda {obs.revenda_observada} <= alvo {self.cfg['revenda_alvo']} e contestações dentro do aceitável",
        )

    def _afrouxar(self, sinal: str, contestacoes: int) -> Decisao:
        anterior = self.limiares[sinal]
        self.limiares[sinal] = anterior + 1
        self.pisos[sinal] = max(self.pisos[sinal], anterior + 1)
        return Decisao(
            "afrouxar",
            f"{contestacoes} contestações por bloqueio de {sinal} (> {self.cfg['max_contestacoes']}): "
            f"limiar {anterior} -> {anterior + 1}, que passa a ser o piso",
        )

    def _endurecer(self, revenda: int) -> Decisao:
        causa = f"revenda observada {revenda} > alvo {self.cfg['revenda_alvo']}"
        for sinal in self.cfg["ordem_dos_sinais"]:
            if sinal not in self.limiares:
                limiar = max(self.cfg["limiar_inicial"], self.pisos[sinal])
                self.limiares[sinal] = limiar
                self.rodadas_ociosas[sinal] = 0
                return Decisao("endurecer", f"{causa}: liga o sinal {sinal} com limiar {limiar}")
        candidatos = [s for s in self.cfg["ordem_dos_sinais"] if self.limiares[s] > self.pisos[s]]
        if not candidatos:
            return Decisao("sem_alavanca", f"{causa}, mas todos os sinais já estão no piso tolerável")
        sinal = max(candidatos, key=lambda s: self.limiares[s])  # empate: primeiro na ordem
        self.limiares[sinal] -= 1
        return Decisao("endurecer", f"{causa}: limiar de {sinal} {self.limiares[sinal] + 1} -> {self.limiares[sinal]}")
