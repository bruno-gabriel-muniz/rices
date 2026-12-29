# Plano inicial do Rices

O repositório começou vazio. O [pedido de Bruno](../prompts/2026-12-29-rices.md) define os resultados abaixo. Este plano incorpora as propostas do [planejamento complementar](../prompts/2026-12-29-planejamento.md). Nenhuma etapa funcional foi implementada ou testada.

## Interface solicitada

| Chamada pretendida | Resultado esperado |
| --- | --- |
| `rices add "meu projeto" "./entrar.sh"` | Guardar uma cópia independente do arquivo. |
| `rices list` | Mostrar todos os nomes cadastrados. |
| `rices read "meu projeto"` | Mostrar o conteúdo guardado sem executá-lo. |
| `rices "meu projeto"` | Executar a cópia pelo nome. |
| `rices update "meu projeto" "./novo.sh"` | Substituir a cópia de um cadastro existente. |
| `rices remove "meu projeto"` | Identificar a cópia, avisar que a exclusão é irreversível e aguardar confirmação antes de apagar. |

A unidade de cadastro é um arquivo. Dependências, caminhos e auxiliares ficam a cargo do autor. Remover ou substituir uma cópia não desfaz efeitos de execuções anteriores.

## Propostas a validar antes de implementar

Python 3 com biblioteca padrão em Linux permite testar arquivos temporários e processos sem serviços externos. Bash atende aos dois usos iniciais, com custo de portabilidade para outros shells. Confirmar a versão mínima, o interpretador dos scripts e a distribuição do executável. A linguagem do coletor é independente dessa escolha.

- O terminal distingue verbos e nomes, solicita confirmação e dirige diagnósticos a stderr com estado de erro. O armazenamento cuida das cópias e da integridade dos cadastros. A execução seleciona o modo e propaga o resultado. Essas responsabilidades podem compartilhar poucos módulos.
- Usar uma biblioteca privada por usuário em `$XDG_DATA_HOME/rices`, com `$HOME/.local/share/rices` se a variável estiver vazia ou ausente. Definir o tratamento de XDG relativo. Restringir diretórios e arquivos ao proprietário. Em Distrobox com HOME compartilhado, conferir visibilidade nos dois ambientes e executar onde ocorreu a chamada.
- Preservar espaços internos e acentos. Recusar nomes em branco, controles, prefixo de opção, barras, `.`, `..` e os cinco verbos. Decidir regras de caixa e normalização Unicode antes de detectar colisões. Aceitar caminhos na origem, tratar nomes como dados e impedir escapes por links na biblioteca.

## Entregas e testes futuros

Usar HOME e XDG temporários, scripts sintéticos inofensivos e diretórios de trabalho distintos. Nunca usar scripts pessoais ou instaladores reais. Para cada falha, verificar diagnóstico, estado de saída e integridade dos arquivos.

### 1. Cadastrar, listar e ler

Começar com uma biblioteca vazia. Cadastrar dois nomes, incluindo um com espaço e acento. Conferir a lista completa em ordem e comparar a leitura byte a byte após editar, mover e apagar a origem. Usar um script que criaria um marcador e confirmar que ele nunca aparece. Testar duplicata com conteúdo diferente, arquivo ausente, nome inválido, link para fora e leitura de cadastro inexistente. Preservar os dados anteriores e verificar permissões.

### 2. Executar pelo nome

Para automações comuns, iniciar um processo filho no diretório de chamada. Após apagar a origem, chamar de outra pasta um script que lê stdin, imprime a entrada e o diretório em stdout, escreve um aviso em stderr e retorna 7. Conferir os canais e o código exato. Testar nome desconhecido e falha ao iniciar o interpretador. Nenhum dos dois deve disparar outro comando.

### 3. Atualizar e remover

Ler a nova origem antes da troca. Gravar em arquivo temporário no mesmo sistema de arquivos e publicar por substituição atômica, preservando o modo do cadastro. Verificar leitura nova sem execução. Simular falha de gravação e origem ausente ou ilegível e confirmar que a versão anterior segue utilizável. Recusar ambas as operações para nomes ausentes.

Conferir o aviso e o nome antes da confirmação. Enter, recusa, interrupção e fim da entrada devem conservar a cópia. Definir a resposta afirmativa explícita. Após confirmar, verificar que só o cadastro escolhido desapareceu da lista e que o original continua intacto.

### 4. Entrar em um projeto no Bash atual

Mudanças de diretório e de ambiente feitas no processo filho não passam ao Bash que o iniciou. Para entrar no JokerTask e continuar trabalhando ali, propor uma função Bash carregada voluntariamente. Ela consultaria o executável e usaria `source` apenas na cópia confiável selecionada, mantendo `rices "meu projeto"`. A marcação no cadastro, por exemplo `add --shell`, e o protocolo de consulta ainda precisam de decisão. Exibir o modo na lista. Sem integração, explicar como habilitá-la e falhar para cadastros persistentes.

Não usar `eval` na saída de scripts nem editar arquivos pessoais de inicialização. Um script carregado pode alterar opções, variáveis e funções ou fechar o terminal com `exit`. Orientar o uso de `return` em falhas. Um subshell interativo seria outra opção, mas sair dele restaura o ambiente anterior.

Em `bash --noprofile --norc`, preparar projeto e venv temporários. Registrar o estado inicial e chamar o modo comum, conferindo que o pai ficou intacto. Habilitar a integração e repetir com cadastro persistente. **No mesmo Bash**, após a chamada, comparar `PWD` com a pasta do projeto, `VIRTUAL_ENV` com o venv e `command -v python` com o caminho de seu interpretador. Testar também integração ausente e falha de ativação.

### 5. Instalar e documentar

Em ambiente descartável, instalar, chamar pelo PATH fora do checkout e conferir ajuda e exemplos. Testar destino sem permissão e dependência ausente com diagnóstico acionável. Atualizar e desinstalar a CLI, comprovando que a biblioteca sobrevive e a inicialização do Bash permanece intacta. Documentar requisitos, limites da cópia, confiança e integração opcional.

A primeira versão de automações comuns cobre as etapas 1 a 3. Ficam fora do escopo inicial geração por IA, GUI, sincronização remota, histórico de versões e execução automática em outros ambientes.
