# Checklist de tarefas — Trabalho 2

Documento vivo. **Quem concluir uma tarefa marca `[x]` no mesmo commit/PR que a
entrega.** Dúvidas sobre o modelo: ler `README.md` (seções 4–5) e
`resultados/relatorio.md`.

## Estado atual

- [x] Interação escolhida (ameaça A1 do T1) e simplificações aprovadas
- [x] `CLAUDE.md` na raiz (regras de teste — leitura obrigatória)
- [x] Base do simulador: ambiente, scalper, plataforma, rodadas, relatório, sensibilidade
- [x] 83 testes passando; 17/17 mutações detectadas (`verificar_mutacoes.py`)
- [x] Evidências geradas em `resultados/` e análise no `README.md` (seções 8–10)
- [x] Contribuição individual de cada integrante (abaixo)
- [ ] Revisão cruzada (abaixo)
- [ ] Fechamento e entrega (abaixo)
- [x] **Prazo de entrega:** 05/12/2026

> A base foi commitada pelo Felipe com apoio de IA (ver declaração no README).
> A nota é individual e olha o histórico do repositório: **cada integrante
> precisa de commits próprios**, com código e testes da própria parte.

## Como trabalhar (vale para todos)

1. `git fetch && git switch trabalho-2 && git pull`
2. Crie sua branch: `git switch -c <seu-nome>/<tarefa>`
3. **Teste primeiro:** escreva o teste, rode `python -m pytest` e veja falhar.
4. Implemente até passar. Valores novos vão para `config.toml`, com comentário
   explicando o motivo (o teste `test_todo_parametro_tem_comentario...` cobra).
5. Rode `python -m pytest` e `python verificar_mutacoes.py`; se criou regra
   nova, acrescente uma mutação dela no script.
6. Regere as evidências: `python -m simulador --sensibilidade`. Se os números
   mudarem, atualize as tabelas das seções 8 e 9 do `README.md`.
7. Abra PR para `trabalho-2`, **colando a saída do pytest** na descrição, e
   peça revisão ao colega indicado abaixo.

---

## Felipe — ambiente e configuração

Dono de: `modelos.py`, `config.py`, `ambiente.py`, `config.toml`.

- [x] **Vantagem de fila da automação.** *(feita pelo Eduardo, combinado com o Felipe)* Novo parâmetro `venda.vantagem_fila_scalper`
      (0 = sem vantagem; 1 = contas do scalper sempre na frente). Hoje a fila é
      sorteada sem considerar bots (ameaça A2 do T1 fica fora; isto é só o efeito
      na ordem).
  - Testes: com 1.0, todas as contas do scalper aparecem antes das legítimas;
    com 0.0, a ordem é igual à atual (mesma semente).
  - Acrescentar um cenário em `[[cenario]]` e comentar o efeito no README §9.
- [x] Atualizar a seção 2 do README se a mudança afetar o escopo.
- [ ] Revisar o PR do **Lucas**.
- [ ] Fala no vídeo: escopo, ligação com o T1 e o ambiente (rodadas 1–2 da tabela §8).

## Rafael — agente scalper

Dono de: `scalper.py` (e coautor de `sensibilidade.py`).

- [x] **Orçamento que acompanha o lucro.** Parâmetro `scalper.fracao_reinvestida`
      (0 = comportamento atual). Orçamento da rodada = `orcamento` + fração do
      lucro da rodada anterior (nunca abaixo de `orcamento`).
  - Testes: após lucro de 6000 com fração 0.5, o número de contas sobe para o
    valor calculado à mão; com 0, nada muda.
  - Verificar se o cenário "ágio alto" deixa de ser igual à base (era uma
    limitação no README §10 — atualizar o texto).
- [x] Revisar o PR do **Eduardo**.
- [ ] Fala no vídeo: regras do scalper e adaptação (rodadas 3–5 da tabela §8).

## Eduardo — agente plataforma

Dono de: `plataforma.py` (e coautor de `sensibilidade.py`).

- [x] **Modo "reter para revisão"** (T1 §3.3, rodada 3). Parâmetro
      `plataforma.modo` = `"bloquear"` (atual) ou `"reter"`. No modo reter, as
      compras suspeitas ficam retidas: as do scalper são canceladas e as de
      legítimos liberadas após revisão, sem contestação, mas com custo
      `custo_revisao` por conta na utilidade.
  - Testes: no modo reter, legítimo sinalizado termina com ingresso e não gera
    contestação; conta do scalper termina sem ingresso; o custo entra na utilidade.
  - Comparar os dois modos num cenário e comentar no README §9–10.
- [x] Revisar o PR do **Rafael**. *(revisão do trabalho todo em 05/12)*
- [x] Fala no vídeo: regras da plataforma, falsos positivos e risco residual
      (rodadas 8–12 da tabela §8).

## Lucas — rodadas, evidências e relatório

Dono de: `rodadas.py`, `relatorio.py`, `__main__.py`.

- [x] **Gráfico da evolução.** Gerar `resultados/evolucao.svg` com ingressos do
      scalper, legítimos sem ingresso e falsos positivos por rodada. Preferir SVG
      escrito à mão (sem dependência); se usar matplotlib, criar
      `requirements.txt` e atualizar o README §3.
  - Testes: o arquivo é criado pela CLI e tem um ponto por rodada para cada série.
  - Incluir o gráfico no README §8.
- [ ] Revisar o PR do **Felipe**.
- [ ] Fala no vídeo: demonstração ao vivo (`python -m simulador`), leitura da
      cadeia causal e o contrafactual (rodadas 6–7 da tabela §8 e cenário
      "plataforma fixa").

---

## Todos

- [ ] Ler `CLAUDE.md`, rodar `python -m pytest` na própria máquina e ver passar.
- [ ] Conseguir explicar o ciclo inteiro: decidir → venda → observação → adaptação,
      e responder à pergunta central com um exemplo da tabela §8.
- [x] Preencher sua linha em "Contribuições individuais" (README §12) depois do merge.
- [x] Confirmar a declaração de uso de IA (README §13) e acrescentar outros usos.

## Fechamento e entrega

- [x] Todos os PRs integrados em `trabalho-2`; suíte verde e `verificar_mutacoes.py` sem sobreviventes.
- [x] `resultados/` regerado e tabelas do README §8–9 batendo com ele.
- [x] Decidir se `trabalho-2` vira PR para `main` ou se a entrega aponta a branch. *(a `main` foi avançada até a `trabalho-2`)*
- [x] Roteiro do vídeo: abertura (escopo) → ambiente → scalper → plataforma →
      demonstração + contrafactual → análise e limitações. Fala equilibrada.
- [ ] Gravar, publicar e conferir o acesso ao vídeo.
- [ ] Submeter o link do repositório e do vídeo no site da atividade.
