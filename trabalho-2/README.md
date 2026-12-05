# Trabalho 2 — Sistema adversarial com agentes

**Interação implementada:** concentração de ingressos por identidades múltiplas
(scalper) × limite por CPF com detecção de vínculos entre contas (plataforma).

**Grupo 6:** Eduardo dos Santos Paim, Felipe H. Scherer, Rafael da Silva Moral e
Lucas Correa Rodrigues.

> Protótipo de simulação com contas, CPFs, cartões e dispositivos **sintéticos**.
> Nenhum sistema real é acessado e nenhum dado real é usado. Os valores
> numéricos são **hipóteses de modelagem** (ver [Hipóteses](#7-hipóteses-do-modelo)).

---

## 1. Pergunta central

> *Como as decisões de um agente influenciam o comportamento do adversário nas
> rodadas seguintes?*

Resposta curta, a partir das evidências em [`resultados/`](resultados/):

- Quando bloqueia, a plataforma **revela ao scalper qual sinal o pegou**
  (mensagem "cartão vinculado a outras contas"). O scalper então isola
  exatamente esse sinal na rodada seguinte, pagando mais por conta e reduzindo
  a escala (48 → 21 → 16 contas).
- O scalper, ao contornar a defesa, faz a **revenda reaparecer**. É esse sinal
  que leva a plataforma a ligar um sinal novo ou a apertar o limiar.
- Quando a plataforma aperta demais, **bloqueia famílias legítimas**. As
  contestações a fazem recuar e criar um piso, e esse piso vira o espaço onde o
  scalper passa a operar (risco residual).
- **Contrafactual:** com a plataforma congelada em B1, o scalper nunca
  diversifica e leva 545 ingressos em 12 rodadas, contra 236 na execução com
  adaptação. Com o scalper congelado, ele não leva mais nada a partir da rodada 3. O
  comportamento de cada lado depende do outro.

## 2. Escopo e coerência com o Trabalho 1

| Trabalho 1 | Como aparece aqui |
|---|---|
| Ameaça prioritária **A1** (identidades múltiplas, risco 9, §3.4) | É a única interação implementada |
| Pressuposto 1: "1 CPF = 1 pessoa" (§3.1) | O scalper usa vários CPFs sintéticos; o limite por CPF sozinho não o detém |
| Matriz 2×2 (§3.2): A1/A2 × B1/B2 | Cada rodada registra a célula: A1 = 1 conta, A2 = várias; B1 = só CPF, B2 = algum sinal ligado |
| Rodadas 1–3 do modelo dinâmico (§3.3) | A sonda (R1), o ataque contra B1 (R2) e a reação (R3) **surgem das regras**, sem roteiro |
| Resposta à A1: sinais de conta, pagamento e dispositivo, com tratamento de falsos positivos (§3.4) | A plataforma usa vínculo por cartão e por dispositivo; as contestações de legítimos são o sinal de falso positivo |
| Pressuposto 3: o ganho supera o custo (§3.1) | Lucro = ingressos × ágio − custos; com ágio baixo o scalper recua |

**Simplificações decididas com o grupo:**
1. A plataforma se adapta **só entre rodadas**. No T1, rodada 2, ela reage no
   meio da venda.
2. As regras são **explícitas (se–então)**, sem aprendizado por reforço.

**Da ameaça A2 (automação na fila), só entra o efeito na ordem da fila:** o
parâmetro `venda.vantagem_fila_scalper` faz contas do scalper furarem a fila,
como bots fariam. Na execução base ele é 0 e aparece só como cenário (seção 9).

**Fora do escopo:** a mecânica da automação e o rate limit (resto da A2), CAPTCHA e sinais
comportamentais (A3), reserva com expiração (E4), pagamento, mercado secundário
dinâmico (o ágio é constante) e qualquer técnica real de ataque.

## 3. Como executar

Requer Python 3.11+ e `pytest` (nenhuma outra dependência).

```bash
cd trabalho-2
python -m pytest                       # 83 testes
python -m simulador                    # 12 rodadas com config.toml -> resultados/
python -m simulador --sensibilidade    # também gera resultados/sensibilidade.md
python -m simulador --rodadas 3        # mínimo do enunciado
python -m simulador --config outro.toml
python verificar_mutacoes.py           # quebra o código de propósito e confere que os testes falham
```

## 4. Arquitetura

```mermaid
flowchart LR
    CFG[config.toml<br/>hipóteses] --> ORQ
    subgraph ORQ[rodadas.py — orquestrador]
        direction TB
        D[1. decidir<br/>simultâneo] --> V[2. venda<br/>ambiente.py] --> O[3. observações<br/>assimétricas] --> A[4. adaptar]
        A -.próxima rodada.-> D
    end
    S[scalper.py<br/>adversário] <--> ORQ
    P[plataforma.py<br/>defensor] <--> ORQ
    ORQ --> EV[resultados/<br/>rodadas.jsonl<br/>relatorio.md<br/>evolucao.svg]
    ORQ --> SEN[sensibilidade.py<br/>cenários]
```

| Módulo | Papel | Responsável |
|---|---|---|
| [`simulador/modelos.py`](simulador/modelos.py) | Tipos compartilhados; separa o que cada agente pode ver | Felipe |
| [`simulador/config.py`](simulador/config.py) | Lê e valida `config.toml`; aplica as alterações dos cenários | Felipe |
| [`simulador/ambiente.py`](simulador/ambiente.py) | Contas, fila, estoque, limite por CPF e observações | Felipe |
| [`simulador/scalper.py`](simulador/scalper.py) | Agente adversário | Rafael |
| [`simulador/plataforma.py`](simulador/plataforma.py) | Agente defensor | Eduardo |
| [`simulador/rodadas.py`](simulador/rodadas.py) | Ciclo ação → resposta → observação → adaptação e evidências | Lucas |
| [`simulador/relatorio.py`](simulador/relatorio.py) | Tabela e cadeia causal legíveis | Lucas |
| [`simulador/evolucao.py`](simulador/evolucao.py) | Gráfico das três métricas por rodada | Lucas |
| [`simulador/sensibilidade.py`](simulador/sensibilidade.py) | Executa e resume os cenários | Rafael e Eduardo |

**Assimetria de informação:**
- A plataforma recebe `PedidoVisivel` (id, cartão, dispositivo), **sem** saber
  quem é scalper.
- O scalper recebe só o desfecho das próprias contas, com a mensagem de
  bloqueio.
- Só o ambiente conhece a origem real de cada conta, que é usada nas métricas.

## 5. Agentes

### Scalper (adversário)

| | |
|---|---|
| **Objetivo** | Maximizar o lucro = ingressos × ágio − (contas × custo_conta + cartões × custo_cartao + dispositivos × custo_dispositivo) |
| **Ações** | Número de contas; quantas contas dividem o mesmo cartão; quantas dividem o mesmo dispositivo |
| **Observa** | Para cada conta própria: comprou, esgotado ou bloqueado, e por qual sinal |
| **Crenças** | Tamanho de grupo permitido por sinal; último tamanho que passou; último tamanho bloqueado (com memória de 4 rodadas); taxa de sucesso |

Regras de decisão:
1. **Rodada 1 → `sondar`:** compra comum para observar as defesas.
2. **Contas bloqueadas pelo sinal *s* → volta ao último tamanho que passou em
   *s*.** Se não houver um menor, **isola *s*** (1 conta por cartão ou por
   dispositivo).
3. **N rodadas sem bloqueio em *s* → `reagrupar`:** dobra o grupo para
   economizar, sem chegar ao tamanho bloqueado que ainda lembra.
4. **Escolha das contas:** usa o maior número que cabe no orçamento da rodada
   (base + `fracao_reinvestida` × lucro da rodada anterior; prejuízo não reduz o
   base). Se a receita
   esperada por conta (limite × ágio × taxa de sucesso) for ≤ custo por conta →
   **`recuar`** para compra comum (A1).

### Plataforma (defensora)

| | |
|---|---|
| **Objetivo** | Entregar o estoque a legítimos com pouco custo de defesa e poucos falsos positivos (utilidade = ingressos legítimos − custo dos sinais − custo das revisões − penalidade × falsos positivos) |
| **Ações** | Ligar ou desligar os sinais `cartao` e `dispositivo`; ajustar o limiar *k* (grupos com ≥ *k* contas no mesmo atributo são sinalizados). O `modo` define o que acontece com a conta sinalizada: `bloquear` (barrada na fila) ou `reter` (compra retida para revisão) |
| **Observa** | Ingressos vistos na revenda (amostra de 60%); contestações de bloqueados legítimos, por sinal; quantos bloqueios cada sinal fez |

Regras de decisão, aplicadas nesta ordem após cada rodada:
1. **Contestações > 5 → `afrouxar`:** +1 no limiar do sinal mais contestado, e
   esse valor vira piso.
2. **Revenda > 10 → `endurecer`:** liga o próximo sinal; se todos estiverem
   ligados, baixa o maior limiar acima do piso. Se não houver nenhum →
   **`sem_alavanca`**.
3. **Sinal sem bloquear ninguém por 2 rodadas → `relaxar`:** desliga o sinal
   para poupar custo (jogo de inspeção, T1 §3.2).
4. Senão → **`manter`**.

**Modo "reter para revisão"** (T1 §3.3, rodada 3): em vez de barrar a conta
sinalizada, a plataforma retém a compra e a revisa. A do scalper é cancelada
(ele vê o mesmo desfecho e o mesmo sinal que veria num bloqueio); a do legítimo
é liberada, sem contestação. Cada compra revisada custa `custo_revisao` na
utilidade. Sem contestações, a regra 1 nunca dispara nesse modo.

### Ambiente

Gera 90 compradores legítimos, dos quais 20% em duplas que dividem cartão e
dispositivo, além das contas do scalper conforme a estratégia. A fila é
sorteada com a semente da rodada; o estoque é de 100 ingressos e o limite é de 2
por CPF. Cada legítimo quer 1 ingresso; cada conta do scalper quer o limite.
Com `vantagem_fila_scalper` > 0, cada conta do scalper fura a fila com essa
probabilidade (sorteio com semente própria); com 0, a fila é só o sorteio.

## 6. Evidências registradas

| Arquivo | Conteúdo |
|---|---|
| [`resultados/rodadas.jsonl`](resultados/rodadas.jsonl) | Uma linha JSON por rodada: célula da matriz; estratégia, regra e motivo de cada agente; resultado; observação de cada lado; adaptação para a rodada seguinte; métricas |
| [`resultados/relatorio.md`](resultados/relatorio.md) | Tabela por rodada e **cadeia causal** (o que cada lado fez, viu e mudou) |
| [`resultados/evolucao.svg`](resultados/evolucao.svg) | Ingressos do scalper, legítimos sem ingresso e falsos positivos em cada rodada |
| [`resultados/sensibilidade.md`](resultados/sensibilidade.md) | Treze cenários, incluindo a base |

## 7. Hipóteses do modelo

**Nenhum destes valores é dado real.** São suposições escolhidas para que a
disputa fique legível em poucas rodadas e nenhum lado vença sempre desde o
início. Todos ficam em [`config.toml`](config.toml), com o motivo comentado ao
lado. Um teste falha se algum valor ficar sem comentário.

| Parâmetro | Valor | Motivo |
|---|---:|---|
| `simulacao.rodadas` | 12 | O mínimo é 3; 12 permite ver mais de um ciclo de ataque, defesa e contra-adaptação |
| `simulacao.semente` | 42 | Reprodutibilidade |
| `venda.estoque` | 100 | Lotação pequena para a tabela caber numa tela |
| `venda.limite_por_cpf` | 2 | Limite por CPF do T1 §3.1 |
| `venda.compradores_legitimos` | 90 | Menor que o estoque: sem scalper todos compram, então cada legítimo sem ingresso é efeito do conflito |
| `venda.fracao_em_familia` | 0,2 | Duplas legítimas que dividem cartão e dispositivo; são a fonte de falso positivo |
| `venda.prob_revenda_detectada` | 0,6 | A plataforma não monitora toda revenda (T1 §3.1) |
| `venda.vantagem_fila_scalper` | 0 | Sem vantagem na base; 1 (bots sempre na frente) é comparado como cenário |
| `scalper.agio_por_ingresso` | 150 | Alto o bastante para compensar a automação (pressuposto 3) |
| `scalper.custo_conta` | 30 | Aluguel de CPF/conta de terceiro por abertura |
| `scalper.custo_cartao` | 40 | O recurso mais caro de diversificar, por isso o scalper começa compartilhando |
| `scalper.custo_dispositivo` | 20 | Dispositivo/proxy, mais barato que cartão |
| `scalper.orcamento` | 1500 | Limita a escala: diversificar reduz o número de contas |
| `scalper.fracao_reinvestida` | 0 | Parte do lucro da rodada anterior somada ao orçamento; 0 mantém o orçamento fixo, 0,5 é comparado nos cenários |
| `scalper.max_contas` | 60 | Teto de CPFs de terceiros disponíveis |
| `scalper.contas_iniciais` | 1 | Rodada 1 como sonda (T1 §3.3) |
| `scalper.rodadas_para_reagrupar` | 2 | Paciência antes de tentar economizar |
| `scalper.memoria_de_bloqueio` | 4 | Memória limitada: permite perceber quando a plataforma relaxa |
| `plataforma.limiar_inicial` | 3 | Deixa passar duplas legítimas |
| `plataforma.limiar_minimo` | 2 | Grupo de 1 conta não é vínculo |
| `plataforma.revenda_alvo` | 10 | ~10% do estoque: tolerância para revenda ocasional |
| `plataforma.max_contestacoes` | 5 | Poucos falsos positivos aceitos antes de recuar |
| `plataforma.rodadas_ociosas_para_relaxar` | 2 | Não pagar por defesa que não está sendo usada |
| `plataforma.custo_por_sinal` | 5 | Custo, só para a métrica de utilidade |
| `plataforma.penalidade_falso_positivo` | 2 | Peso de cada legítimo bloqueado, só para a métrica de utilidade |
| `plataforma.modo` | `bloquear` | Comportamento do T1 §3.4; `reter` é comparado como cenário |
| `plataforma.custo_revisao` | 1 | Metade da penalidade por falso positivo: o legítimo recebe o ingresso, mas a análise manual não é de graça |

## 8. Resultados da execução base

Saída completa em [`resultados/relatorio.md`](resultados/relatorio.md).

![Ingressos do scalper, legítimos sem ingresso e falsos positivos por rodada](resultados/evolucao.svg)

| Rodada | Célula | Scalper | Plataforma | Ingr. scalper | Legítimos sem ingresso | Falsos positivos | O que aconteceu |
|---:|---|---|---|---:|---:|---:|---|
| 1 | A1/B1 | 1 conta | só CPF | 2 | 0 | 0 | Sonda; nada bloqueado |
| 2 | A2/B1 | 48 contas, 1 cartão | só CPF | 50 | 40 | 0 | Pior célula para a plataforma (3, 0 no T1). Revenda alta → liga cartão ≥ 3 |
| 3 | A2/B2 | 48 contas, 1 cartão | cartão ≥ 3 | 0 | 0 | 0 | Todas bloqueadas "por cartão" → scalper isola cartões |
| 4 | A2/B2 | 21 contas, 1/cartão, 1 dispositivo | cartão ≥ 3 | 36 | 26 | 0 | Contorna; revenda volta → liga dispositivo ≥ 3 |
| 5 | A2/B2 | idem | + dispositivo ≥ 3 | 0 | 0 | 0 | Bloqueado por dispositivo → isola; cartão ocioso é desligado |
| 6–7 | A2/B2 | 16→21 contas, reagrupa cartão | religa cartão e baixa para ≥ 2 | 26, 34 | 16, 24 | 0 | Scalper economiza; plataforma aperta |
| 8 | A2/B2 | 24 contas, 2/cartão | cartão ≥ 2 | 0 | 18 | **18** | Pega o scalper, mas bloqueia 9 famílias → afrouxa, piso 3 |
| 9–10 | A2/B2 | 18 contas, 2/dispositivo | ambos ≥ 3 → dispositivo ≥ 2 | 34, 0 | 24, 18 | 0, **18** | Mesmo ciclo no dispositivo → afrouxa, piso 3 |
| 11–12 | A2/B2 | 16 contas totalmente isoladas | ambos ≥ 3 (no piso) | 26, 28 | 16, 18 | 0 | **Sem alavanca**: risco residual |

**Leitura:**
- Os dois lados mudam ao longo da disputa: o scalper troca de estratégia em 7
  rodadas e a plataforma muda a postura em 8, sempre depois de observar algo do
  outro.
- Nenhum lado vence sempre: o scalper passa de 50 ingressos para 0 e volta a
  ~27.
- A defesa não elimina o abuso, mas o encarece: o custo por conta sobe de 31
  para 90, e a fatia do scalper cai de 50 para ~27 ingressos. A plataforma
  também não consegue apertar mais sem penalizar famílias, o que bate com o
  risco residual descrito no T1 §3.4.

## 9. Análise de sensibilidade

Gerada com `python -m simulador --sensibilidade` (completa em
[`resultados/sensibilidade.md`](resultados/sensibilidade.md)).

| Cenário | Ingressos do scalper por rodada | Total scalper | Legítimos sem ingresso | Falsos positivos |
|---|---|---:|---:|---:|
| base | 2 · 50 · 0 · 36 · 0 · 26 · 34 · 0 · 34 · 0 · 26 · 28 | 236 | 200 | 36 |
| plataforma fixa (contrafactual) | 2 · 50 · 46 · 52 · 54 · 49 · 47 · 51 · 48 · 44 · 50 · 52 | 545 | 433 | 0 |
| scalper fixo (contrafactual) | 2 · 50 · 0 · 0 · 0 · 0 · 0 · 0 · 0 · 0 · 0 · 0 | 52 | 40 | 0 |
| ágio baixo (40) | 2 · 50 · 0 · 2 · 34 · 0 · 0 · 2 · 36 · 2 · 32 · 2 | 162 | 112 | 0 |
| ágio alto (400) | igual à base | 236 | 200 | 36 |
| sem famílias | 2 · 50 · 0 · 36 · 0 · 26 · 34 · 0 · 34 · 30 · 0 · 0 | 212 | 150 | 0 |
| revenda pouco visível (10%) | igual à plataforma fixa | 545 | 433 | 0 |
| cartão barato (5) | 2 · 52 · 0 · 50 · 0 · 43 · 40 · 2 · 48 · 2 · 36 · 46 | 321 | 281 | 36 |
| outra semente (7) | 2 · 49 · 0 · 34 · 0 · 32 · 34 · 0 · 34 · 0 · 28 · 26 | 239 | 203 | 36 |
| reter para revisão | 2 · 50 · 0 · 36 · 0 · 26 · 34 · 0 · 34 · 30 · 0 · 0 | 212 | 150 | 0 |
| reinvestimento (0,5) | 2 · 56 · 0 · 0 · 34 · 0 · 0 · 26 · 50 · 0 · 28 · 0 | 196 | 180 | 36 |
| ágio alto com reinvestimento | 2 · 61 · 0 · 36 · 0 · 0 · 28 · 60 · 0 · 30 · 0 · 28 | 245 | 219 | 36 |
| vantagem de fila (1,0) | 2 · 96 · 0 · 42 · 0 · 32 · 42 · 0 · 36 · 0 · 32 · 32 | 314 | 278 | 36 |

**O que muda com os valores:**
- **Adaptação da plataforma:** sem ela, o scalper leva 2,3× mais ingressos
  (545 contra 236).
- **Adaptação do scalper:** sem ela, ele perde tudo depois da primeira reação.
- **Observabilidade:** se a plataforma só vê 10% da revenda, ela nunca reage. O
  resultado é idêntico ao da plataforma fixa. A defesa depende do que ela
  consegue observar.
- **Custo para legítimos:** sem famílias, apertar o limiar não gera contestação.
  A plataforma chega a ≥ 2 nos dois sinais e zera o scalper nas rodadas 11–12.
  As famílias são o que limita a defesa.
- **Ágio:**
  - Ágio baixo faz o scalper alternar entre recuar (A1) e voltar quando
    reagrupar barateia o ataque. É o ciclo do jogo de inspeção do T1 §3.2.
  - Com orçamento fixo, ágio alto não muda o comportamento, só o lucro.
- **Reinvestimento:** o orçamento passa a crescer depois de uma rodada
  lucrativa, e o ágio alto deixa de ser igual à base (chega ao teto de 60
  contas em várias rodadas). Maior escala não significa ganho maior:
  - Com ágio 150, o scalper leva 196 ingressos contra 236 da base, tem 271
    contas bloqueadas contra 111 e lucra 6150 contra 19290.
  - Com ágio 400, leva 245 contra 236, mas lucra 70160 contra 78290.
  - Nas rodadas barradas, o gasto extra é perdido inteiro. O scalper maximiza o
    número de contas que cabe no orçamento, não o lucro esperado.
- **Custo de diversificar:** com cartão barato, a defesa por cartão perde
  efeito (321 ingressos).
- **Vantagem de fila:** com as contas do scalper sempre na frente, ele leva
  314 ingressos contra 236 (com 0,5, leva 271). Na rodada 2, contra B1, leva
  96 dos 100 ingressos, e 86 legítimos ficam sem ingresso. Mas as decisões dos
  dois agentes são as mesmas da base, rodada a rodada, e ele continua zerado
  nas rodadas 3, 5, 8 e 10. A fila decide **quanto** o scalper leva quando
  passa; a defesa por vínculo decide **se** ele passa.
- **Acaso:** com outra semente, o padrão é o mesmo (239 contra 236). A dinâmica
  vem das regras, não da sorte da fila.
- **Reter em vez de bloquear:** sem falso positivo, não há contestação, e o
  freio que segurava a plataforma some. Na rodada 8 ela chega a cartão ≥ 2,
  retém 9 famílias e as libera, em vez de afrouxar. A partir da rodada 11
  mantém os dois sinais em ≥ 2 e zera o scalper (212 ingressos contra 236;
  150 legítimos sem ingresso contra 200). O custo muda de lugar: são 221
  revisões no total, e a utilidade cai de 723 para 629, porque as mesmas 18
  contas de famílias são revisadas a cada rodada. O atrito sai do comprador e
  vira custo operacional da plataforma.
- **Reter equivale a tirar as famílias:** os cenários "reter para revisão" e
  "sem famílias" dão a mesma série para o scalper (212 ingressos, 150
  legítimos sem ingresso, 0 falsos positivos). Nos dois, não há contestação,
  e a plataforma aperta até zerar o scalper. É a confirmação de que o freio da
  defesa são os falsos positivos em famílias, não a falta de sinais.

## 10. Limitações e melhorias

**Limitações:**
- Os valores são hipóteses, e o resultado quantitativo depende deles (seção 9).
  Servem para comparar cenários, não para prever uma venda real.
- Na base, o orçamento do scalper é fixo (`fracao_reinvestida` = 0). Com
  reinvestimento, só o lucro da rodada anterior conta (não há caixa acumulado),
  `max_contas` passa a limitar a escala e ele gasta todo o extra mesmo quando o
  risco de bloqueio não compensa (seção 9).
- O scalper decide só pela margem da próxima rodada. Ele não considera o lucro
  acumulado, então com ágio baixo volta a atacar mesmo tendo prejuízo total.
- No modo `bloquear`, todo legítimo bloqueado contesta. No modo `reter`, a
  revisão é perfeita: sempre acerta quem é scalper e nunca atrasa o legítimo.
  É o caso mais otimista para a plataforma; na prática a revisão erra e demora.
- No modo `reter`, a plataforma não usa o custo das revisões para decidir. Ela
  continua revisando as mesmas famílias, rodada após rodada, mesmo com a
  utilidade em queda.
- A mensagem de bloqueio revela o sinal exato. Isso é deliberado, para modelar
  o vazamento de informação do T1 §3.4, mas é o cenário mais favorável ao
  scalper.
- Na rodada 5, a plataforma relaxa um sinal que estava ocioso porque o scalper
  já o contornava. A regra "ocioso → desligar" é ingênua e abre brecha.
- A vantagem de fila é só uma probabilidade fixa de furar a fila: a plataforma
  não observa velocidade nem tem rate limit para reagir a ela.
- Ficam fora: a mecânica da automação, rate limit, CAPTCHA, contas envelhecidas
  e fazendas de cliques.

**Melhorias possíveis:**
- No modo `reter`, uma regra que afrouxa quando a revisão de legítimos fica
  cara, ou que guarda quem já foi liberado para não revisá-lo de novo.
- Scalper que escolhe a escala pelo risco de bloqueio, em vez de gastar todo o
  orçamento reinvestido.
- Scalper com sondas parciais (testar um subgrupo antes de arriscar todas as
  contas).
- Sinal de idade da conta.

## 11. Testes

- **83 testes** em [`tests/`](tests/), escritos antes do código, conforme o
  [`CLAUDE.md`](../CLAUDE.md). Eles verificam valores específicos (ex.: 48 → 21
  → 16 contas; IDs exatos bloqueados) e **relações causais** (bloqueio por *s*
  em *t* ⇒ grupo menor em *s* em *t*+1). Não comparam com um roteiro.
- Os testes de integração exigem que a propriedade seja exercitada pelo menos 3
  vezes, para não passarem por vacuidade.
- O teste do gráfico executa a CLI com 3 rodadas e com a análise de
  sensibilidade. Compara cada ponto do SVG com a rodada e a contagem
  correspondentes em `rodadas.jsonl`.
- **Quebra proposital:** `python verificar_mutacoes.py` aplica 17 defeitos nas
  regras dos agentes, do ambiente e das métricas. Os 17 foram detectados (a
  suíte falhou em cada um), e o código original voltou a passar com 83 testes.

## 12. Divisão de tarefas

O que falta fazer, por integrante, está no checklist [`TAREFAS.md`](TAREFAS.md).

| Tarefa | Responsável | Entregável | Testes | Depende de | Critério |
|---|---|---|---|---|---|
| Contratos, configuração e ambiente | Felipe | `modelos.py`, `config.py`, `ambiente.py`, `config.toml` | `test_config.py`, `test_ambiente.py` | — | Escopo (15), Agentes (30) |
| Agente scalper | Rafael | `scalper.py` | `test_scalper.py` | Contratos | Agentes (30), Adaptação (35) |
| Agente plataforma | Eduardo | `plataforma.py` | `test_plataforma.py` | Contratos | Agentes (30), Adaptação (35) |
| Orquestrador, evidências, relatório e CLI | Lucas | `rodadas.py`, `relatorio.py`, `__main__.py` | `test_rodadas.py`, `test_relatorio_e_sensibilidade.py` | Todos acima | Rodadas e adaptação (35) |
| Sensibilidade e análise | Rafael e Eduardo | `sensibilidade.py`, seções 8–10 | `test_relatorio_e_sensibilidade.py` | Orquestrador | Análise (15) |
| Vídeo | Todos | Cada um explica o próprio módulo e narra uma fase da tabela da seção 8 | — | Resultados | Demonstração (15) |

### Contribuições individuais

Cada integrante preenche a própria linha depois que o trabalho entra na branch
`trabalho-2`.

| Integrante | O que fez | Arquivos | Commits |
|---|---|---|---|
| Felipe | Base do simulador: contratos, configuração e ambiente da venda, primeiras versões dos dois agentes, orquestrador, relatório, sensibilidade, verificação por mutação, `CLAUDE.md` e documentação | `modelos.py`, `config.py`, `ambiente.py`, `config.toml`, `CLAUDE.md` e a base dos demais módulos | `f2ad0e6`, `c76eeda`, `b2c27a0`, `efdba19` |
| Rafael | Orçamento do scalper que acompanha o lucro (`fracao_reinvestida`), com testes escritos antes do código, 3 mutações novas, 2 cenários e análise nas seções 9 e 10 | `scalper.py`, `test_scalper.py`, `config.toml`; ajustes em `config.py`, `test_config.py`, `test_relatorio_e_sensibilidade.py` e `verificar_mutacoes.py` | `6b37504` |
| Eduardo | Modo "reter para revisão" da plataforma (T1 §3.3, rodada 3), com testes escritos antes do código, 3 mutações novas, cenário de comparação e análise nas seções 9 e 10. Também fez a vantagem de fila da automação (tarefa do Felipe, combinada com ele), revisou o trabalho todo e corrigiu detalhes do README | `plataforma.py`, `tests/test_modo_reter.py`, `config.toml`; ajustes em `ambiente.py`, `config.py`, `modelos.py`, `rodadas.py` e `verificar_mutacoes.py`; vantagem de fila em `ambiente.py`, `tests/test_ambiente.py` | `acce806`, `a97d382`, `dd798fc`, `1af45f6` |
| Lucas | Gráfico da evolução das rodadas (`resultados/evolucao.svg`), gerado pela CLI, com testes e documentação no README | `evolucao.py`, `tests/test_evolucao.py`; ajuste em `rodadas.py` | `9ea1e24` |

## 13. Declaração de uso de IA

Cada integrante declara abaixo como usou IA generativa na própria parte. Em
todos os casos, as decisões de modelagem (interação escolhida, simplificações e
hipóteses) foram do grupo, a partir da proposta do Trabalho 1, e a verificação
foi feita pela execução da suíte de testes e pela quebra proposital do código
(seção 11). Cada integrante revisou e sabe explicar o próprio módulo e o ciclo
completo.

**Felipe (base do simulador):** a primeira versão do simulador, dos testes e
desta documentação foi produzida com apoio do Claude Code (Anthropic) e
verificada com a suíte de testes e o `verificar_mutacoes.py`.

**Eduardo (modo "reter para revisão"):** os testes, a implementação, o cenário
de comparação e o texto das seções 9 e 10 foram escritos com o Claude Code,
seguindo o `CLAUDE.md`. Os testes foram rodados antes da implementação e
falharam. Dois deles passavam por engano (a mensagem esperada era genérica) e
foram corrigidos até falharem. Depois, a suíte e o `verificar_mutacoes.py`
foram executados, com 3 mutações novas para as regras do modo. A vantagem de
fila seguiu o mesmo processo, também com o Claude Code. A revisão final do
repositório e os slides da apresentação também foram feitos com o Claude Code,
com os números conferidos contra os resultados gerados.

**Rafael (orçamento que acompanha o lucro):** a implementação e o texto das seções
9 e 10 foram feitos com o Claude Code, seguindo o `CLAUDE.md`. A validação foi
concluída com a suíte de testes e o `verificar_mutacoes.py`.

**Lucas (gráfico da evolução):** o gerador SVG, a integração com o registro de
evidências, os testes pela CLI e a documentação do gráfico foram preparados
com apoio do ChatGPT (OpenAI).
