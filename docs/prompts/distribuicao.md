Implemente e valide o ciclo de distribuição local
do Rices utilizando wheel e ambiente virtual dedicado
por ambiente Linux.

A referência atual é o commit 80d8e93.

Consulte os contratos, roadmap, matriz de portabilidade,
instruções aplicáveis e documentação vigente.

Siga integralmente a metodologia adotada no projeto.

Preserve o perfil misto e trabalhe individualmente.

Realize automaticamente as medições, checkpoints,
registro do pedido e commits locais incrementais.

Não execute git push.

## Objetivo

Disponibilizar um procedimento reproduzível, testado
e documentado para:

- Construir o pacote do Rices.
- Instalar uma wheel em ambiente virtual dedicado.
- Disponibilizar o comando rices pelo PATH.
- Atualizar uma instalação existente.
- Recuperar uma instalação com problemas.
- Desinstalar o aplicativo.
- Preservar integralmente os scripts cadastrados.

Esta entrega deve estabelecer os mecanismos que serão
utilizados posteriormente pelo instalador automatizado.

Não implemente ainda o instalador Bash de produção.

## Decisões aprovadas

- Wheel como artefato principal de distribuição.
- Ambiente virtual dedicado ao Rices.
- Instalação restrita ao usuário.
- Instalações independentes por ambiente Linux.
- Possibilidade de compartilhar a biblioteca de scripts.
- Preservação do formato de armazenamento atual.
- Preservação do protocolo Bash v1.
- Ausência de dependências Python externas de execução.
- Ausência de alterações automáticas na inicialização
  do shell.
- Ausência de instalação global e de sudo.

Preserve a versão mínima Python 3.11.

## 1. Evidência adicional de portabilidade

Uma investigação externa reproduziu o comportamento
pop_var_context também no Bash 5.2.37, em Debian 13,
sem utilização do Rices.

Foram experimentados:

- builtin source.
- source.
- command source.
- Ponto.

Todos apresentaram as mensagens adicionais com set -e
e um arquivo carregado contendo false, preservando o
retorno 1.

Registre essa evidência como fornecida externamente.

Não atribua a ela uma execução integral da suíte.

Preserve a implementação atual e a asserção correspondente.

Não suprima stderr nem altere a semântica de errexit
para contornar a incompatibilidade.

Documente a limitação nas revisões comprovadas do
Bash 5.2 sem generalizar para versões não verificadas.

## 2. Empacotamento

Revise o pyproject.toml e os metadados necessários
para uma distribuição Python local consistente.

Verifique, conforme aplicável:

- Nome.
- Versão.
- Descrição.
- README.
- Licença existente.
- Compatibilidade Python.
- Requisitos Linux.
- Dependências.
- Entry point.
- Inclusão do integration.bash.
- Inclusão de recursos necessários.
- Exclusão de artefatos de desenvolvimento indevidos.

Não invente autoria, licença ou informações ausentes.

Não altere a licença do projeto.

Preserve as atribuições de terceiros existentes.

Não publique o pacote nem reserve nomes em serviços
externos.

Mantenha a versão de desenvolvimento atual, salvo
necessidade técnica demonstrada.

## 3. Construção da distribuição

Disponibilize uma forma simples e reproduzível de
construir a wheel a partir do repositório.

Prefira ferramentas convencionais de empacotamento
Python e aproveite a configuração existente.

Diferencie dependências de construção, desenvolvimento
e execução.

Quando útil, disponibilize um script pequeno para
construção local utilizando as convenções do projeto.

Não introduza um sistema de build complexo.

Verifique o conteúdo efetivamente empacotado.

Confirme que não estejam incluídos indevidamente:

- Métricas privadas.
- Checkpoints.
- Ambientes virtuais.
- Scripts pessoais.
- Arquivos temporários.
- Credenciais.
- Configurações privadas dos agentes.
- Histórico de desenvolvimento desnecessário.

Valide a wheel produzida fora do checkout, evitando
importações acidentais do código-fonte local.

## 4. Instalação isolada

Valide uma instalação por usuário em ambiente virtual
dedicado exclusivamente ao Rices.

A utilização cotidiana do comando rices não deve exigir
a ativação manual da venv do próprio Rices.

Considere ambientes nos quais:

- Python está disponível pelo sistema.
- Python está disponível através do ASDF.
- pip está indisponível.
- ensurepip está indisponível.
- Uma venv de outro projeto já está ativa.
- O ambiente possui uma versão diferente de Python.
- O diretório de instalação contém espaços.

Não modifique o Python do sistema.

Não instale dependências globalmente.

Não utilize sudo.

Não altere ambientes virtuais de outros projetos.

Apresente diagnósticos acionáveis quando os requisitos
necessários não forem satisfeitos.

## 5. Separação entre Bazzite e Distrobox

Considere explicitamente que o Bazzite e a Distrobox
Ubuntu podem compartilhar HOME e XDG_DATA_HOME.

A biblioteca de scripts pode ser compartilhada.

Os executáveis e ambientes virtuais devem permanecer
independentes.

Evite que duas instalações concorram pelo mesmo
lançador em ~/.local/bin/rices.

Avalie uma estrutura de instalação por ambiente,
por exemplo:

~/.local/opt/rices/<identificador>/venv/

O caminho é uma proposta de referência.

Defina uma estratégia simples para selecionar e
documentar o identificador do ambiente.

Evite presumir que o nome da distribuição seja único,
pois podem existir várias Distroboxes Ubuntu.

Evite mecanismos frágeis de detecção automática quando
um identificador explícito for suficiente.

Não execute automaticamente comandos do host a partir
da Distrobox.

Não crie, remova ou reconfigure Distroboxes.

Respeite as autorizações existentes sobre ambientes
disponíveis.

Quando não houver acesso adequado a um ambiente real,
utilize simulações isoladas e registre a limitação.

## 6. Disponibilização pelo PATH

Valide o uso do executável instalado:

- Fora do repositório.
- Em diretórios contendo espaços.
- Com uma venv de outro projeto ativada.
- Com outro executável de mesmo nome no PATH.
- Com a integração Bash carregada.
- Sem a integração Bash.
- Após mudanças no PATH.
- Após instalação e atualização.
- Após a inicialização de um novo Bash.

Considere o cache de resolução de comandos do Bash,
funções existentes, aliases e colisões de executáveis.

Documente como identificar qual instalação está sendo
utilizada.

Não sobrescreva silenciosamente executáveis, links,
funções ou arquivos pertencentes ao usuário.

Não altere automaticamente .bashrc, .profile ou outros
arquivos de inicialização.

## 7. Atualização

Valide uma atualização real entre dois artefatos
distinguíveis em ambiente descartável.

Utilize versões locais de teste ou outra estratégia
isolada sem modificar indevidamente o histórico ou
a versão oficial do projeto.

Comprove que a atualização:

- Disponibiliza a versão pretendida.
- Preserva scripts convencionais.
- Preserva scripts persistentes.
- Preserva bytes, nomes e permissões.
- Preserva o modo dos cadastros.
- Não executa automaticamente scripts cadastrados.
- Não modifica arquivos de inicialização.
- Não interfere nas instalações de outros ambientes.

Considere atualização com uma função Bash anterior
carregada na sessão atual.

Documente quando for necessário iniciar um novo Bash
ou descarregar e recarregar a integração.

Avalie o comportamento diante de falhas durante
a atualização.

Não declare atualização atômica ou recuperação
automática sem comprovação.

Documente uma estratégia de recuperação reproduzível.

## 8. Desinstalação

Disponibilize um procedimento claro de desinstalação
do aplicativo instalado.

A desinstalação deve preservar:

- Biblioteca de scripts.
- Cadastros convencionais.
- Cadastros persistentes.
- Instalações de outros ambientes.
- Ambientes virtuais de projetos.
- Arquivos de inicialização do shell.
- Arquivos pessoais.

Não implemente remoção automática dos dados do usuário.

Não utilize procedimentos de limpeza genérica ou
baseados em caminhos ambíguos.

Valide a reinstalação após a desinstalação e confirme
que os cadastros anteriores voltam a estar disponíveis.

## 9. Jornada completa de distribuição

Utilize diretórios temporários, HOME sintético e XDG
isolado.

Valide automaticamente a seguinte jornada:

1. Construir a wheel.
2. Criar uma instalação descartável.
3. Instalar o Rices.
4. Disponibilizar o comando pelo PATH.
5. Executar rices --help fora do checkout.
6. Cadastrar um script convencional.
7. Cadastrar um script persistente.
8. Remover as origens sintéticas.
9. Verificar os conteúdos armazenados.
10. Executar o script convencional.
11. Habilitar a integração Bash.
12. Executar o cadastro persistente.
13. Confirmar a ativação de uma venv real.
14. Atualizar a instalação.
15. Confirmar a preservação dos cadastros.
16. Desinstalar o aplicativo.
17. Confirmar a preservação da biblioteca.
18. Reinstalar o aplicativo.
19. Confirmar os cadastros e a execução novamente.
20. Verificar a ausência de alterações nos arquivos
    de inicialização e instalações alheias.

Considere uma segunda instalação independente
compartilhando os mesmos dados.

Valide que atualizar ou remover uma instalação
não inutiliza a outra.

## 10. Cenários de falha

Teste, quando aplicável:

- Wheel inexistente.
- Wheel inválida.
- Recurso Bash ausente.
- Python incompatível.
- Destino sem permissão.
- Ambiente virtual incompleto.
- Destino preexistente não pertencente ao Rices.
- Conflito de executável no PATH.
- Interpretador da instalação removido.
- Atualização interrompida.
- Falha de instalação.
- Reinstalação.
- Ausência de acesso à rede quando houver wheel
  e ferramentas locais suficientes.

Preserve dados e instalações anteriores em todos os
cenários que comportem essa garantia.

## 11. Documentação

Crie ou adapte o guia de instalação e distribuição.

Priorize uma experiência simples para o usuário final.

Inclua:

- Requisitos.
- Construção local.
- Instalação por wheel.
- Instalação isolada por ambiente.
- Configuração voluntária do PATH.
- Ativação opcional da integração Bash.
- Atualização.
- Recuperação.
- Desinstalação.
- Reinstalação.
- Preservação da biblioteca.
- Orientações para Bazzite e Distrobox.
- Diagnóstico de conflitos e dependências.

Separe o caminho recomendado das alternativas avançadas.

Mantenha o README conciso, direcionando detalhes
para documentos específicos.

Atualize contratos, roadmap, mapa de desenvolvimento
e histórico de pedidos conforme necessário.

## 12. Qualidade e metodologia

Utilize como referência:

- 217 testes funcionais.
- 99,61% de cobertura Python.
- 530 linhas funcionais de produção.

Execute os testes relevantes e a validação consolidada
no ambiente principal.

Não repita integralmente a matriz das cinco versões
de Python sem uma alteração que justifique a repetição.

Reutilize evidências válidas da etapa anterior.

Diferencie testes de distribuição, testes funcionais
do produto e testes do coletor.

Não introduza dependências Python externas de execução.

Preserve as medições automáticas, registrando lacunas
e evitando dupla contagem.

## 13. Limites

Não implemente nesta entrega:

- Instalador Bash de produção.
- Atualizador automático.
- Novos comandos funcionais.
- Novos modos de execução.
- Alterações no protocolo Bash.
- Alterações automáticas no shell do usuário.
- Publicação no PyPI.
- GitHub Releases.
- Criação de tags de lançamento.
- Distribuição pública.

Não instale permanentemente o Rices na máquina
do usuário durante os testes.

## 14. Conclusão

Faça commits locais incrementais utilizando Conventional
Commits em inglês.

Preserve alterações locais alheias à tarefa.

Apresente o relatório completo previsto pela metodologia.

Inclua:

- Estratégia de distribuição implementada.
- Conteúdo e tamanho da wheel.
- Requisitos de construção e execução.
- Procedimento de instalação.
- Resultado da jornada completa.
- Garantias de atualização e desinstalação.
- Limitações verificadas.
- Falhas e correções.
- Testes e cobertura.
- Evolução das linhas funcionais.
- Métricas e commits.
- Recomendação para o instalador Bash da próxima etapa.

Não execute git push.
