Inicie a primeira entrega funcional do Rices.

Siga integralmente a metodologia adotada no repositório,
as instruções aplicáveis do AGENTS.md e as referências
indicadas pelo DOCS-AGENTS.md.

Preserve o perfil misto e trabalhe individualmente nesta
tarefa.

Realize automaticamente as medições, os checkpoints, o
registro do prompt e os commits locais incrementais.

Não execute git push.

## Objetivo

Implementar integralmente os seguintes comandos:

rices add "nome do script" "arquivo do script"
rices list
rices read "nome do script"

Consulte a primeira entrega do roadmap e preserve os
requisitos estabelecidos anteriormente.

## Decisões aprovadas para esta etapa

- Python 3.11 ou superior.
- Linux como plataforma inicial.
- Biblioteca padrão como única dependência de execução.
- argparse para a interface de terminal.
- Pytest como dependência de desenvolvimento para testes.
- pyproject.toml para configuração e empacotamento.
- Código, identificadores e mensagens da CLI em inglês.
- Documentação para usuários em português brasileiro.
- Persistência diretamente no sistema de arquivos.

Priorize simplicidade, legibilidade, manutenibilidade,
testabilidade e baixo acoplamento.

Comece com a menor estrutura que permita separar as
responsabilidades de interface e armazenamento.

Não introduza abstrações especulativas, serviços externos,
bancos de dados ou padrões arquiteturais sem uma necessidade
concreta demonstrável.

## Contrato inicial de armazenamento

Armazene os scripts em:

$XDG_DATA_HOME/rices/scripts/

Quando XDG_DATA_HOME estiver ausente, vazio ou for relativo,
utilize:

$HOME/.local/share/rices/scripts/

Cada cadastro corresponde a uma cópia independente de um
arquivo regular, identificada pelo nome cadastrado, sem
acrescentar extensões obrigatórias.

Preserve integralmente os bytes da origem.

Restrinja os diretórios privados do Rices e os arquivos
armazenados ao proprietário, utilizando respectivamente
0700 e 0600.

Não altere permissões de diretórios externos ao Rices.

Impeça que links simbólicos ou caminhos manipulados permitam
operações fora da biblioteca.

Evite condições de corrida, sobrescritas acidentais e
publicação de arquivos parcialmente gravados.

Não execute scripts durante nenhuma operação desta etapa.

## Contrato inicial de nomes

- Diferenciar maiúsculas e minúsculas.
- Normalizar Unicode em NFC antes de verificar colisões.
- Preservar espaços internos e acentos.
- Rejeitar nomes vazios ou compostos apenas por espaços.
- Rejeitar espaços nas extremidades.
- Rejeitar caracteres de controle, barras, "." e "..".
- Rejeitar nomes iniciados por hífen.
- Reservar os nomes add, list, read, update e remove.
- Tratar nomes exclusivamente como dados.

Documente eventuais limitações impostas pelo sistema de
arquivos.

## Comportamento dos comandos

### rices add

Copiar o arquivo fornecido para a biblioteca interna.

Recusar origens inexistentes, ilegíveis ou que não sejam
arquivos regulares.

Recusar nomes duplicados sem modificar o cadastro existente.

Não modificar, mover ou excluir o arquivo original.

O cadastro deve continuar funcionando após a edição,
movimentação ou exclusão da origem.

### rices list

Listar todos os scripts cadastrados em ordem determinística,
com um nome por linha.

Quando a biblioteca estiver vazia ou ainda não existir,
retornar sucesso sem imprimir nomes.

Não incluir arquivos temporários ou entradas internas.

### rices read

Escrever exclusivamente o conteúdo armazenado em stdout,
preservando os bytes e sem adicionar uma quebra de linha.

Permitir redirecionamento da saída para outro arquivo.

Recusar cadastros inexistentes.

### Comportamento geral

- Código 0 para sucesso.
- Código 1 para falhas operacionais.
- Código 2 para argumentos ou sintaxe inválidos.
- Diagnósticos em stderr.
- Disponibilizar ajuda através de --help.
- Não apresentar tracebacks em erros esperados.
- Não produzir efeitos colaterais desnecessários em
  operações de consulta.

## Testes

Implemente testes orientados ao comportamento observável,
incluindo integração pela interface real da CLI.

Cubra, no mínimo:

- Biblioteca inexistente e vazia.
- Cadastro e leitura de scripts.
- Listagem ordenada.
- Nomes com espaços e caracteres Unicode.
- Colisões após normalização Unicode.
- Nomes inválidos e reservados.
- Cadastro duplicado.
- Arquivos inexistentes e inválidos.
- Independência em relação ao arquivo original.
- Preservação exata do conteúdo.
- Arquivos sem quebra de linha final.
- Permissões de armazenamento.
- Variáveis XDG e HOME.
- Tentativas de escapar da biblioteca.
- Falhas de gravação e preservação dos dados anteriores.
- Canais de saída e códigos de retorno.
- Ausência de execução dos scripts cadastrados.

Utilize ambientes temporários e isolados.

Não utilize scripts pessoais, diretórios reais de dados do
usuário ou instaladores reais.

## Documentação e qualidade

Registre o contrato inicial aprovado neste pedido.

Atualize a documentação, o roadmap, o mapa de desenvolvimento
e as instruções afetadas conforme o comportamento efetivamente
implementado.

Disponibilize uma maneira reproduzível de executar e testar
a CLI durante o desenvolvimento.

Estabeleça uma medição inicial de cobertura quando viável.
Não imponha percentuais arbitrários nem enfraqueça testes
para melhorar indicadores.

Faça commits incrementais em inglês utilizando Conventional
Commits, incluindo testes e documentação correspondentes.

## Limites desta entrega

Não implemente:

- Execução de scripts cadastrados.
- update.
- remove.
- Integração persistente com Bash.
- Histórico de versões.
- Interface gráfica.
- Distribuição pública ou instalador de produção.

Não antecipe estruturas destinadas exclusivamente a essas
funcionalidades.

Caso encontre uma inconsistência relevante nos contratos
aprovados, apresente o problema, o impacto e a menor
alteração necessária conforme a metodologia.

Conclua todos os objetivos independentes que permanecerem
viáveis.

Ao finalizar, apresente o relatório completo previsto
pela metodologia, incluindo decisões, validações, cobertura,
erros, commits, métricas, limitações e recomendações para
a próxima etapa.

Não execute git push.
