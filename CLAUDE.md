# CLAUDE.md — orientações de execução e testes

Vale para qualquer pessoa (ou assistente de IA) que mexer neste repositório.
O código do Trabalho 2 fica em [`trabalho-2/`](trabalho-2/); o Trabalho 1 é o
`README.md` da raiz e não deve ser alterado.

## Regras de desenvolvimento

1. **Todo desenvolvimento tem teste.** Função nova, regra de decisão nova ou
   correção de bug entram junto com o teste que as cobre.
2. **Sem falso positivo.** Um teste precisa:
   - falhar antes da implementação existir (ou quando o código é quebrado de
     propósito) — rode-o e veja falhar pelo menos uma vez;
   - verificar resultados específicos (valores, IDs, regras disparadas), e não
     apenas "não deu erro" ou "retornou algo".
3. **Não pule nem afrouxe testes para a suíte passar.** Nada de `skip`,
   `xfail`, asserções comentadas ou tolerâncias aumentadas sem justificativa
   escrita no próprio teste. Se o teste está errado, corrija-o e explique no
   commit.
4. **Nunca diga que um teste passou sem executá-lo e mostrar a saída.** Em PRs
   e relatórios, cole a saída do `pytest`.
5. **Valores do modelo ficam em `trabalho-2/config.toml`.** Não espalhe números
   mágicos pelo código; cada valor é uma hipótese e precisa de comentário com o
   motivo.
6. **Determinismo.** Toda aleatoriedade usa a semente da configuração. Mesma
   configuração ⇒ mesmos resultados.

## Como executar

Requer Python 3.11+ (usa `tomllib`) e `pytest`.

```bash
cd trabalho-2
python -m pytest            # suíte completa
python -m simulador         # simulação com config.toml, grava resultados/
python -m simulador --sensibilidade   # também roda os cenários alternativos
```

## Como verificar que um teste não é falso positivo

1. Quebre de propósito a regra coberta (ex.: troque `>=` por `>` no limiar).
2. Rode o teste e confirme que ele **falha** com a mensagem esperada.
3. Desfaça a quebra e rode de novo para confirmar que volta a passar.
4. Registre o comando e as duas saídas no PR.

## Organização e autoria

- Cada integrante é dono de um módulo (ver `trabalho-2/README.md`, seção
  "Divisão de tarefas") e escreve os testes desse módulo.
- Commits pequenos, com mensagem dizendo o que mudou e por quê.
- Trabalhe na branch `trabalho-2` (ou em branches derivadas com PR para ela).
