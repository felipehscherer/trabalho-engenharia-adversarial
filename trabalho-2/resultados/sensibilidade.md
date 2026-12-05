# Análise de sensibilidade

Cada linha é a simulação inteira com uma alteração nas hipóteses de `config.toml`. Totais somados em todas as rodadas.

| Cenário | Alteração | Ingressos do scalper por rodada | Total scalper | Legítimos sem ingresso | Falsos positivos | Contas bloqueadas | Rodadas em recuo | Lucro scalper | Postura por rodada (1=B1, 2=B2) |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| base | — | 2 · 50 · 0 · 36 · 0 · 26 · 34 · 0 · 34 · 0 · 26 · 28 | 236 | 200 | 36 | 111 | 0 | 19290 | 112222222222 |
| plataforma fixa (contrafactual) | plataforma.adaptativa = False | 2 · 50 · 46 · 52 · 54 · 49 · 47 · 51 · 48 · 44 · 50 · 52 | 545 | 433 | 0 | 0 | 0 | 65250 | 111111111111 |
| scalper fixo (contrafactual) | scalper.adaptativo = False | 2 · 50 · 0 · 0 · 0 · 0 · 0 · 0 · 0 · 0 · 0 · 0 | 52 | 40 | 0 | 480 | 0 | -8700 | 112222222222 |
| ágio baixo | scalper.agio_por_ingresso = 40.0 | 2 · 50 · 0 · 2 · 34 · 0 · 0 · 2 · 36 · 2 · 32 · 2 | 162 | 112 | 0 | 133 | 3 | -5360 | 112222222222 |
| ágio alto | scalper.agio_por_ingresso = 400.0 | 2 · 50 · 0 · 36 · 0 · 26 · 34 · 0 · 34 · 0 · 26 · 28 | 236 | 200 | 36 | 111 | 0 | 78290 | 112222222222 |
| sem famílias | venda.fracao_em_familia = 0.0 | 2 · 50 · 0 · 36 · 0 · 26 · 34 · 0 · 34 · 30 · 0 · 0 | 212 | 150 | 0 | 131 | 0 | 15630 | 112222222222 |
| revenda pouco visível | venda.prob_revenda_detectada = 0.1 | 2 · 50 · 46 · 52 · 54 · 49 · 47 · 51 · 48 · 44 · 50 · 52 | 545 | 433 | 0 | 0 | 0 | 65250 | 111111111111 |
| cartão barato | scalper.custo_cartao = 5.0 | 2 · 52 · 0 · 50 · 0 · 43 · 40 · 2 · 48 · 2 · 36 · 46 | 321 | 281 | 36 | 161 | 0 | 31745 | 112222222222 |
| outra semente | simulacao.semente = 7 | 2 · 49 · 0 · 34 · 0 · 32 · 34 · 0 · 34 · 0 · 28 · 26 | 239 | 203 | 36 | 111 | 0 | 19740 | 112222222222 |
| reter para revisão | plataforma.modo = reter | 2 · 50 · 0 · 36 · 0 · 26 · 34 · 0 · 34 · 30 · 0 · 0 | 212 | 150 | 0 | 131 | 0 | 15630 | 112222222222 |
| reinvestimento | scalper.fracao_reinvestida = 0.5 | 2 · 56 · 0 · 0 · 34 · 0 · 0 · 26 · 50 · 0 · 28 · 0 | 196 | 180 | 36 | 271 | 0 | 6150 | 112222222222 |
| ágio alto com reinvestimento | scalper.agio_por_ingresso = 400.0, scalper.fracao_reinvestida = 0.5 | 2 · 61 · 0 · 36 · 0 · 0 · 28 · 60 · 0 · 30 · 0 · 28 | 245 | 219 | 36 | 261 | 0 | 70160 | 112222222222 |
| vantagem de fila | venda.vantagem_fila_scalper = 1.0 | 2 · 96 · 0 · 42 · 0 · 32 · 42 · 0 · 36 · 0 · 32 · 32 | 314 | 278 | 36 | 111 | 0 | 30990 | 112222222222 |

## Motivo de cada cenário

- **base:** Valores acima, sem alteração.
- **plataforma fixa (contrafactual):** Plataforma nunca adapta: mostra o que o scalper faz sem resposta.
- **scalper fixo (contrafactual):** Scalper nunca muda o agrupamento: mostra o efeito de não adaptar.
- **ágio baixo:** Pressuposto 3 do T1: quando o ágio não cobre a diversificação, o scalper recua.
- **ágio alto:** Evento muito procurado: o scalper aguenta custos maiores.
- **sem famílias:** Sem duplas legítimas, endurecer não gera contestação.
- **revenda pouco visível:** Plataforma enxerga só 10% da revenda: reage tarde ou não reage.
- **cartão barato:** Diversificar cartões custa pouco: a defesa por cartão perde efeito.
- **outra semente:** Mesmos valores, outra ordem de fila: separa o efeito das regras do acaso.
- **reter para revisão:** T1 §3.3, rodada 3: compra suspeita fica retida; o legítimo não é barrado, mas cada revisão custa.
- **reinvestimento:** O scalper põe metade do lucro da rodada anterior no orçamento da seguinte.
- **ágio alto com reinvestimento:** Com reinvestimento, o ágio passa a influir na escala do ataque, e não só no lucro.
- **vantagem de fila:** Bots do scalper sempre à frente dos legítimos (efeito da ameaça A2 do T1 na ordem da fila).
