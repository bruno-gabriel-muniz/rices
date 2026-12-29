Implemente os dois últimos incrementos da arquitetura
Bash v1 do Rices.

A referência da implementação atual é o commit 5d579e1.

Consulte as instruções aplicáveis e, especialmente:

- docs/development/bash.md
- docs/development/bash-experiments.md
- docs/development/contracts.md
- docs/development/roadmap.md

Siga integralmente a metodologia adotada no repositório.

Preserve o perfil misto e trabalhe individualmente.

Realize automaticamente as medições, checkpoints,
registro do pedido e commits locais incrementais.

Não execute git push.

## Objetivo

Concluir a integração persistente e voluntária com Bash.

Implemente:

1. Despacho integrado e função Bash.
2. Transporte integralmente validado.
3. Ativação voluntária através de rices --init bash.
4. Jornada completa com projeto e ambiente virtual.
5. Validação consolidada e documentação de uso.

Preserve todas as funcionalidades e garantias aprovadas
nas entregas anteriores.

## Experiência pretendida

O usuário deve poder executar:

source <(rices --init bash)

Cadastrar um script persistente:

rices add --shell jokertask ./jokertask.sh

E posteriormente executar:

rices jokertask

Após o retorno, o mesmo Bash deve permanecer no diretório
selecionado pelo script, com o ambiente virtual ativado
e as alterações legítimas de ambiente preservadas.

## Decisões arquiteturais aprovadas

Implemente a arquitetura v1 documentada no projeto.

Estão aprovados:

- Função Bash carregada voluntariamente.
- Emissão da integração pela própria CLI.
- Seleção única do cadastro e de sua versão.
- Reutilização das interfaces internas existentes.
- Protocolo interno versionado de despacho.
- Canal privado independente de stdin, stdout e stderr.
- Arquivo temporário privado previamente desvinculado.
- Validação integral da entrega antes de source.
- Seleção explícita entre execução comum e persistente.
- Preservação da execução convencional por execv.
- Ausência de eval.
- Ausência de alterações automáticas em arquivos pessoais.

Os descritores fixos 8 e 9 e as dependências operacionais
mktemp e unlink são aceitáveis conforme a proposta,
desde que suas limitações sejam verificadas e documentadas.

Antes de consolidar essa escolha, avalie brevemente se
descritores alocados dinamicamente oferecem benefício
concreto sem introduzir complexidade desproporcional.

Não reabra toda a investigação arquitetural.

## 1. Inicialização

Implemente:

rices --init bash

O comando deve emitir exclusivamente a integração Bash
necessária ao carregamento voluntário da função.

Permita:

source <(rices --init bash)

A inicialização deve ser repetível e não acumular
funções redundantes, descritores ou estado temporário.

Preserve o cadastro válido chamado init.

Preserve a ajuda da CLI e o comportamento dos seis
comandos existentes.

Não modifique automaticamente:

- .bashrc
- .bash_profile
- .profile
- Configurações globais.
- Inicialização de Distroboxes.
- Arquivos pessoais do usuário.

Não introduza serviços permanentes ou processos em
segundo plano.

## 2. Função Bash

A função deve manter a interface:

rices NAME [ARG ...]

Encaminhe os comandos administrativos e as opções da
CLI ao executável real sem provocar recursão.

Preserve a distinção entre:

rices --help
rices example --help

Mantenha a classificação dos comandos consistente com
a implementação Python.

Preserve nomes, argumentos vazios, espaços, caracteres
especiais, tabulações permitidas em argumentos e
argumentos semelhantes a opções.

Não interprete nomes ou argumentos como código.

Não utilize eval.

Evite colisões entre variáveis internas da integração
e variáveis dos scripts ou do usuário.

Não mantenha variáveis locais internas desnecessárias
em escopo durante o source.

Preserve os argumentos posicionais externos do chamador.

Considere chamadas aninhadas, inicializações repetidas,
alterações legítimas de PATH e execução dentro de funções.

## 3. Despacho Python

Reutilize, conforme aplicável:

- storage.select()
- storage.Selection
- execution.run_selected()
- content.interpreter_for()
- content.validate_shell()

Não realize uma consulta de modo seguida de uma nova
seleção independente por nome.

A seleção deve fornecer conjuntamente o modo, o arquivo
validado e a versão correspondente.

Não mantenha bloqueios durante a execução ou durante
a transferência prolongada de conteúdo.

Preserve os mecanismos de integridade, concorrência,
compatibilidade e armazenamento existentes.

Não altere o formato persistente da biblioteca.

## 4. Execução convencional

Quando o cadastro estiver no modo exec, preserve:

- Estratégia de execução existente.
- Interpretador.
- Diretório de trabalho.
- Variáveis de ambiente.
- Entrada padrão.
- Saída padrão.
- Saída de erros.
- Comportamento interativo.
- Argumentos.
- Sinais.
- Estado de retorno original.

Não reserve códigos de retorno pertencentes aos scripts
para transportar informações de controle.

Não interprete stdout ou stderr dos scripts para
determinar seu modo.

Não permita que os processos convencionais herdem
desnecessariamente o canal privado da integração.

A execução convencional deve continuar funcionando
sem a função Bash habilitada.

## 5. Transporte persistente

Implemente o protocolo aprovado em bash.md.

Garanta que a entrega do conteúdo esteja integralmente
concluída e validada antes de qualquer interpretação
por source.

O Bash não deve executar um prefixo válido de uma
transferência que tenha falhado.

Não utilize diretamente:

source <(rices read NAME)

Não utilize substituição de comando para armazenar
o conteúdo completo do script.

Não utilize stdin para transportar o script.

Não execute uma segunda busca pelo cadastro após
selecionar sua versão.

Garanta que os bytes entregues para execução sejam
exatamente os bytes submetidos à validação persistente,
desconsiderando exclusivamente o cabeçalho do protocolo.

Evite validar uma leitura e transportar outra leitura
independente e potencialmente divergente.

Verifique:

- Integridade do canal privado.
- Identificação e versão do protocolo.
- Conclusão bem-sucedida do produtor.
- Escritas completas.
- Conteúdo integral.
- Limites e validações do shebang.
- Ausência de NUL em qualquer posição.
- Falhas de abertura, leitura e escrita.
- Falhas de fechamento relevantes.
- Interrupções durante a preparação.

Uma falha anterior ao source deve impedir integralmente
a interpretação do conteúdo recebido.

Não prometa reversão de efeitos produzidos após o início
da execução do próprio script.

## 6. Recursos e descritores

Utilize recursos temporários privados e exclusivos.

Garanta permissões restritas e desvinculação conforme
o protocolo aprovado.

Evite vazamentos de arquivos temporários e descritores
nos fluxos normais e nos erros recuperáveis.

Verifique o comportamento quando os descritores escolhidos
já estiverem ocupados pelo Bash chamador.

Teste a restauração dos descritores após retorno normal,
erro e execução aninhada.

Preserve stdin, stdout e stderr do usuário.

Documente as limitações relacionadas a descritores
herdados por descendentes.

Se a integração depender de mktemp e unlink, verifique
suas condições de disponibilidade e apresente diagnósticos
acionáveis quando necessário.

Não introduza novas dependências Python de execução.

## 7. Comportamento do Bash

Valide a integração considerando:

- return.
- exit.
- set -e.
- set -u.
- pipefail.
- nocasematch.
- Variáveis readonly.
- Traps.
- Alterações de PATH.
- Definição de funções.
- Mudanças de diretório.
- Argumentos posicionais.
- Execuções aninhadas.
- Interrupções por Ctrl+C.

Diferencie falhas produzidas pela integração dos efeitos
legítimos de um script executado no Bash atual.

Não remova permanentemente opções, traps ou configurações
do usuário para simplificar o funcionamento da integração.

Não tente impedir arbitrariamente alterações que façam
parte do propósito de um cadastro persistente.

Documente os comportamentos que dependem da semântica
do Bash e os limites da integração.

## 8. Jornada principal obrigatória

Utilize a CLI efetivamente instalada em um ambiente
temporário.

Prepare:

- HOME e XDG isolados.
- Um projeto sintético.
- Um ambiente virtual Python real e descartável.
- Um script convencional.
- Um script persistente.

Inicie Bash sem carregar configurações pessoais:

bash --noprofile --norc

Na mesma sessão:

1. Registre o diretório e o ambiente iniciais.
2. Execute o cadastro convencional.
3. Confirme que o ambiente do Bash pai permaneceu intacto.
4. Tente executar o persistente sem integração.
5. Confirme a recusa segura e o diagnóstico de ativação.
6. Carregue a função com rices --init bash.
7. Execute o cadastro persistente.
8. Confirme que PWD aponta para o projeto.
9. Confirme que VIRTUAL_ENV aponta para a venv.
10. Confirme que command -v python seleciona o Python
    do ambiente virtual.
11. Confirme a persistência de uma variável exportada.
12. Confirme a persistência de uma função definida
    pelo script.
13. Execute novamente um cadastro convencional.
14. Confirme que o ambiente ativado permanece intacto.
15. Desative a venv e confira o resultado.

Verifique cada resultado de maneira independente.

Não aceite como evidência de persistência um teste que
observe somente o estado interno de um processo filho.

## 9. Testes de integração e regressão

Implemente testes automatizados para os cenários
documentados nos experimentos arquiteturais.

Inclua:

- Inicialização e inicialização repetida.
- Cadastro init.
- Scripts comuns e persistentes.
- Argumentos vazios e com espaços.
- Argumentos contendo caracteres especiais.
- Leitura de stdin.
- stdout binário de scripts convencionais.
- Separação entre dados e controle.
- Propagação dos retornos 0, 1, 2, 7, 126, 127 e 130.
- Ctrl+C em pseudoterminal.
- Interrupção antes do source.
- Falha após transferência parcial.
- Cabeçalho inválido ou truncado.
- Falha de criação do temporário.
- Falha de desvinculação.
- Falha de escrita.
- Arquivo sem quebra de linha final.
- Script maior que a capacidade de um pipe.
- Ocupação prévia dos descritores.
- Execuções aninhadas.
- Atualização após seleção da versão.
- Remoção após seleção da versão.
- Conflitos entre modos.
- Preservação dos comandos administrativos.
- Ausência de alterações em arquivos de inicialização.

Utilize sincronização determinística nos testes de
concorrência.

Execute somente scripts sintéticos e inofensivos.

Não utilize scripts pessoais ou ambientes reais
do usuário.

## 10. Desempenho

Realize uma medição simples e reproduzível da sobrecarga
introduzida pela integração.

Compare, quando viável:

- Execução direta de um script mínimo.
- Execução convencional pelo Rices sem integração.
- Execução convencional com integração.
- Execução persistente com integração.

Utilize repetições suficientes para apresentar uma
mediana útil e informe as condições da medição.

Separe o custo da inicialização do custo por chamada.

Não imponha limites arbitrários de desempenho.

Não introduza otimizações especulativas nem dependências
permanentes de benchmark.

## 11. Qualidade e documentação

Registre a referência anterior de testes e cobertura.

A última entrega registrou:

- 160 testes funcionais aprovados.
- 99,54% de cobertura combinada.
- 393 linhas funcionais de produção.

Execute a suíte consolidada e os testes aplicáveis
da metodologia.

Diferencie a cobertura Python da validação funcional
do código Bash.

Não apresente a cobertura Python como cobertura integral
da integração Bash.

Utilize bash -n e ShellCheck quando disponível e
aplicável, sem instalar dependências globais.

Atualize:

- README.
- Contratos.
- Arquitetura Bash.
- Roadmap.
- Jornadas de utilização.
- Mapa de desenvolvimento.
- Histórico dos pedidos.

Inclua instruções claras de ativação, uso e desativação
da integração.

Explique a diferença entre scripts convencionais e
persistentes, os privilégios concedidos e as limitações
do modo shell.

Inclua um exemplo reproduzível de ativação de ambiente
virtual utilizando um projeto temporário.

## 12. Limites

Não implemente:

- Modificação automática do .bashrc.
- Integração com Zsh ou Fish.
- Conversão entre modos.
- Novos mecanismos de armazenamento.
- Distribuição pública.
- Instaladores de produção.
- Histórico de versões.
- Sincronização remota.
- Novos recursos sem relação com esta entrega.

Preserve os contratos aprovados.

Caso seja necessária uma mudança pública incompatível,
siga o procedimento de aprovação do projeto e continue
as atividades independentes.

## 13. Conclusão

Faça commits locais incrementais utilizando Conventional
Commits em inglês.

Não agrupe toda a implementação em um único commit.

Inclua testes e documentação correspondentes a cada
incremento coerente.

Apresente o relatório completo da metodologia.

Informe separadamente:

- Resultado da jornada principal.
- Garantias implementadas.
- Limitações verificadas.
- Falhas encontradas e corrigidas.
- Testes Python e Bash.
- Cobertura Python.
- Medições de desempenho.
- Evolução das linhas funcionais por módulo.
- Dependências operacionais da integração.
- Consumo de contexto.
- Commits e estado final do Git.

Utilize hashes completos nos anexos das métricas e
reutilize os procedimentos de recuperação já documentados.

Não execute git push.
