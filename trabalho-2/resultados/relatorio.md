# Relatório das rodadas

Gerado automaticamente por `python -m simulador`. Os valores do modelo são hipóteses (ver `config.toml`), não dados reais.

| Rodada | Célula | Scalper | Plataforma | Ingr. legítimos | Ingr. scalper | Legítimos sem ingresso | Falsos positivos | Contas scalper bloqueadas | Lucro scalper | Decisão do scalper | O que definiu a postura |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---|---|
| 1 | A1/B1 | 1 conta, 1/cartão, 1/disp. | só CPF | 90 | 2 | 0 | 0 | 0 | 300 | sondar | inicial |
| 2 | A2/B1 | 48 contas, 48/cartão, 48/disp. | só CPF | 50 | 50 | 40 | 0 | 0 | 6000 | atacar | manter |
| 3 | A2/B2 | 48 contas, 48/cartão, 48/disp. | cartao≥3 | 90 | 0 | 0 | 0 | 48 | -1500 | atacar | endurecer |
| 4 | A2/B2 | 21 contas, 1/cartão, 21/disp. | cartao≥3 | 64 | 36 | 26 | 0 | 0 | 3910 | atacar | manter |
| 5 | A2/B2 | 21 contas, 1/cartão, 21/disp. | cartao≥3, dispositivo≥3 | 90 | 0 | 0 | 0 | 21 | -1490 | atacar | endurecer |
| 6 | A2/B2 | 16 contas, 1/cartão, 1/disp. | dispositivo≥3 | 74 | 26 | 16 | 0 | 0 | 2460 | atacar | relaxar |
| 7 | A2/B2 | 21 contas, 2/cartão, 1/disp. | dispositivo≥3, cartao≥3 | 66 | 34 | 24 | 0 | 0 | 3610 | reagrupar | endurecer |
| 8 | A2/B2 | 24 contas, 2/cartão, 2/disp. | dispositivo≥3, cartao≥2 | 72 | 0 | 18 | 18 | 24 | -1440 | reagrupar | endurecer |
| 9 | A2/B2 | 18 contas, 1/cartão, 2/disp. | dispositivo≥3, cartao≥3 | 66 | 34 | 24 | 0 | 0 | 3660 | atacar | afrouxar |
| 10 | A2/B2 | 18 contas, 1/cartão, 2/disp. | dispositivo≥2, cartao≥3 | 72 | 0 | 18 | 18 | 18 | -1440 | atacar | endurecer |
| 11 | A2/B2 | 16 contas, 1/cartão, 1/disp. | dispositivo≥3, cartao≥3 | 74 | 26 | 16 | 0 | 0 | 2460 | atacar | afrouxar |
| 12 | A2/B2 | 16 contas, 1/cartão, 1/disp. | dispositivo≥3, cartao≥3 | 72 | 28 | 18 | 0 | 0 | 2760 | atacar | sem_alavanca |

## Cadeia causal

Para cada rodada: o que cada lado fez, o que observou e como isso mudou a decisão seguinte.

**Rodada 1:** scalper usou 1 conta, 1/cartão, 1/disp. (sondar: primeira abertura: compra comum para observar as defesas); plataforma com só CPF (inicial: configuração inicial: só fila e limite por CPF (B1)).
- Resposta vista pelo scalper: 1 contas compraram, 0 pegaram esgotado, nenhuma bloqueada.
- Sinais vistos pela plataforma: revenda 2, contestações {'cartao': 0, 'dispositivo': 0}, bloqueios {'cartao': 0, 'dispositivo': 0}.
- Adaptação do scalper → manter: nenhum bloqueio; taxa de sucesso 1.00.
- Adaptação da plataforma → manter: revenda 2 <= alvo 10 e contestações dentro do aceitável.

**Rodada 2:** scalper usou 48 contas, 48/cartão, 48/disp. (atacar: 48 contas no orçamento; margem esperada por conta 268.8); plataforma com só CPF (manter: revenda 2 <= alvo 10 e contestações dentro do aceitável).
- Resposta vista pelo scalper: 25 contas compraram, 23 pegaram esgotado, nenhuma bloqueada.
- Sinais vistos pela plataforma: revenda 24, contestações {'cartao': 0, 'dispositivo': 0}, bloqueios {'cartao': 0, 'dispositivo': 0}.
- Adaptação do scalper → manter: nenhum bloqueio; taxa de sucesso 0.52.
- Adaptação da plataforma → endurecer: revenda observada 24 > alvo 10: liga o sinal cartao com limiar 3.

**Rodada 3:** scalper usou 48 contas, 48/cartão, 48/disp. (atacar: 48 contas no orçamento; margem esperada por conta 125.0); plataforma com cartao≥3 (endurecer: revenda observada 24 > alvo 10: liga o sinal cartao com limiar 3).
- Resposta vista pelo scalper: 0 contas compraram, 0 pegaram esgotado, 48 bloqueadas por cartao.
- Sinais vistos pela plataforma: revenda 0, contestações {'cartao': 0, 'dispositivo': 0}, bloqueios {'cartao': 48, 'dispositivo': 0}.
- Adaptação do scalper → isolar_cartao: 48 contas bloqueadas por cartao com 48 por cartao: passa a usar 1.
- Adaptação da plataforma → manter: revenda 0 <= alvo 10 e contestações dentro do aceitável.

**Rodada 4:** scalper usou 21 contas, 1/cartão, 21/disp. (atacar: 21 contas no orçamento; margem esperada por conta 85.3); plataforma com cartao≥3 (manter: revenda 0 <= alvo 10 e contestações dentro do aceitável).
- Resposta vista pelo scalper: 18 contas compraram, 3 pegaram esgotado, nenhuma bloqueada.
- Sinais vistos pela plataforma: revenda 26, contestações {'cartao': 0, 'dispositivo': 0}, bloqueios {'cartao': 0, 'dispositivo': 0}.
- Adaptação do scalper → manter: nenhum bloqueio; taxa de sucesso 0.86.
- Adaptação da plataforma → endurecer: revenda observada 26 > alvo 10: liga o sinal dispositivo com limiar 3.

**Rodada 5:** scalper usou 21 contas, 1/cartão, 21/disp. (atacar: 21 contas no orçamento; margem esperada por conta 186.2); plataforma com cartao≥3, dispositivo≥3 (endurecer: revenda observada 26 > alvo 10: liga o sinal dispositivo com limiar 3).
- Resposta vista pelo scalper: 0 contas compraram, 0 pegaram esgotado, 21 bloqueadas por dispositivo.
- Sinais vistos pela plataforma: revenda 0, contestações {'cartao': 0, 'dispositivo': 0}, bloqueios {'cartao': 0, 'dispositivo': 21}.
- Adaptação do scalper → isolar_dispositivo: 21 contas bloqueadas por dispositivo com 21 por dispositivo: passa a usar 1.
- Adaptação da plataforma → relaxar: sinal cartao não bloqueou ninguém por 2 rodadas e a revenda (0) está no alvo: desliga para poupar custo.

**Rodada 6:** scalper usou 16 contas, 1/cartão, 1/disp. (atacar: 16 contas no orçamento; margem esperada por conta 167.1); plataforma com dispositivo≥3 (relaxar: sinal cartao não bloqueou ninguém por 2 rodadas e a revenda (0) está no alvo: desliga para poupar custo).
- Resposta vista pelo scalper: 13 contas compraram, 3 pegaram esgotado, nenhuma bloqueada.
- Sinais vistos pela plataforma: revenda 14, contestações {'cartao': 0, 'dispositivo': 0}, bloqueios {'cartao': 0, 'dispositivo': 0}.
- Adaptação do scalper → manter: nenhum bloqueio; taxa de sucesso 0.81.
- Adaptação da plataforma → endurecer: revenda observada 14 > alvo 10: liga o sinal cartao com limiar 3.

**Rodada 7:** scalper usou 21 contas, 2/cartão, 1/disp. (reagrupar: cartao: 2 rodadas sem bloqueio, testa 2 contas por cartao (antes 1); margem esperada por conta 172.8); plataforma com dispositivo≥3, cartao≥3 (endurecer: revenda observada 14 > alvo 10: liga o sinal cartao com limiar 3).
- Resposta vista pelo scalper: 17 contas compraram, 4 pegaram esgotado, nenhuma bloqueada.
- Sinais vistos pela plataforma: revenda 21, contestações {'cartao': 0, 'dispositivo': 0}, bloqueios {'cartao': 0, 'dispositivo': 0}.
- Adaptação do scalper → manter: nenhum bloqueio; taxa de sucesso 0.81.
- Adaptação da plataforma → endurecer: revenda observada 21 > alvo 10: limiar de cartao 3 -> 2.

**Rodada 8:** scalper usou 24 contas, 2/cartão, 2/disp. (reagrupar: dispositivo: 2 rodadas sem bloqueio, testa 2 contas por dispositivo (antes 1); margem esperada por conta 182.9); plataforma com dispositivo≥3, cartao≥2 (endurecer: revenda observada 21 > alvo 10: limiar de cartao 3 -> 2).
- Resposta vista pelo scalper: 0 contas compraram, 0 pegaram esgotado, 24 bloqueadas por cartao.
- Sinais vistos pela plataforma: revenda 0, contestações {'cartao': 18, 'dispositivo': 0}, bloqueios {'cartao': 42, 'dispositivo': 0}.
- Adaptação do scalper → isolar_cartao: 24 contas bloqueadas por cartao com 2 por cartao: passa a usar 1.
- Adaptação da plataforma → afrouxar: 18 contestações por bloqueio de cartao (> 5): limiar 2 -> 3, que passa a ser o piso.

**Rodada 9:** scalper usou 18 contas, 1/cartão, 2/disp. (atacar: 18 contas no orçamento; margem esperada por conta 162.9); plataforma com dispositivo≥3, cartao≥3 (afrouxar: 18 contestações por bloqueio de cartao (> 5): limiar 2 -> 3, que passa a ser o piso).
- Resposta vista pelo scalper: 17 contas compraram, 1 pegaram esgotado, nenhuma bloqueada.
- Sinais vistos pela plataforma: revenda 20, contestações {'cartao': 0, 'dispositivo': 0}, bloqueios {'cartao': 0, 'dispositivo': 0}.
- Adaptação do scalper → manter: nenhum bloqueio; taxa de sucesso 0.94.
- Adaptação da plataforma → endurecer: revenda observada 20 > alvo 10: limiar de dispositivo 3 -> 2.

**Rodada 10:** scalper usou 18 contas, 1/cartão, 2/disp. (atacar: 18 contas no orçamento; margem esperada por conta 203.3); plataforma com dispositivo≥2, cartao≥3 (endurecer: revenda observada 20 > alvo 10: limiar de dispositivo 3 -> 2).
- Resposta vista pelo scalper: 0 contas compraram, 0 pegaram esgotado, 18 bloqueadas por dispositivo.
- Sinais vistos pela plataforma: revenda 0, contestações {'cartao': 0, 'dispositivo': 18}, bloqueios {'cartao': 0, 'dispositivo': 36}.
- Adaptação do scalper → isolar_dispositivo: 18 contas bloqueadas por dispositivo com 2 por dispositivo: passa a usar 1.
- Adaptação da plataforma → afrouxar: 18 contestações por bloqueio de dispositivo (> 5): limiar 2 -> 3, que passa a ser o piso.

**Rodada 11:** scalper usou 16 contas, 1/cartão, 1/disp. (atacar: 16 contas no orçamento; margem esperada por conta 193.3); plataforma com dispositivo≥3, cartao≥3 (afrouxar: 18 contestações por bloqueio de dispositivo (> 5): limiar 2 -> 3, que passa a ser o piso).
- Resposta vista pelo scalper: 13 contas compraram, 3 pegaram esgotado, nenhuma bloqueada.
- Sinais vistos pela plataforma: revenda 17, contestações {'cartao': 0, 'dispositivo': 0}, bloqueios {'cartao': 0, 'dispositivo': 0}.
- Adaptação do scalper → manter: nenhum bloqueio; taxa de sucesso 0.81.
- Adaptação da plataforma → sem_alavanca: revenda observada 17 > alvo 10, mas todos os sinais já estão no piso tolerável.

**Rodada 12:** scalper usou 16 contas, 1/cartão, 1/disp. (atacar: 16 contas no orçamento; margem esperada por conta 153.8); plataforma com dispositivo≥3, cartao≥3 (sem_alavanca: revenda observada 17 > alvo 10, mas todos os sinais já estão no piso tolerável).
- Resposta vista pelo scalper: 14 contas compraram, 2 pegaram esgotado, nenhuma bloqueada.
- Sinais vistos pela plataforma: revenda 19, contestações {'cartao': 0, 'dispositivo': 0}, bloqueios {'cartao': 0, 'dispositivo': 0}.
- Adaptação do scalper → manter: nenhum bloqueio; taxa de sucesso 0.88.
- Adaptação da plataforma → sem_alavanca: revenda observada 19 > alvo 10, mas todos os sinais já estão no piso tolerável.
