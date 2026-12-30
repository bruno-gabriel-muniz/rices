# Plano inicial do Rices

O repositório começou vazio. O [pedido de Bruno](../prompts/2026-12-29-rices.md) define os resultados abaixo. Este plano incorpora as propostas do [planejamento complementar](../prompts/2026-12-29-planejamento.md). A [primeira entrega](../prompts/2026-12-29-primeira-entrega.md), a [segunda entrega](../prompts/2026-12-29-segunda-entrega.md) e a [terceira entrega](../prompts/2026-12-29-terceira-entrega.md) estão implementadas e testadas. Veja os [contratos vigentes](contracts.md).

## Interface solicitada

| Chamada | Resultado esperado |
| --- | --- |
| `rices add "meu projeto" "./entrar.sh"` | Guardar uma cópia independente do arquivo. |
| `rices list` | Mostrar todos os nomes cadastrados. |
| `rices read "meu projeto"` | Mostrar o conteúdo guardado sem executá-lo. |
| `rices "meu projeto" [ARG ...]` | Executar a cópia convencional pelo nome e encaminhar argumentos. |
| `rices update "meu projeto" "./novo.sh"` | Substituir a cópia de um cadastro existente. |
| `rices remove "meu projeto"` | Identificar a cópia, avisar que a exclusão é irreversível e aguardar confirmação antes de apagar. |

A unidade de cadastro é um arquivo. Dependências, caminhos e auxiliares ficam a cargo do autor. Remover ou substituir uma cópia não desfaz efeitos de execuções anteriores.

## Decisões e propostas

A etapa 1 usa Python 3.11+ e argparse no Linux. A interface e o armazenamento estão separados. Pytest e coverage são ferramentas de desenvolvimento. O empacotamento local usa pyproject.toml.

A etapa 2 usa o shebang ou Bash padrão e substitui o processo da CLI pelo interpretador. A etapa 3 publica atualizações por substituição atômica e valida a versão antes da remoção confirmada. A etapa 4 integra Bash de forma voluntária. A etapa 5 distribui localmente por wheel. A [matriz de portabilidade](portability.md) registra a validação anterior à distribuição.

## Entregas e testes

Usar HOME e XDG temporários, scripts sintéticos inofensivos e diretórios de trabalho distintos. Nunca usar scripts pessoais ou instalações permanentes. Para cada falha, verificar diagnóstico, estado de saída e integridade dos arquivos.

### 1. Cadastrar, listar e ler — concluída

Começar com uma biblioteca vazia. Cadastrar dois nomes, incluindo um com espaço e acento. Conferir a lista completa em ordem e comparar a leitura byte a byte após editar, mover e apagar a origem. Usar um script que criaria um marcador e confirmar que ele nunca aparece. Testar duplicata com conteúdo diferente, arquivo ausente, nome inválido, link para fora e leitura de cadastro inexistente. Preservar os dados anteriores e verificar permissões.

### 2. Executar pelo nome — concluída

Na [jornada da CLI](../../tests/test_execution_cli.py), apagar a origem e chamar a cópia de outra pasta. Conferir os argumentos, a leitura de stdin, o diretório e o ambiente em stdout, o aviso em stderr e o retorno 7. Cobrir a validação do cadastro e do shebang, falhas de intérprete e interrupção em terminal.

### 3. Atualizar e remover — concluída

Ler a nova origem antes da troca. Gravar em arquivo temporário no mesmo sistema de arquivos e publicar por substituição atômica, preservando o modo do cadastro. Verificar leitura nova sem execução. Simular falha de gravação e origem ausente ou ilegível e confirmar que a versão anterior segue utilizável. Recusar ambas as operações para nomes ausentes.

Conferir o aviso e o nome antes da confirmação. Enter, recusa, interrupção e fim da entrada devem conservar a cópia. Aceitar apenas `y` e `yes` como confirmação. Após confirmar, verificar que só o cadastro escolhido desapareceu da lista e que o original continua intacto. A [jornada pela CLI instalada](../../tests/test_remove_cli.py) cobre as seis chamadas e os conflitos durante atualização, confirmação e execução.

### 4. Entrar em um projeto no Bash atual — concluída

O [pedido de implementação](../prompts/2026-12-29-modos.md) aprova a [arquitetura v1](bash.md). A biblioteca seleciona os dois modos sem migração. A [jornada instalada](../../tests/test_modes_cli.py) cobre `add --shell`, `list --long`, leitura, atualização, remoção e recusa de execução persistente. A chamada convencional continua disponível.

O [pedido final](../prompts/2026-12-29-integracao.md) completa despacho e ativação. A [jornada com venv](../../tests/test_project.py) confirma o diretório, a resolução do Python, a função, a exportação e a desativação no mesmo Bash. Os [ensaios](bash-experiments.md) e [testes de transporte](../../tests/test_dispatch.py) cobrem entrega parcial e mudanças após seleção. O compartilhamento foi verificado entre Bazzite e Distrobox Ubuntu 24.04. O Bash 5.2.21 apresentou avisos extras sob errexit.

### 5. Distribuição local — concluída

A etapa validou construção, instalação em venv dedicada por ambiente, seleção pelo PATH, troca manual de instalação, recuperação e desinstalação. A [jornada isolada](../../scripts/test_distribution.py) verifica os dois modos, a biblioteca compartilhada e falhas. Veja as [limitações do ensaio](portability.md#distribuição-local).

### 6. Instalador Bash — concluída

O [instalador](../../install.sh) usa a distribuição local da etapa 5. O [guia](../instalacao.md) explica diagnóstico, seleção atômica, recuperação e remoção confirmada. A [jornada](../../scripts/test_installer.py) exercita os dois modos e conflitos sem alterar instalações pessoais. Downloads e atualização automática continuam fora do escopo.

A primeira versão de automações comuns cobre as etapas 1 a 3. Ficam fora do escopo inicial geração por IA, GUI, sincronização remota, histórico de versões e execução automática em outros ambientes.

### Preparação para auditoria — concluída

O [pedido](../prompts/pre-auditoria.md) definiu a [licença MIT](../../LICENSE) e o empacotamento PEP 639. A [validação](portability.md#preparação-para-auditoria) inclui Ubuntu real sem ensurepip, retenção e recuperação da instalação anterior. A próxima revisão é a auditoria independente. A versão continua 0.1.0.dev0, sem publicação.

### Correções selecionadas da auditoria — concluídas

A [auditoria independente](audit-0.1.0.md) permanece como registro de `a15fa27`. O [pedido integral](../prompts/correcoes-auditoria.md) autoriza as correções em `a1200bc`.

| Achado | Resolução | Verificação |
| --- | --- | --- |
| A01 | `check` distingue presença, integridade e disponibilidade de rollback. A falta isolada do recurso Bash ainda permite conferir a CLI convencional. Commit `1c3ff2c`. | [Instalador](../../scripts/test_installer.py), casos `test_optional_resource`, `test_tampering` e `test_legacy_rollback`. Conferem seleção e inventários durante diagnóstico e recusa. |
| A02 | `--init bash` identifica o recurso instalado indisponível e orienta o diagnóstico. Commits `5bba30f`, `eba8ac8` e `dbda47a`. | [Distribuição](../../scripts/test_distribution.py), `test_recovery`, e [despacho](../../tests/test_dispatch.py), `test_missing_definition_preserves_resource_error`. O caso A01 também verifica o diagnóstico do instalador. |
| A03 | A fixture lê a versão do projeto, deriva uma variante de atualização e permite exigir uma versão esperada independente. Commit `f5b3806`. | [Distribuição](../../scripts/test_distribution.py) e instalador em cópias sem rede com `0.1.0.dev0`, `0.1.0` e `0.2.7+synthetic`. Foram 19 casos em cada cópia. A versão pública esperada rejeitou a wheel de desenvolvimento em ensaio negativo. |
| A04 | Prazo monotônico único durante a confirmação, leitura limitada e coleta do processo na falha. Commit `fee5ff5`. | [Instalador](../../scripts/test_installer.py), `test_lock_and_confirmation` e `test_confirmation_wait_reports_failures`. As jornadas de [remoção](../../tests/test_remove_cli.py) e [modos](../../tests/test_modes_cli.py) usam a espera limitada para linhas parciais. |
| A05 | O README começa pelo uso diário e separa a instalação editável. Commit `39245eb`. | [Instalação e exemplos](../../README.md) executados com wheel recém-construída, Bash limpo, HOME e XDG descartáveis e rede isolada. |

A validação consolidada de `39245eb` executou 218 testes funcionais com cobertura Python de 99,62%, 4 testes de distribuição, 19 do instalador e 22 da metodologia. A versão oficial continua `0.1.0.dev0`. A preparação da candidata deve conferir a versão esperada e ensaiar o conjunto final conforme a [auditoria](audit-0.1.0.md#13-plano-priorizado-de-melhorias).

### A06 · Retenção de versões — adiada

Após o lançamento de 0.1.0, avaliar a necessidade de uma limpeza voluntária com prévia, confirmação explícita e preservação das versões necessárias à recuperação. A [medição da auditoria](audit-0.1.0.md#retenção-observada) é a referência inicial. A avaliação é uma proposta futura. O instalador continua retendo as versões até a desinstalação confirmada do ambiente.
