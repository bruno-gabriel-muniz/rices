Implemente a terceira entrega funcional do Rices:
atualização e remoção de scripts cadastrados.

Siga integralmente a metodologia adotada no repositório,
as instruções aplicáveis e os contratos existentes.

Preserve o perfil misto e trabalhe individualmente.

Realize automaticamente as medições, checkpoints,
registro do pedido e commits locais incrementais.

Não execute git push.

## Objetivo

Implementar integralmente:

rices update "nome do script" "novo arquivo"
rices remove "nome do script"

Preserve o funcionamento de add, list, read e execução
pelo nome, incluindo argumentos, interpretadores,
permissões e códigos de retorno.

## Contrato aprovado de update

O comando:

rices update NAME FILE

deve substituir a cópia armazenada de um cadastro
existente pelo conteúdo integral do novo arquivo.

Requisitos:

- Exigir um cadastro existente e válido.
- Recusar nomes inválidos.
- Recusar origens inexistentes, ilegíveis ou inválidas.
- Reutilizar as regras de origem estabelecidas em add.
- Preservar integralmente os bytes recebidos.
- Preservar o nome cadastrado.
- Preservar as permissões privadas 0600.
- Não modificar o arquivo de origem.
- Não executar o conteúdo recebido.
- Não exigir confirmação.
- Não produzir saída em caso de sucesso.
- Não criar cadastros inexistentes.
- Não exigir que o conteúdo novo seja diferente.

A substituição deve ser atômica.

Prepare a nova cópia integralmente antes de publicá-la.

Não utilize truncamento ou escrita direta sobre o
arquivo atualmente cadastrado.

Falhas anteriores à publicação devem preservar
integralmente a versão anterior.

Garanta que leitores e execuções observem uma versão
completa do arquivo.

Remova artefatos temporários de operações malsucedidas
sempre que possível.

Não permita que arquivos temporários sejam apresentados
como cadastros válidos.

## Contrato aprovado de remove

O comando:

rices remove NAME

deve remover exclusivamente a cópia interna do cadastro
selecionado após confirmação explícita.

Antes de solicitar confirmação:

- Validar o nome.
- Verificar a existência do cadastro.
- Verificar sua integridade.
- Identificar claramente o cadastro selecionado.

Apresente um aviso equivalente a:

Permanently remove 'NAME'?
This action cannot be undone. [y/N]

Apresente a solicitação de confirmação em stderr,
preservando stdout para dados.

Leia a resposta de stdin.

Aceite exclusivamente y e yes, sem diferenciação entre
maiúsculas e minúsculas e ignorando espaços externos.

Qualquer outra resposta deve cancelar a operação.

Enter, resposta desconhecida, recusa, interrupção ou
fim da entrada nunca devem autorizar a remoção.

Não repita indefinidamente a solicitação.

Não implemente --force ou mecanismos para dispensar
a confirmação nesta entrega.

Após confirmação:

- Remover exclusivamente o cadastro selecionado.
- Preservar todos os demais cadastros.
- Preservar o arquivo original.
- Não executar o script.
- Não tentar desfazer os efeitos de execuções anteriores.
- Não remover automaticamente a biblioteca ou seus
diretórios quando o último cadastro for excluído.

## Códigos de retorno

Preserve a convenção existente.

- 0 para operação concluída.
- 0 para cancelamento voluntário por resposta negativa
  ou vazia, acompanhado de mensagem de cancelamento.
- 1 para falhas operacionais, cadastro inexistente,
  fim inesperado da entrada ou resposta inválida.
- 2 para sintaxe ou nome inválido.
- 130 para interrupção por Ctrl+C.

Direcione avisos e diagnósticos a stderr.

Não apresente tracebacks em falhas operacionais esperadas.

## Concorrência e integridade

Preserve as garantias de armazenamento existentes.

Considere explicitamente operações concorrentes de add,
update, remove, read e execução.

Uma execução que já tenha aberto o arquivo deve poder
continuar utilizando a versão anterior após atualização
ou remoção do cadastro.

Novas execuções devem utilizar a versão publicada mais
recentemente ou informar a ausência do cadastro.

Uma atualização não deve recriar inadvertidamente um
cadastro removido concorrentemente.

Uma confirmação de remoção não deve autorizar a exclusão
de uma versão diferente daquela apresentada ao usuário.

Se o cadastro for substituído ou removido durante a
confirmação, interrompa a operação com diagnóstico claro.

Considere uma estratégia simples de coordenação entre
operações modificadoras caso seja necessária.

Não mantenha bloqueios globais durante a espera por
entrada humana ou durante a execução de scripts.

Diferencie as garantias de concorrência entre processos
cooperativos do Rices das limitações envolvendo alterações
externas realizadas diretamente na biblioteca.

Não declare garantias superiores às efetivamente
implementadas e verificadas.

Preserve a proteção contra links simbólicos indevidos,
manipulação de caminhos e arquivos inseguros.

Preserve a compatibilidade com HOME contendo componentes
simbólicos já estabelecida no projeto.

## Arquitetura

Mantenha a estrutura atual sempre que suficiente.

A CLI deve permanecer responsável pela interação,
confirmação e apresentação dos diagnósticos.

O armazenamento deve permanecer responsável pela
validação, integridade, atualização e remoção.

Reutilize os mecanismos existentes quando apropriado.

Identifique oportunidades concretas para compartilhar
código entre add e update sem acoplar comportamentos
que possuem contratos diferentes.

Não introduza bancos de dados, frameworks, novas
dependências de execução ou abstrações especulativas.

Preserve a implementação de execução existente,
salvo necessidade concreta demonstrada por testes.

## Testes

Utilize exclusivamente diretórios temporários, ambientes
isolados e scripts sintéticos inofensivos.

Nunca utilize cadastros pessoais, arquivos reais do
usuário ou instaladores reais.

Implemente testes de comportamento e integração para:

### Update

- Atualização bem-sucedida.
- Preservação do nome.
- Preservação exata dos bytes.
- Atualização com conteúdo idêntico.
- Atualização após exclusão da origem anterior.
- Cadastro inexistente.
- Origem inexistente.
- Origem inválida.
- Nome inválido.
- Falha durante a preparação da nova cópia.
- Falha anterior à publicação.
- Preservação da versão anterior em caso de falha.
- Preservação das permissões.
- Leitura e execução da nova versão.
- Ausência de execução automática.
- Ausência de artefatos temporários visíveis.

### Remove

- Confirmação afirmativa.
- Variações válidas de maiúsculas e minúsculas.
- Recusa explícita.
- Enter.
- Resposta desconhecida.
- Fim da entrada.
- Interrupção.
- Cadastro inexistente.
- Nome inválido.
- Preservação do arquivo original.
- Preservação dos demais cadastros.
- Remoção do último cadastro.
- Consulta e execução após remoção.
- Preservação do cadastro em todos os cancelamentos.
- Exibição do nome e do aviso de irreversibilidade.

### Concorrência

- Leitura durante atualização.
- Execução iniciada antes da atualização.
- Execução iniciada antes da remoção.
- Atualizações concorrentes.
- Remoção concorrente com atualização.
- Substituição do cadastro durante a confirmação.

Prefira sincronização determinística nos testes de
concorrência em vez de depender de atrasos arbitrários.

### Jornada integrada

Valide uma jornada completa pela CLI instalada:

1. Cadastrar um script.
2. Apagar o arquivo original.
3. Listar o cadastro.
4. Consultar o conteúdo.
5. Executar a primeira versão.
6. Atualizar o cadastro.
7. Consultar e executar a segunda versão.
8. Solicitar a remoção e cancelar.
9. Confirmar que o cadastro permanece funcional.
10. Solicitar novamente e confirmar a remoção.
11. Verificar a ausência na listagem.
12. Verificar a falha esperada ao consultar,
    atualizar ou executar o cadastro removido.

Execute a suíte funcional consolidada.

Compare a cobertura com a referência anterior de
81 testes e 99% de cobertura combinada.

Não imponha percentuais arbitrários nem enfraqueça
testes para melhorar indicadores.

## Documentação

Atualize README, roadmap, contratos, mapa de
desenvolvimento, instruções afetadas e histórico
de prompts.

Documente os seis comandos funcionais do Rices,
incluindo exemplos, confirmações, comportamento
concorrente, códigos de retorno e limitações.

Registre decisões arquiteturais relevantes sem
duplicar desnecessariamente a documentação existente.

## Limites da entrega

Não implemente:

- Integração persistente com Bash.
- Alterações automáticas no .bashrc.
- Histórico de versões.
- Recuperação de scripts removidos.
- Backups automáticos.
- Grupos ou categorias.
- Sincronização remota.
- Interface gráfica.
- Distribuição pública.

## Conclusão

Faça commits locais incrementais utilizando Conventional
Commits em inglês, separando funcionalidades e
refatorações justificadas.

Preserve alterações locais alheias à tarefa.

Reutilize as soluções já documentadas para gerenciamento
de temporários e identificação das revisões nas métricas.

Utilize hashes completos nos anexos que os exigirem.

Apresente o relatório completo previsto pela metodologia,
incluindo decisões, garantias de concorrência, limitações,
testes, cobertura, commits e métricas.

Não execute git push.
