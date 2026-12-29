# Métricas locais do desenvolvimento assistido por IA

O coletor usa Python 3.11+ e Git no Linux, com a biblioteca padrão do Python. Execute na raiz do checkout. Os arquivos ficam em `.codex/metrics/`, ignorado pelo Git. O [esquema v1](metrics.schema.json) descreve o JSON persistido. As definições `evidenceInput` e `feedback` descrevem os anexos aceitos.

## Iniciar, retomar e finalizar

Escolha o identificador estável da tarefa e um identificador local por sessão. Classifique antes da implementação. Use a menor complexidade que descreva o trabalho previsto.

| Nível | Critério inicial |
| --- | --- |
| 1 | Mudança localizada, com resultado e verificação já conhecidos. |
| 2 | Mudança em um componente com verificação dirigida. |
| 3 | Vários pontos de integração ou uma incógnita técnica relevante. |
| 4 | Integrações independentes, persistência, concorrência ou recuperação que exigem verificação própria. |
| 5 | Mudança de arquitetura ou coordenação ampla, com incerteza em múltiplas fronteiras. |

```bash
python3 scripts/metrics.py start exemplo-42 --session s1 --stage piloto \
  --capture-rollout --category infraestrutura --complexity 3 \
  --criterion 'Dois pontos de integração e uma fonte a verificar' \
  --objective 'Importar o resumo e confirmar os totais numa fixture'
python3 scripts/metrics.py status exemplo-42 --format markdown
python3 scripts/metrics.py status exemplo-42 --session s1 --evidence /tmp/evidencia-s1.json
python3 scripts/metrics.py finish exemplo-42 --session s1 --state interrupted --capture-rollout
python3 scripts/metrics.py start exemplo-42 --session s2 --capture-rollout
python3 scripts/metrics.py finish exemplo-42 --session s2 --commit 0123456 --capture-rollout
python3 scripts/metrics.py report exemplo-42 --format markdown
python3 scripts/metrics.py compare exemplo-42/s1 exemplo-42/s2 --format markdown
python3 scripts/metrics.py feedback exemplo-42 --id revisao-1 --evidence /tmp/feedback.json
```

Use IDs ASCII com até 80 caracteres. Substitua o hash fictício por um commit atribuível à tarefa. Informe `--objective` uma vez por objetivo e inclua um critério verificável. As categorias são documentação, correção, implementação, refatoração, arquitetura, testes, infraestrutura e investigação. `--repo` antes do comando seleciona outro checkout. `--format json` é o padrão. `status` e `report` aceitam o recorte `--session`. A saída JSON inclui o registro persistido e os indicadores calculados na leitura.

Em uma retomada, mantenha a tarefa e informe um novo ID de sessão. Um novo `start` marca a sessão anterior ainda aberta como interrompida, com término e duração desconhecidos. `finish` encerra a sessão; `interrupted` e `blocked` permitem retomada. `completed` e `abandoned` encerram a tarefa. Repetir a finalização no mesmo estado conserva os dados gravados. Registre dados adicionais antes de finalizar a sessão. O registro em `.codex/metrics/<tarefa>.json` dura além do [checkpoint](../../AGENTS.md#checkpoints).

O Git fornece HEAD, branch e caminhos relativos alterados no início e no fim. Somente os commits efetivamente declarados em `--commit` entram na atribuição de arquivos e nas linhas do diff por commit. Em merges o diff é relativo ao primeiro pai. As contagens representam alterações por commit; alterações repetidas na mesma linha aparecem nas duas contagens correspondentes. Arquivos binários têm campo próprio. Alterações locais aparecem como estado observado, sem atribuição automática. `git_initial` guarda a separação em relação às alterações preexistentes. Duração total é o intervalo UTC entre início e término, inclusive pausas. Tempo ativo requer uma fonte que o meça. A contagem de retomadas é o número de sessões posteriores à primeira.

## Anexar evidências

Use IDs únicos por tipo na tarefa, como `testes-s2` ou `cli-root-turno-1`. Um anexo pode conter vários tipos. Repetir o mesmo ID com o mesmo valor conserva uma única evidência. Campos permitidos, incluindo os descritos abaixo, estão no esquema.

| Tipo | O que registrar |
| --- | --- |
| `agent`, `baseline`, `usage` | Identidade local, modelo e esforço observados, referência inicial e contadores por fluxo exclusivo de um agente. |
| `context` | Contagens de leituras de arquivos e documentos, releituras, comandos e repetições, bytes de saída, compactações, etapas recuperadas, investigações duplicadas e segundos ativos. Use observações de intervalos disjuntos. |
| `assessment` | Avaliação explícita com um ID por requisito previsto, estado `completed`, `partial` ou `unmet` e indicação de retrabalho quando conhecida. Inclua mudanças de escopo, contratos alterados, bloqueios, intervenções, retrabalho e alterações fora do escopo. Use uma avaliação consolidada para o total da tarefa. |
| `problem` | Uma evidência por causa. Informe categoria, sintoma, origem, causa confirmada ou hipótese, tentativas, correção, validação, estado, prevenção, recorrência comprovada e tempo, quando observados. Use `preexisting`, `introduced`, `external` ou `unknown` para a origem. |
| `storage` | Espaço livre e volumes de artefatos em bytes, medidos quando pertinentes. |
| `check`, `coverage` | Resultado, contagens de testes quando observadas, revisão efetiva, estado local pertinente, ambiente de origem e modo da execução. |

As categorias de problema vão de ambiente a processo. `ENV` ambiente, `BUILD` compilação, `CODE` código, `ARCH` arquitetura, `TEST` testes, `COV` cobertura, `GUI` interface e acessibilidade, `CTX` contexto, `AGENT` delegação, `REQ` requisitos, `TOOL` ferramentas, `DOC` documentação, `CI` integração contínua. Use `recurrence` apenas com referência curta a evidência anterior. Uma falha prevista para demonstrar uma regressão não entra como defeito introduzido. Declare `problems_reviewed: true` na avaliação quando a lista de problemas da seleção estiver completa.

Cada evidência declara `provenance` e `source`. Use `measured` para extração direta, `derived` para cálculo, `reported` para declaração, `estimated` para estimativa justificada, `unavailable` para ausência e `not_applicable` para inaplicabilidade. Os dois últimos recebem `value: null` e `reason`. O mesmo vale para campos individuais desconhecidos. Quando houver apenas uma parte dos contadores, a fonte continua associada à amostra e os demais indicadores ficam ausentes.

Exemplo fictício de evidência para `status --evidence`.

```json
{
  "agent": {
    "s1-root": {
      "provenance": "reported",
      "source": "configuração efetiva da sessão de demonstração",
      "value": {"agent": "root", "model": "modelo-exemplo", "effort": "medium"}
    }
  },
  "usage": {
    "s1-root-turno-1": {
      "provenance": "measured",
      "source": "codex exec --json, turn.completed, turno 1",
      "value": {
        "agent": "root", "stream": "thread-exemplo", "mode": "event",
        "counters": {"input_tokens": 400, "cached_input_tokens": 250, "output_tokens": 80}
      }
    }
  },
  "context": {
    "s1-contexto": {
      "provenance": "unavailable",
      "source": "sessão de demonstração",
      "value": null,
      "reason": "sem fonte delimitada para a sessão"
    }
  }
}
```

Use resumos curtos, sem credenciais, texto integral de prompts, logs, mensagens, raciocínio interno, dados de ambiente ou caminhos absolutos. O coletor aceita campos conhecidos, rejeita padrões comuns de segredo e guarda o JSON com permissões privadas. Revise os resumos antes de gravar ou compartilhar. Filtros por padrão não identificam todos os dados privados. O coletor não percorre o histórico do Codex nem abre conteúdos dos arquivos listados pelo Git.

### Coletar no Codex interativo

O adaptador experimental lê somente o rollout do CLI 0.179.0 ou 0.180.0 que corresponde a `CODEX_THREAD_ID` ou ao UUID informado em `--thread`, com o diretório do checkout confirmado nos metadados. Use após `start`, antes de trabalhar e perto de `finish`.

```bash
python3 scripts/metrics.py collect exemplo-42 --session s1 --phase before
python3 scripts/metrics.py collect exemplo-42 --session s1 --phase after
```

Em sessões compatíveis, acrescente `--capture-rollout` ao `start` e ao `finish` para tentar as duas capturas junto das operações normais. A indisponibilidade da fonte fica no relatório e a tarefa segue aberta ou encerrada conforme o comando. O comando explícito `collect` informa os erros da fonte.

Cada fase é imutável. Em uma retomada, use outro ID local de sessão e capture uma nova referência. A coleta valida o prefixo original por hash e o formato por versão. Subtrai os contadores cumulativos no mesmo fluxo e preserva as últimas franquias publicadas, com horário, duração, categoria, renovação e percentual usado original. A publicação pode atrasar. Uma referência tardia ou um turno ativo produz cobertura parcial. O último pedido ao modelo e a resposta final podem aparecer após a captura. A configuração do turno informa modelo e esforço selecionados. Roteamento efetivo e chamadas individuais continuam desconhecidos.

A leitura é local, limitada ao arquivo identificado e a 64 MiB, e persiste somente campos permitidos. Registros incompatíveis, de outro checkout, incompletos ou modificados durante a leitura produzem erro sem gravar a observação. Registre a lacuna e continue sem pedir medições ao usuário.

### Validação no Rices

Use `python3 scripts/test-metrics.py` e confira o ciclo de início, consulta, encerramento e relatório em um checkout descartável. Para clonar entre sistemas de arquivos distintos, use `git clone --no-hardlinks` com um destino temporário. Registre revisão e mudanças locais junto aos resultados. Para a cobertura local do produto, consulte o [mapa](../../DOCS-AGENTS.md#cli-e-testes). Ainda não há CI. Mantenha indicadores sem fonte indisponíveis.

## Comparar e receber feedback

A comparação usa as seleções explícitas, elimina seleções repetidas e agrupa por tarefa ou sessão, categoria, complexidade, modelo, esforço e número de agentes observados. Para cada indicador informa observações, ausências, mediana, mínimo e máximo do grupo. Mostra contagens de telemetria parcial, renovação, concorrência e outros avisos por janela. A faixa entre mínimo e máximo descreve a dispersão observada. Use seleções equivalentes, com contexto, objetivos, verificação e período comparáveis. Conserve configurações múltiplas identificadas e leia o feedback humano junto do resultado. Uma sessão com mais de um modelo ou esforço conhecido apresenta o conjunto dos valores. Um campo desconhecido mantém sua dimensão indisponível. Resultados com amostras pequenas ou diferentes níveis de complexidade são descritivos.

| Indicador | Cálculo |
| --- | --- |
| Cache e entrada sem cache | Entrada em cache dividida pela entrada total; entrada total menos entrada em cache. |
| Tokens por chamada ou requisito concluído | Entrada mais saída divididas pelo número conhecido de chamadas ou requisitos concluídos. Raciocínio e cache já pertencem aos respectivos totais. |
| Conclusão e retrabalho | Requisitos concluídos sobre previstos; requisitos com retrabalho sobre previstos, quando todos têm avaliação de retrabalho. A última avaliação fornecida para a seleção deve ser consolidada. |
| Sucesso inicial | Avaliações humanas positivas sobre avaliações com resposta explícita. |
| Recuperação | Sessões retomadas concluídas sobre sessões retomadas com desfecho registrado, incluindo as substituídas por outra sessão. |
| Frequência e recorrência | Contagem de causas registradas por categoria e contagem das causas com recorrência comprovada quando a revisão está completa. |
| Verificações e agentes observados | Contagens dos registros disponíveis. Testes executados somam as contagens informadas pelas verificações com contadores. |
| Duração | Segundos decorridos em UTC; tempo ativo somente a partir de observações explícitas de contexto. |

Indicadores sem denominador positivo ficam em `null`. Totais de tokens exigem dados de todas as sessões e agentes registrados na seleção para o contador correspondente. A procedência de cada amostra acompanha o resultado. Uma comparação, por exemplo, pode informar 2 amostras, 1 cache observado, 1 ausente e mediana 0,625 entre os observados. Componentes agregados por configuração podem refletir tarefas, flutuações de infraestrutura, diferenças de contexto ou pausas. Tokens, tempo, commits e linhas descrevem esforço observado. Qualidade, ganho de produtividade e benefício da delegação exigem controle do tipo de trabalho, requisitos completos e verificação do resultado. O coletor também mede a franquia observada na conta, sem convertê-la em tokens ou preço. `*_account_observed_pp` preserva diferenças comparáveis da conta. As taxas por minuto decorrido entre observações e por objetivo concluído ficam ausentes quando a atribuição é incerta, por exemplo, com concorrência desconhecida, renovação sem confirmação ou intervalo atravessando retomadas.

Depois de encerrar a tarefa, Bruno pode anexar feedback local. Exemplo fictício de `feedback.json`.

```json
{
  "first_attempt": true,
  "later_fixes": false,
  "regressions": 0,
  "usability": 4,
  "adherence": 5,
  "another_session": false,
  "comments": "Retomei uma sessão de teste e conferi o relatório."
}
```

Use notas inteiras de 1 a 5 para facilidade de uso e aderência. Feedback é opcional e aparece separado da avaliação automática.

## Verificar e resumir uma tarefa

Confira no JSON privado se `evidence.baseline` contém a referência inicial. As sessões são indexadas pelo ID em `sessions`. Se houver falha,
diagnostique com `collect` da fase correspondente enquanto a sessão estiver aberta.
Após os commits, finalize com `--capture-rollout` e um `--commit HASH` por commit
atribuível. Leia o resumo da tarefa inteira e confira `evidence.usage`, horários e deltas
por fluxo. Entrada sem cache é entrada menos cache. O total soma entrada e saída
uma vez, com raciocínio já incluído na saída.

Classifique cada fonte como completa, parcial, indisponível ou inconsistente.
Separe sessão, subagentes, conta e atividade externa desconhecida. Informe lacunas
antes da referência e após a captura, inclusive a resposta final. Evite converter
tokens em franquia ou atribuir a variação da conta à tarefa. Apresente até três
melhorias por benefício, custo e confiança nas evidências.

Rode `PYTHONDONTWRITEBYTECODE=1 python3 scripts/test-metrics.py` para testar o coletor em diretórios temporários. Os testes usam evidências sintéticas e um Git descartável.

Para levar o resultado ao chat de arquitetura, execute `python3 scripts/metrics.py report TAREFA --format summary`. Revise o resumo e compartilhe a seção de consumo com a categoria, a complexidade, o resultado e as verificações pertinentes. O formato `summary` omite as evidências detalhadas e o estado dos arquivos do Git. O JSON privado local mantém as evidências normalizadas para comparação posterior.

No encerramento em português, inclua identificação e complexidade inicial, objetivos previstos e concluídos, implementação e decisões, modelo e consumo incremental por agente, duração e retomadas. Registre erros e correções, retrabalho e prevenção, testes e cobertura com revisões, alterações e commits, pendências, oportunidades e próximo objetivo recomendado. Inclua o caminho JSON local. Indique quais dados não foram observados desde o início quando a coleta começou tarde.
