"""Tipos compartilhados entre ambiente e agentes (responsável: Felipe).

Separam o que cada participante pode ver: a plataforma recebe `PedidoVisivel`
(sem a origem da conta) e o scalper recebe só os desfechos das próprias contas.
"""
from __future__ import annotations

from dataclasses import dataclass

SINAIS = ("cartao", "dispositivo")
MODOS = ("bloquear", "reter")


@dataclass(frozen=True)
class Conta:
    """Conta completa, conhecida só pelo ambiente. `origem` é a verdade oculta."""

    id: str
    cpf: str
    cartao: str
    dispositivo: str
    origem: str  # "legitimo" ou "scalper"


@dataclass(frozen=True)
class PedidoVisivel:
    """O que a plataforma enxerga de cada conta na fila."""

    conta_id: str
    cartao: str
    dispositivo: str


@dataclass(frozen=True)
class Estrategia:
    """Ação do scalper em uma abertura de venda.

    `contas_por_cartao` e `contas_por_dispositivo` são quantas contas dividem o
    mesmo cartão/dispositivo. Agrupar é barato; isolar (1) é caro.
    """

    contas: int
    contas_por_cartao: int
    contas_por_dispositivo: int

    @property
    def acao_matriz(self) -> str:
        """Ação equivalente na matriz 2×2 do Trabalho 1 (§3.2)."""
        return "A1" if self.contas == 1 else "A2"

    def grupo(self, sinal: str) -> int:
        return self.contas_por_cartao if sinal == "cartao" else self.contas_por_dispositivo


@dataclass(frozen=True)
class Desfecho:
    conta_id: str
    origem: str
    status: str  # "comprou", "bloqueado" ou "esgotado"
    ingressos: int
    motivo_bloqueio: str | None


@dataclass(frozen=True)
class ObservacaoScalper:
    """Resposta visível ao scalper: o desfecho de cada conta dele, com a mensagem de bloqueio."""

    desfechos: tuple[Desfecho, ...]


@dataclass(frozen=True)
class ObservacaoPlataforma:
    """Sinais que a plataforma recebe depois da venda (não vê quem é scalper)."""

    revenda_observada: int
    contestacoes: dict[str, int]
    bloqueios_por_sinal: dict[str, int]


@dataclass(frozen=True)
class Decisao:
    """Registro de uma decisão: qual regra explícita disparou e por quê."""

    regra: str
    motivo: str
