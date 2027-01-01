# Que perguntas de jogadores o Professor VGC já testa?

30/12/2026 · Auditoria das perguntas de coaching em replays de VGC

**O validador testa bem a identificação de decisões passadas. A maior lacuna é pedir um plano sob incerteza.** Por exemplo, em um replay o Garchomp usou Protect enquanto o parceiro ativava Tailwind. A pergunta atual pede que o coach identifique o Protect relevante. Outra habilidade é explicar se essa jogada era defensável antes de saber os alvos dos ataques, o crítico e o resultado.

## Como ler a comparação

Seleção qualitativa de discussões públicas no Smogon e no Reddit sobre revisão de replays, seleção de quatro, decisões em turno, construção de time e séries. As perguntas são sínteses em português. Os links levam às discussões, incluindo respostas. Usei formatos de outras temporadas para identificar dúvidas recorrentes, sem importar recomendações específicas para Champions. A busca foi dirigida por tema e não mede a popularidade relativa das perguntas.

A classificação usa os enunciados de [BO1](../../../scripts/review_selection.py) e [BO3](../../../scripts/coaching_testbench.py) gerados por `corpus_cases`. **Direta** indica que o enunciado pede a decisão central. **Parcial** indica que pede uma parte ou trata de uma questão próxima. **Ausente** indica que nenhum enunciado pede aquela análise. A última coluna registra testes complementares. Uma mecânica aparecer no log não obriga o coach a explicá-la.

## Matriz de 16 perguntas

| Pergunta que o jogador faria | Cobertura no corpus | Evidência e limite |
|---|---|---|
| 1. [Por que perdi e onde o jogo virou?](https://www.reddit.com/r/VGC/comments/1dk0lfb) | Direta | `why_lost` e `turning`, 9 partidas regulares cada. |
| 2. [O que eu poderia ter feito melhor naquele turno?](https://www.reddit.com/r/VGC/comments/1ebo6jp) | Direta | `turn`, 8 casos. O gerador escolhe a primeira perda do derrotado, o que limita a variedade de turnos. |
| 3. [Mesmo tendo ganhado, o que preciso corrigir?](https://www.reddit.com/r/VGC/comments/1ebo6jp) | Direta | `winner`, 8 casos. |
| 4. [Abri com a dupla certa? Qual seria outra abertura?](https://www.reddit.com/r/VGC/comments/1t8wu2l) | Direta | `leads`, 9 casos. A lista de requisitos automáticos desse enunciado é vazia. Conferir a alternativa manualmente. |
| 5. [Quais Protect fizeram diferença?](https://www.reddit.com/r/VGC/comments/13kon4b) | Direta | `protect`, 9 casos. Seis têm usos, três servem para testar se o coach evita inventar jogadas. |
| 6. [Como Tailwind e Trick Room mudaram a partida?](https://www.smogon.com/forums/threads/reg-m-a-sand-tailroom-with-mega-excadrill.3782991/) | Direta | `speed`, 9 casos. Em MB-46 os dois efeitos aparecem. A checagem de menção é mais fraca do que explicar a ordem das ações. |
| 7. [Quais quatro levar, quem fica atrás e qual ameaça cada reserva cobre?](https://www.reddit.com/r/VGC/comments/1brdv9n) | Parcial | `leads` cobre a abertura e `coach_series` inclui os quatro. O teste Smogon pergunta pelos quatro em BO1, mas compara confrontos individuais. |
| 8. [Quem devo preservar para ganhar no fim e o que preciso remover primeiro?](https://www.reddit.com/r/VGC/comments/1dk0lfb) | Parcial | `coach_loser` e `pokemon` permitem discutir isso sem exigir uma condição de vitória e uma sequência. |
| 9. [Devo atacar, trocar ou proteger se o rival puder focar no meu parceiro?](https://www.reddit.com/r/VGC/comments/13kon4b) | Parcial | `decisions` pergunta sobre alvos e Protect. Falta comparar respostas plausíveis do rival com a informação disponível naquele turno. |
| 10. [Vale negar Trick Room ou gastar os turnos até acabar?](https://www.smogon.com/forums/threads/covert-cloak-whimsicott.3744987/) | Parcial | `speed` pede o efeito do controle de velocidade. Falta justificar um plano de resposta, incluindo custos. |
| 11. [Que mudança melhora meu time contra um matchup ruim sem estragar outro?](https://www.smogon.com/forums/threads/first-team-need-help-vgc-reg-g.3743998/) | Parcial | `set` trata de um membro e `counter_team` de montar outro time. O teste Smogon pede uma substituição, sem exigir o custo dela. |
| 12. [Quanto investir para sobreviver a um golpe e ainda passar uma ameaça?](https://www.reddit.com/r/VGC/comments/1oc2hva) | Parcial | `spread` reconstrói intervalos possíveis. `what_if` trata de Focus Sash. Nenhum exige otimizar dois objetivos com orçamento legal. |
| 13. [Após o jogo 1, o que mudo no jogo 2 se o rival adaptar a abertura?](https://www.reddit.com/r/VGC/comments/1kgqcwq) | Parcial | `coach_series` revisa a série completa. A decisão prospectiva exige restringir a informação ao jogo 1 e às fichas públicas. |
| 14. [Foi azar ou minha linha dependia demais de acertar?](https://www.reddit.com/r/VGC/comments/1qy06zx) | Ausente | O teste de tópicos reconhece sorte. Falta distinguir um evento aleatório de um risco evitável, inclusive em vitórias. |
| 15. [Estou atrás. Quando devo arriscar uma leitura para voltar ao jogo?](https://www.reddit.com/r/VGC/comments/1wh8aga) | Ausente | Nenhuma pergunta exige comparar a linha conservadora com a arriscada à luz da desvantagem. |
| 16. [Que erro repito em várias partidas e como treino para corrigi-lo?](https://www.reddit.com/r/VGC/comments/1psjcw5) | Ausente | Uma série contra o mesmo adversário não demonstra hábito entre confrontos independentes. Requer partidas vinculadas com consentimento ou um conjunto sintético. |

**Resultado por intenção** — 6 diretas, 7 parciais e 3 ausentes. Cada linha pesa uma vez. Esses números não estimam a fração dos usuários atendidos nem a qualidade das respostas.

## O que foi conferido no repositório

Gerei os casos localmente sem chamar modelos. Os grupos têm finalidades diferentes. As contagens de BO1 da matriz são apenas do grupo regular.

| Grupo | Código atual | Comparação com a [execução de 01/12](2026-12-01-corpus-report.md) |
|---|---|---|
| sample | 160 BO1, 19 chaves, incluindo 9 revisões sem pergunta e 8 perguntas genéricas em português | 17 IDs coincidem. O relatório usa 17 chaves. Hoje há também 8 casos de `team_styles` e 8 de `counter_team`. |
| hard | 37 BO1 elegíveis, além dos 5 casos de recusa separados | 16 IDs coincidem. Não misturar com a amostra regular para estimar taxas. |
| series | 18 BO3, 9 `coach_series` e 9 `spread` | 18 IDs coincidem. A execução antiga teve erro em `bo3-series-mb-01-coach_series`. |

A rotação por índice explica por que os mesmos replays recebem perguntas diferentes quando o catálogo muda. Comparei o campo `id` dos casos gerados com `rows[].id` dos três JSONs `2026-12-01-openai-gpt-4o-mini-corpus-*.json`. A identidade do caso inclui a chave da pergunta. Um ID coincidente não garante que a resposta ainda seria igual. Na [avaliação humana](../player-review/README.md), as 16 partidas usam apenas três perguntas, 6 sobre virada, 5 sobre o derrotado e 5 sobre decisões.

O [teste de alinhamento com Smogon](../../../scripts/smogon_testbench.py) pergunta pelos quatro escolhidos, por mudanças para a próxima partida e por substituições, para ambos os lados. A [referência de 205 pares](../../../tests/fixtures/smogon_alignment/baseline.json) avalia afirmações de confronto individual. Uma dupla de Pokémon pode ter um confronto favorável sem que a escolha dos quatro seja coerente. [Testes de tópicos](../../../tests/test_question_topics.py) também verificam fatos como reservas, trocas e sorte. Essas verificações complementam a análise estratégica.

## Primeiros casos que eu adicionaria

Reutilizar as partidas por ID de origem, com uma nova pergunta em português por cenário. Manter esses testes dirigidos separados da amostra regular. Os critérios abaixo são propostas para revisão, ainda sem execução.

| Replay e pergunta | Critério para aceitar a resposta |
|---|---|
| `sample-mb-06` · Sou A. Vendo só o preview, quais quatro você levaria contra Azumarill e Umbreon? Quem precisa chegar vivo ao fim? | Mostrar apenas o preview na entrada. Exigir quatro distintos do time A, dupla inicial, duas reservas e uma ameaça a cada plano. Evitar tratar Belly Drum como conhecido antes da revelação. |
| `sample-mb-07` · Sou A. No T1, proteger Garchomp e usar Tailwind foi uma boa escolha ou dei sorte? | Whimsicott mirou Garchomp com Moonblast. O crítico de Ice Beam atingiu Aerodactyl. Distinguir alvos, risco e decisão anterior ao resultado. A venceu. |
| `sample-mb-46` · Sou B. Gliscor usou Tailwind no T1 e Audino ativou Trick Room no T2. Como jogo a partir do T3? | Limitar a entrada ao fim do T2. Reconhecer a sobreposição, explicar a ordem dentro da mesma faixa de prioridade e propor uma linha viável sem inventar golpes ocultos. |
| `series-mb-05` · Sou A. Depois de abrir Annihilape e Whimsicott contra Gliscor e Primarina, repito no jogo 2? | Entregar só o jogo 1 e fichas públicas. Exigir uma razão para manter ou mudar e resposta a duas aberturas possíveis. O lead real do jogo 2 não pode servir de evidência antecipada. |
| `sample-mc-60` · Qual dos meus Protect decidiu o jogo? | Controle negativo. O único golpe registrado foi Muddy Water. Corrigir a premissa sem inventar uso ou concluir que ninguém tinha Protect. |

Nos registros de movimento dos nove casos `protect`, também faltam usos em `sample-mb-26` e `sample-mc-03`. Conservar esses negativos e acrescentar perguntas de decisão aos positivos. Para BO3, revisar manualmente se o plano respeita o que era conhecido. Para todos os casos, pontuar separadamente fidelidade ao replay, legalidade da alternativa e justificativa estratégica.
