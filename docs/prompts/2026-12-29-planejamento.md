# Rices • Planejamento inicial

O Rices permite guardar um script uma vez e chamá-lo pelo nome em qualquer diretório. O usuário escreve e escolhe o código. O Rices cuida da cópia, da consulta e da execução.

## 1. Experiência desejada

Depois de reinstalar o ambiente de desenvolvimento, Bruno cadastra um instalador. No dia a dia, usa outro script para entrar no JokerTask. O primeiro termina e devolve o controle ao terminal. O segundo precisa deixar o terminal pronto para trabalhar.

| Comando solicitado | Resultado observável |
|---|---|
| `rices list` | Mostra todos os nomes cadastrados. |
| `rices add "meu projeto" "./entrar.sh"` | Guarda uma cópia independente. Mover, editar ou apagar o original não muda a cópia. |
| `rices update "meu projeto" "./novo.sh"` | Substitui a cópia de um cadastro existente pelo novo conteúdo. |
| `rices read "meu projeto"` | Mostra o conteúdo guardado sem executá-lo. |
| `rices remove "meu projeto"` | Identifica a cópia, avisa que a exclusão é irreversível e aguarda confirmação. Preserva o original. |
| `rices "meu projeto"` | Executa o conteúdo guardado sob o nome informado. |

A cópia cobre o arquivo cadastrado. Dependências, arquivos auxiliares e caminhos usados pelo script continuam sob responsabilidade do autor. Atualizar o cadastro não desfaz os efeitos de uma execução anterior.

## 2. Decisão que afeta a interface

Um processo filho pode mudar de diretório e ativar um ambiente virtual para si. Ao terminar, o Bash que o iniciou continua no diretório anterior. Por isso, uma instalação bem-sucedida ainda deixa sem solução o caso de entrar no JokerTask.

**Proposta para Linux e Bash** — manter a chamada curta para scripts comuns e oferecer uma integração opcional com o Bash para os que precisam alterar o terminal atual. Uma possibilidade é marcar o cadastro com `rices add --shell "meu projeto" ./entrar.sh`. A chamada permanece `rices "meu projeto"`. Decidir a sintaxe antes de implementá-la.

- O executável funciona sozinho para scripts comuns. Encaminha a entrada, a saída, os erros e o código de retorno. Usa o diretório de onde foi chamado.
- Para o modo persistente, uma função carregada voluntariamente pelo usuário consulta o executável e usa `source` apenas no arquivo confiável selecionado. Sem a integração, explicar como habilitá-la e encerrar sem simular sucesso. Não interpretar a saída de um script com `eval`.
- Um script carregado assim pode alterar variáveis, opções e funções ou fechar o terminal com `exit`. Orientar o uso de `return` em caso de falha. Não editar arquivos de inicialização automaticamente. Manter o modo ao atualizar e torná-lo visível na listagem.
- Se o usuário preferir dispensar a integração, uma alternativa é abrir um subshell interativo preparado. Nesse desenho, sair dele volta ao ambiente anterior. Validar essa diferença antes de mudar a proposta.

## 3. Arquitetura proposta

Se o repositório estiver vazio, começar com Python 3, biblioteca padrão e testes de comportamento. A escolha aproveita a familiaridade do autor e deixa a instalação independente de um servidor. Confirmar a pilha no repositório. O Python usado pelo coletor não determina a linguagem do produto.

| Responsabilidade | Limite e teste principal |
|---|---|
| CLI | Distinguir comandos reservados e nomes cadastrados, apresentar erros e pedir confirmação. Testar pelo terminal. |
| Armazenamento | Validar nomes, guardar e consultar cópias. Testar em diretório temporário. |
| Execução | Selecionar o modo e devolver o resultado ao chamador. Testar com Bash real e scripts inofensivos. |

Essas responsabilidades podem começar em poucos módulos. Evitar banco de dados, serviços e abstrações sem uso demonstrado. O perfil misto do Codex organiza o desenvolvimento e não impõe dependências ao executável.

**Regras propostas para fechar antes de codificar**

- Usar o diretório de dados do usuário, com `$XDG_DATA_HOME/rices` ou `$HOME/.local/share/rices` como padrão quando a variável estiver ausente ou vazia. Proteger a pasta e os arquivos para o proprietário. Em Distrobox com HOME compartilhado, verificar se a mesma biblioteca aparece nos dois ambientes. Executar onde o usuário chamou o Rices.
- Preservar espaços internos e acentos. Recusar nomes vazios, caminhos, pontos especiais, caracteres de controle, prefixo de opção e os cinco verbos reservados. Tratar o nome como dado. Impedir que links no armazenamento redirecionem uma operação para fora da biblioteca.
- Recusar duplicatas no cadastro e nomes ausentes em update, read, remove e execução. Ordenar a listagem. Manter a saída de read fiel ao arquivo e enviar diagnósticos para stderr.
- Ler a origem antes de substituir o destino. Publicar a nova cópia por troca atômica no mesmo sistema de arquivos. Uma falha deve deixar a cópia anterior utilizável. Nunca executar ao importar, atualizar ou consultar.
- Na remoção, exigir resposta afirmativa explícita. Enter, recusa, interrupção ou fim da entrada preservam o arquivo. A remoção não desinstala programas.

## 4. Entregas e critérios de conclusão

| Etapa | Entrega | Como demonstrar que terminou |
|---|---|---|
| 0 | Adotar o método e registrar o plano | Conferir privacidade, prévia repetida, testes do coletor, links, relatório e commits. Nenhum comando funcional implementado nesta etapa. |
| 1 | Cadastrar, listar e ler | Cadastrar um nome com espaço, apagar a origem temporária e comparar a leitura byte a byte. Repetir o cadastro e comprovar que a cópia permaneceu intacta. |
| 2 | Executar pelo nome | Rodar de outro diretório após apagar a origem. Um script de teste imprime o diretório, escreve em stderr e retorna 7. Verificar os três resultados. |
| 3 | Atualizar e remover | Testar atualização válida e origem ilegível ou ausente. Cancelar a exclusão, depois confirmar. Verificar a cópia, o original e a listagem após cada operação. |
| 4 | Entrar em um projeto | Em Bash limpo, criar um projeto e venv temporários. Na mesma sessão, chamar o Rices e verificar PWD, VIRTUAL_ENV e o Python selecionado. Repetir no modo comum e confirmar que o shell pai ficou intacto. |
| 5 | Instalar e documentar | Instalar em ambiente descartável, chamar pelo PATH fora do repositório, validar ajuda, atualização e remoção do CLI sem apagar a biblioteca. Documentar a integração opcional. |

As etapas 1 a 3 formam a primeira versão para automações comuns. O caso de uso de entrar em projetos só estará completo após a etapa 4. Testar com HOME e XDG isolados. Nunca rodar instaladores reais nos testes.

## 5. Fluxo de desenvolvimento

Referência fixa do [InstallApps](https://github.com/bruno-gabriel-muniz/InstallApps/tree/5e264f45ba6bbe8ba510d8926460dc9e2b6330d7), em especial [AGENTS.md](https://github.com/bruno-gabriel-muniz/InstallApps/blob/5e264f45ba6bbe8ba510d8926460dc9e2b6330d7/AGENTS.md) e [DOCS-AGENTS.md](https://github.com/bruno-gabriel-muniz/InstallApps/blob/5e264f45ba6bbe8ba510d8926460dc9e2b6330d7/DOCS-AGENTS.md). Aplicar pelo kit Método Codex v1.0.

1. Conferir estado local, instruções e contratos afetados. Registrar o pedido substancial, objetivos observáveis e complexidade. Iniciar medições automáticas e checkpoint privado conforme o kit.
2. Testar cada comportamento no menor nível útil. Para correções, reproduzir primeiro a falha. Consolidar as jornadas de terminal ao integrar. Registrar lacunas e distinguir falhas anteriores das introduzidas na tarefa.
3. Revisar o diff e a documentação afetada. Fazer commits locais incrementais em inglês com Conventional Commits, incluindo testes e documentação relacionados. Não publicar.
4. Conferir o relatório do coletor, as revisões verificadas e o estado Git. Ao retomar, reconciliar o checkpoint com o checkout antes de repetir trabalho.

Ficam fora da primeira versão a geração de scripts por IA, a interface gráfica, a sincronização remota, o histórico de versões e a execução automática em outros ambientes. Reavaliar conforme o uso.
