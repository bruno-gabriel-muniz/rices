# Plano inicial do Rices

O repositório começou vazio. O [pedido de Bruno](../prompts/2026-12-29-rices.md) define os resultados abaixo. Este plano incorpora as propostas do [planejamento complementar](../prompts/2026-12-29-planejamento.md). A [primeira entrega](../prompts/2026-12-29-primeira-entrega.md), a [segunda entrega](../prompts/2026-12-29-segunda-entrega.md) e a [terceira entrega](../prompts/2026-12-29-terceira-entrega.md) estão implementadas e testadas. Veja os [contratos vigentes](contracts.md).

## Interface solicitada

| Chamada | Resultado esperado |
| --- | --- |
| `rices add "meu projeto" "./entrar.sh"` | Guardar uma cópia independente do arquivo. |
| `rices list` | Mostrar todos os nomes cadastrados. |
| `rices read "meu projeto"` | Mostrar o conteúdo guardado sem executá-lo. |
| `rices "meu projeto" [ARG ...]` | Executar a cópia pelo nome e encaminhar argumentos. |
| `rices update "meu projeto" "./novo.sh"` | Substituir a cópia de um cadastro existente. |
| `rices remove "meu projeto"` | Identificar a cópia, avisar que a exclusão é irreversível e aguardar confirmação antes de apagar. |

A unidade de cadastro é um arquivo. Dependências, caminhos e auxiliares ficam a cargo do autor. Remover ou substituir uma cópia não desfaz efeitos de execuções anteriores.

## Decisões e propostas

A etapa 1 usa Python 3.11+ e argparse no Linux. A interface e o armazenamento estão separados. Pytest e coverage são ferramentas de desenvolvimento. O empacotamento local usa pyproject.toml.

A etapa 2 usa o shebang ou Bash padrão e substitui o processo da CLI pelo interpretador. A etapa 3 publica atualizações por substituição atômica e valida a versão antes da remoção confirmada. As etapas 4 e 5 seguem propostas, incluindo a integração opcional com Bash e a distribuição. Em Distrobox com HOME compartilhado, verificar visibilidade e execução no ambiente da chamada.

## Entregas e testes

Usar HOME e XDG temporários, scripts sintéticos inofensivos e diretórios de trabalho distintos. Nunca usar scripts pessoais ou instaladores reais. Para cada falha, verificar diagnóstico, estado de saída e integridade dos arquivos.

### 1. Cadastrar, listar e ler — concluída

Começar com uma biblioteca vazia. Cadastrar dois nomes, incluindo um com espaço e acento. Conferir a lista completa em ordem e comparar a leitura byte a byte após editar, mover e apagar a origem. Usar um script que criaria um marcador e confirmar que ele nunca aparece. Testar duplicata com conteúdo diferente, arquivo ausente, nome inválido, link para fora e leitura de cadastro inexistente. Preservar os dados anteriores e verificar permissões.

### 2. Executar pelo nome — concluída

Na [jornada da CLI](../../tests/test_execution_cli.py), apagar a origem e chamar a cópia de outra pasta. Conferir os argumentos, a leitura de stdin, o diretório e o ambiente em stdout, o aviso em stderr e o retorno 7. Cobrir a validação do cadastro e do shebang, falhas de intérprete e interrupção em terminal.

### 3. Atualizar e remover — concluída

Ler a nova origem antes da troca. Gravar em arquivo temporário no mesmo sistema de arquivos e publicar por substituição atômica, preservando o modo do cadastro. Verificar leitura nova sem execução. Simular falha de gravação e origem ausente ou ilegível e confirmar que a versão anterior segue utilizável. Recusar ambas as operações para nomes ausentes.

Conferir o aviso e o nome antes da confirmação. Enter, recusa, interrupção e fim da entrada devem conservar a cópia. Aceitar apenas `y` e `yes` como confirmação. Após confirmar, verificar que só o cadastro escolhido desapareceu da lista e que o original continua intacto. A [jornada pela CLI instalada](../../tests/test_remove_cli.py) cobre as seis chamadas e os conflitos durante atualização, confirmação e execução.

### 4. Entrar em um projeto no Bash atual

Mudanças de diretório e de ambiente feitas no processo filho não passam ao Bash que o iniciou. Para entrar no JokerTask e continuar trabalhando ali, propor uma função Bash carregada voluntariamente. Ela consultaria o executável e usaria `source` apenas na cópia confiável selecionada, mantendo `rices "meu projeto"`. A marcação no cadastro, por exemplo `add --shell`, e o protocolo de consulta ainda precisam de decisão. Exibir o modo na lista. Sem integração, explicar como habilitá-la e falhar para cadastros persistentes.

Não usar `eval` na saída de scripts nem editar arquivos pessoais de inicialização. Um script carregado pode alterar opções, variáveis e funções ou fechar o terminal com `exit`. Orientar o uso de `return` em falhas. Um subshell interativo seria outra opção, mas sair dele restaura o ambiente anterior.

Em `bash --noprofile --norc`, preparar projeto e venv temporários. Registrar o estado inicial e chamar o modo comum, conferindo que o pai ficou intacto. Habilitar a integração e repetir com cadastro persistente. **No mesmo Bash**, após a chamada, comparar `PWD` com a pasta do projeto, `VIRTUAL_ENV` com o venv e `command -v python` com o caminho de seu interpretador. Testar também integração ausente e falha de ativação.

### 5. Instalar e documentar

Em ambiente descartável, instalar, chamar pelo PATH fora do checkout e conferir ajuda e exemplos. Testar destino sem permissão e dependência ausente com diagnóstico acionável. Atualizar e desinstalar a CLI, comprovando que a biblioteca sobrevive e a inicialização do Bash permanece intacta. Documentar requisitos, limites da cópia, confiança e integração opcional.

A primeira versão de automações comuns cobre as etapas 1 a 3. Ficam fora do escopo inicial geração por IA, GUI, sincronização remota, histórico de versões e execução automática em outros ambientes.
