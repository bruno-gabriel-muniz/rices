Implemente o instalador Bash de produção do Rices,
utilizando os mecanismos de distribuição local já
validados.

A referência atual é o commit 9984ec4.

Consulte especialmente:

- AGENTS.md
- DOCS-AGENTS.md
- docs/instalacao.md
- docs/development/roadmap.md
- docs/development/contracts.md
- docs/development/portability.md
- scripts/build-wheel.py
- scripts/test_distribution.py

Siga integralmente a metodologia adotada no projeto.

Preserve o perfil misto e trabalhe individualmente.

Realize automaticamente as medições, checkpoints,
registro do pedido e commits locais incrementais.

Não execute git push.

## Objetivo

Disponibilizar um instalador Bash simples, seguro,
repetível e manutenível para o Rices.

O instalador deve permitir:

- Instalação.
- Diagnóstico.
- Atualização.
- Recuperação da versão anterior.
- Desinstalação.

A utilização cotidiana do Rices deve continuar
independente do instalador.

Não altere os comandos funcionais da CLI.

## 1. Interface aprovada

Disponibilize install.sh na raiz do repositório.

Implemente as seguintes chamadas:

bash install.sh install --env NAME --wheel FILE

bash install.sh update --env NAME --wheel FILE

bash install.sh check --env NAME

bash install.sh rollback --env NAME

bash install.sh uninstall --env NAME

bash install.sh --help

Permita selecionar opcionalmente o interpretador:

--python PATH

Documente os comandos e argumentos aceitos.

Rejeite comandos desconhecidos, argumentos ausentes,
opções incompatíveis e parâmetros duplicados ambíguos.

Utilize mensagens claras em inglês e documentação
para o usuário em português brasileiro.

Preserve o padrão de scripts pequenos, legíveis,
com funções de responsabilidade bem delimitada.

Utilize Bash como linguagem principal do instalador.

Reutilize o Python disponível quando necessário para
operações que sejam mais confiáveis através de sua
biblioteca padrão.

Não introduza dependências Python externas de execução
no Rices.

## 2. Restrições operacionais

O instalador deve operar exclusivamente no ambiente
Linux em que foi iniciado.

Não utilizar sudo.

Não instalar dependências globalmente.

Não modificar o Python do sistema.

Não criar, remover ou reconfigurar Distroboxes.

Não executar comandos do host a partir de uma Distrobox.

Não modificar automaticamente arquivos pessoais de
inicialização do shell.

Não alterar configurações do ASDF.

Não utilizar serviços permanentes ou processos em
segundo plano.

Não realizar downloads automáticos.

Não implementar instalação através de curl | bash.

Utilizar uma wheel local explicitamente fornecida
pelo usuário.

## 3. Identificação do ambiente

O argumento --env deve identificar explicitamente
uma instalação independente.

Exemplos:

bazzite-pc
ubuntu-dev
ubuntu-trabalho

Não dependa exclusivamente da detecção automática
da distribuição.

Permita múltiplas instalações em uma HOME compartilhada.

Defina e documente uma validação simples e restritiva
para identificadores.

Rejeite caminhos, travessia de diretórios, caracteres
de controle, nomes vazios, identificadores especiais
e entradas incompatíveis com a utilização pelo PATH.

Preserve o suporte a espaços no caminho da HOME.

Não transforme entradas fornecidas pelo usuário em
comandos de shell.

Não utilizar eval.

## 4. Estrutura da instalação

Utilize como raiz:

$HOME/.local/opt/rices/<identificador>/

Cada instalação deve possuir seu próprio ambiente
virtual e diretório de lançamento.

A estrutura recomendada é:

<identificador>/
    current -> <versão selecionada>
    <versão A>/
        bin/rices
        venv/
    <versão B>/
        bin/rices
        venv/

Os identificadores internos das versões podem ser
gerados automaticamente.

Não reutilize destrutivamente diretórios anteriores.

O caminho público estável deve ser:

$HOME/.local/opt/rices/<identificador>/current/bin

O diretório bin deve expor apenas o comando rices.

Não exponha o Python, pip ou demais executáveis da
venv dedicada através do PATH recomendado.

A biblioteca de scripts deve permanecer integralmente
independente da instalação.

Não altere XDG_DATA_HOME para instalar o aplicativo.

## 5. Integridade dos destinos

Antes de realizar alterações, valide os destinos
pertencentes ao instalador.

Considere:

- Proprietário.
- Permissões.
- Links simbólicos.
- Diretórios preexistentes.
- Destinos externos.
- Instalações incompletas.
- Arquivos desconhecidos.
- Operações concorrentes.
- HOME com componentes simbólicos legítimos.

Garanta uma estratégia de identificação dos recursos
criados pelo instalador.

Não considere a simples existência de um diretório
com nome esperado como prova de propriedade.

Não sobrescreva arquivos ou instalações alheias.

Reserve os destinos de maneira exclusiva.

Evite que duas operações concorrentes modifiquem
inconsistentemente o mesmo ambiente.

Não mantenha bloqueios durante espera por confirmação
humana sem necessidade.

Não utilize remoções recursivas indiscriminadas.

Interrompa operações destrutivas quando a identidade
ou integridade do destino não puder ser estabelecida.

## 6. Diagnóstico

Implemente:

bash install.sh check --env NAME

O diagnóstico deve ser somente leitura.

Verifique, quando aplicável:

- Ambiente Linux.
- Identificador.
- Diretório de instalação.
- Versão instalada.
- Interpretador Python selecionado.
- Compatibilidade com Python 3.11+.
- Disponibilidade de venv.
- Disponibilidade de pip ou mecanismo alternativo
  previamente validado.
- Permissões.
- Integridade do lançador.
- Integridade do link current.
- Importação do pacote.
- Disponibilidade do integration.bash.
- Disponibilidade de /proc/self/fd.
- Disponibilidade de mktemp e unlink.
- Condições de /tmp.
- Resolução do executável pelo PATH recebido.
- Existência de instalação anterior recuperável.

Diferencie requisitos fundamentais da CLI e requisitos
exclusivos da integração Bash.

Não declare uma instalação convencional inutilizável
apenas pela ausência de um requisito opcional do Bash.

Não afirme detectar aliases, funções ou estado interno
do shell pai quando essas informações não estiverem
disponíveis ao processo do instalador.

Forneça comandos de diagnóstico adicionais para o
usuário executar no terminal atual quando necessário.

## 7. Instalação

Implemente a instalação utilizando os procedimentos
já validados na etapa anterior.

Verifique a existência e compatibilidade da wheel
antes de publicar qualquer instalação.

Confira os metadados do pacote e o nome esperado.

Não confie exclusivamente no nome do arquivo.

Use ambiente virtual dedicado.

Instale a wheel sem consultar índices externos,
sem instalar dependências adicionais e sem alterar
o Python do sistema.

Considere os mecanismos já validados para ambientes
sem pip interno.

Após preparar a candidata, valide:

- Versão instalada.
- Importação do pacote.
- Entry point.
- rices --help.
- rices --init bash.
- Presença do recurso integration.bash.
- Funcionamento fora do checkout.

Não execute scripts cadastrados pelo usuário.

Somente disponibilize a instalação através de current
após todas as verificações necessárias.

Uma repetição com a mesma wheel e instalação íntegra
deve possuir comportamento previsível e documentado,
evitando duplicações desnecessárias.

Não substitua silenciosamente uma instalação existente
por meio do comando install.

## 8. Atualização

Implemente:

bash install.sh update --env NAME --wheel FILE

Exija uma instalação gerenciada existente.

Prepare a nova instalação em um diretório independente.

Não modifique diretamente a venv atualmente selecionada.

Valide integralmente a candidata antes de selecionar
a nova versão.

Utilize uma estratégia de substituição atômica do link
current quando suportada pelo mecanismo adotado.

Preserve a instalação anterior para recuperação.

Diferencie atomicidade da seleção, integridade da
instalação e durabilidade diante de queda de energia.

Uma falha anterior à seleção deve preservar a versão
anterior utilizável.

Não permita que uma atualização de um ambiente altere
a instalação de outro ambiente.

Preserve os scripts cadastrados independentemente
do modo.

Documente a necessidade de recarregar a integração
Bash quando aplicável.

## 9. Recuperação

Implemente:

bash install.sh rollback --env NAME

Permita selecionar a instalação anterior validada.

Antes da recuperação:

- Verifique sua identidade.
- Verifique a existência dos arquivos necessários.
- Verifique a disponibilidade do interpretador.
- Confirme que a instalação pertence ao ambiente
  informado.

Não restaure uma instalação inválida.

Quando nenhuma instalação anterior estiver disponível,
apresente um diagnóstico claro.

Preserve a biblioteca do usuário.

Não exija acesso à rede.

Não prometa recuperação de arquivos externos removidos,
interpretadores inexistentes ou ambientes corrompidos
que não possam ser recuperados.

## 10. Desinstalação

Implemente:

bash install.sh uninstall --env NAME

Identifique claramente a instalação selecionada,
seu destino e as versões gerenciadas.

Solicite confirmação afirmativa explícita antes
de qualquer remoção.

Enter, resposta negativa, interrupção e fim da entrada
devem cancelar a operação com segurança.

Preserve integralmente:

- Biblioteca de scripts.
- Cadastros convencionais.
- Cadastros persistentes.
- Outras instalações.
- Ambientes virtuais de outros projetos.
- Configurações pessoais.
- Arquivos de inicialização.
- Arquivos desconhecidos ou pertencentes ao usuário.

Remova exclusivamente recursos identificados e
verificados como pertencentes ao instalador.

Caso existam arquivos desconhecidos, preserve-os
e informe o motivo.

Não implemente opções de exclusão da biblioteca
ou confirmação automática nesta entrega.

Não reutilize procedimentos genéricos de limpeza
sobre diretórios não verificados.

## 11. Configuração voluntária

Após uma instalação bem-sucedida, apresente instruções
adequadas ao ambiente selecionado para disponibilizar
o comando pelo PATH.

Exemplo:

export PATH="$HOME/.local/opt/rices/bazzite-pc/current/bin:$PATH"

Apresente separadamente a ativação opcional da
integração Bash:

source <(rices --init bash)

Explique que o instalador executado como processo
filho não altera permanentemente o shell pai.

Não edite automaticamente o .bashrc.

Não modifique arquivos compartilhados entre Bazzite
e Distrobox para selecionar uma instalação global.

Documente como verificar a instalação efetivamente
selecionada no terminal.

## 12. Robustez e interrupções

Trate falhas e interrupções nas operações de:

- Criação de diretórios.
- Criação da venv.
- Instalação da wheel.
- Validação.
- Preparação do lançador.
- Seleção da instalação.
- Atualização.
- Recuperação.
- Desinstalação.

Preserve a instalação vigente durante falhas anteriores
à publicação.

Diferencie recursos temporários desta execução de
recursos preexistentes.

Não remova candidatos ou diretórios desconhecidos.

Evite ocultar erros relevantes durante a limpeza.

Documente resíduos possíveis após interrupções abruptas
e procedimentos seguros para recuperação.

## 13. Testes automatizados

Utilize exclusivamente instalações descartáveis,
diretórios temporários e HOME sintético.

Não instale permanentemente o Rices na máquina
do usuário.

Implemente testes automatizados que exercitem o
install.sh real incluindo:

- Ajuda e argumentos inválidos.
- Instalação convencional.
- Instalação com HOME contendo espaços.
- HOME com componente simbólico legítimo.
- Identificador inválido.
- Instalações independentes em HOME compartilhada.
- Wheel inexistente.
- Wheel inválida.
- Wheel incompatível.
- Pacote com nome incorreto.
- Ausência de dependências necessárias.
- Repetição da instalação.
- Destino ocupado.
- Conflito com links simbólicos.
- Atualização entre versões distintas.
- Atualização interrompida.
- Falha na validação da candidata.
- Recuperação da versão anterior.
- Recuperação indisponível.
- Cancelamento da desinstalação.
- Desinstalação confirmada.
- Preservação de arquivos desconhecidos.
- Preservação de instalações alheias.
- Preservação da biblioteca.
- Reinstalação.
- Ausência de alterações em arquivos pessoais.
- Operações concorrentes sobre o mesmo ambiente.
- Funcionamento offline.

Evite atrasos arbitrários em testes concorrentes.

Reutilize a infraestrutura de distribuição já existente.

## 14. Jornada completa

Valide a sequência:

1. Construir a wheel.
2. Instalar em um ambiente sintético.
3. Executar o diagnóstico.
4. Disponibilizar o comando pelo PATH.
5. Cadastrar um script convencional.
6. Cadastrar um script persistente.
7. Habilitar a integração Bash.
8. Executar os dois cadastros.
9. Criar uma segunda instalação independente.
10. Atualizar a primeira instalação.
11. Verificar a preservação dos dados.
12. Realizar rollback.
13. Verificar novamente as duas instalações.
14. Cancelar uma desinstalação.
15. Confirmar a desinstalação da primeira instalação.
16. Verificar a integridade da segunda instalação.
17. Reinstalar a primeira.
18. Verificar novamente todos os cadastros.

Utilize scripts sintéticos e uma venv descartável.

## 15. Manutenibilidade

Priorize funções pequenas e responsabilidades claras.

Evite estruturas genéricas de gerenciamento de pacotes,
frameworks de instalação e abstrações sem necessidade.

Mantenha o instalador independente do código funcional
instalado.

Quando necessário, utilize pequenos auxiliares Python
da biblioteca padrão para operações específicas.

Evite duplicar regras complexas em Bash e Python.

Não imponha um limite arbitrário de linhas.

Entretanto, justifique expansões relevantes de
complexidade e mantenha uma interface mínima.

Execute bash -n e ShellCheck quando disponíveis.

## 16. Documentação

Atualize:

- README.
- Guia de instalação.
- Roadmap.
- Matriz de portabilidade.
- Contratos de distribuição.
- Mapa de desenvolvimento.
- Histórico de pedidos.

O README deve apresentar o caminho recomendado de
instalação de maneira breve.

Mantenha detalhes de recuperação e diagnósticos em
documentação específica.

Diferencie funcionalidades disponíveis de limitações
e alternativas futuras.

## 17. Qualidade e metodologia

Utilize como referência:

- 217 testes funcionais.
- 4 testes de distribuição.
- 22 testes do coletor.
- 99,61% de cobertura Python.
- 530 linhas funcionais do produto.

Meça separadamente o tamanho e os testes do instalador.

Não misture a cobertura Python do produto com a
validação funcional do Bash.

Não repita desnecessariamente toda a matriz anterior
quando os artefatos e comportamentos não forem afetados.

Preserve medições automáticas e checkpoints conforme
a metodologia.

## 18. Limites

Não implemente:

- Atualização automática.
- Downloads automáticos.
- Publicação no PyPI.
- GitHub Releases.
- Criação de tags.
- Alterações automáticas no .bashrc.
- Novos comandos no executável rices.
- Sincronização remota.
- Alterações no protocolo Bash.
- Exclusão da biblioteca de scripts.
- Instalações globais.

Não altere a licença ou atribua uma licença inexistente.

## 19. Conclusão

Faça commits incrementais em inglês utilizando
Conventional Commits.

Separe funcionalidades, correções e documentação
conforme a metodologia.

Apresente o relatório completo previsto pelo projeto.

Inclua:

- Arquitetura adotada pelo instalador.
- Interface final.
- Procedimento de instalação.
- Procedimento de atualização e recuperação.
- Garantias e limitações.
- Resultados dos testes.
- Jornada completa.
- Quantidade de linhas funcionais do instalador.
- Espaço ocupado por uma instalação real.
- Espaço adicional necessário durante atualização.
- Dependências operacionais.
- Métricas e commits.

Não execute git push.
