"""Quebra o código de propósito e confirma que a suíte detecta cada quebra.

Uso: python verificar_mutacoes.py

Cada mutação troca um trecho de uma regra por uma versão errada, roda o pytest
e restaura o arquivo original (mesmo se algo der errado). Uma mutação que
"sobrevive" (suíte continua verde) indica teste fraco ou falso positivo.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent

MUTACOES = [
    ("simulador/plataforma.py", "if len(ids) >= self.limiares[sinal]:", "if len(ids) > self.limiares[sinal]:",
     "plataforma: limiar de detecção deslocado em 1"),
    ("simulador/plataforma.py", "self.pisos[sinal] = max(self.pisos[sinal], anterior + 1)", "pass",
     "plataforma: afrouxar não cria piso"),
    ("simulador/plataforma.py", "if obs.revenda_observada > self.cfg[\"revenda_alvo\"]:", "if False:",
     "plataforma: nunca endurece"),
    ("simulador/plataforma.py", "self.rodadas_ociosas[sinal] + 1 if ocioso else 0", "0",
     "plataforma: nunca relaxa sinal ocioso"),
    ("simulador/scalper.py", "novo = ok if ok is not None and ok < g else 1", "novo = g",
     "scalper: não muda o agrupamento após bloqueio"),
    ("simulador/scalper.py", "if receita <= custo_medio:", "if False:",
     "scalper: nunca recua com margem negativa"),
    ("simulador/scalper.py", "alvo = atual * 2 if lembrado is None else min(atual * 2, lembrado[0] - 1)",
     "alvo = atual * 2", "scalper: ignora a memória de bloqueio"),
    ("simulador/scalper.py", "if custo_estrategia(estrategia, self.cfg) <= self.orcamento:",
     "if custo_estrategia(estrategia, self.cfg) <= self.sc[\"orcamento\"]:",
     "scalper: não reinveste o lucro"),
    ("simulador/scalper.py", "max(0.0, self.lucro_anterior)", "self.lucro_anterior",
     "scalper: prejuízo reduz o orçamento abaixo do base"),
    ("simulador/scalper.py", "self.sc[\"fracao_reinvestida\"] * max(0.0, self.lucro_anterior)",
     "max(0.0, self.lucro_anterior)", "scalper: ignora a fração reinvestida"),
    ("simulador/ambiente.py", "if conta.id in bloqueios and (modo == \"bloquear\" or conta.origem == \"scalper\"):",
     "if False:",
     "ambiente: ignora os bloqueios da plataforma"),
    ("simulador/ambiente.py", "if d.origem == \"legitimo\":\n                contestacoes",
     "if True:\n                contestacoes", "ambiente: scalper também contesta"),
    ("simulador/ambiente.py", "random.Random(f\"{cfg['simulacao']['semente']}-{rodada}-fila\").shuffle(fila)",
     "random.Random(f\"{cfg['simulacao']['semente']}-fila\").shuffle(fila)",
     "ambiente: ordem da fila não depende da rodada"),
    ("simulador/ambiente.py",
     "adiantadas = [c for c in fila if c.origem == \"scalper\" and rng.random() < vantagem]",
     "adiantadas = []", "ambiente: vantagem de fila ignorada"),
    ("simulador/ambiente.py", "if conta.id in bloqueios and (modo == \"bloquear\" or conta.origem == \"scalper\"):",
     "if conta.id in bloqueios:", "ambiente: modo reter barra o legítimo como no bloquear"),
    ("simulador/ambiente.py", "if d.motivo_bloqueio:", "if d.status == \"bloqueado\":",
     "ambiente: legítimo retido e liberado não conta como sinalizado"),
    ("simulador/rodadas.py", "res[\"ingressos_legitimos\"] - custo_defesa - custo_revisao",
     "res[\"ingressos_legitimos\"] - custo_defesa", "rodadas: custo de revisão fora da utilidade"),
]


def rodar_pytest() -> tuple[bool, str]:
    proc = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
                          cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", errors="replace")
    resumo = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else proc.stderr.strip()
    return proc.returncode == 0, resumo


def main() -> int:
    sobreviventes = 0
    for arquivo, original, mutante, descricao in MUTACOES:
        caminho = RAIZ / arquivo
        texto = caminho.read_text(encoding="utf-8")
        if texto.count(original) != 1:
            print(f"[ERRO] trecho não encontrado exatamente 1 vez em {arquivo}: {original!r}")
            return 2
        try:
            caminho.write_text(texto.replace(original, mutante), encoding="utf-8")
            passou, resumo = rodar_pytest()
        finally:
            caminho.write_text(texto, encoding="utf-8")
        estado = "SOBREVIVEU (teste fraco!)" if passou else "detectada"
        sobreviventes += passou
        print(f"[{estado}] {descricao}: {resumo}")
    passou, resumo = rodar_pytest()
    print(f"Código original restaurado: {resumo}")
    return 1 if sobreviventes or not passou else 0


if __name__ == "__main__":
    sys.exit(main())
