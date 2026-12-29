Realize a validação de portabilidade e compatibilidade
do Rices antes da etapa de distribuição.

A referência atual é o commit 2ab727c.

Siga integralmente a metodologia adotada no repositório,
preservando os contratos públicos, o perfil misto e as
decisões arquiteturais existentes.

Trabalhe individualmente.

Realize automaticamente as medições, checkpoints,
registro do pedido e commits locais incrementais.

Não execute git push.

## Objetivo

Verificar a compatibilidade real do Rices com diferentes
ambientes Linux, versões de Python, versões de Bash e
configurações de armazenamento.

Priorize os ambientes utilizados pelo autor:

- Bazzite KDE.
- Distrobox com Ubuntu 24.04.
- HOME compartilhado entre ambientes.
- Bash como shell interativo.
- Python instalado pelo sistema ou gerenciado pelo ASDF.

Não presuma a disponibilidade desses ambientes.

Diferencie evidências obtidas em ambientes reais,
simulações isoladas e compatibilidade inferida pela
inspeção do código.

## 1. Diagnóstico inicial

Identifique o ambiente em que o Codex está sendo
executado.

Verifique, quando disponíveis:

- Distribuição Linux.
- Arquitetura.
- Versões do Python.
- Versões do Bash.
- Ambiente de virtualização ou contêiner.
- Disponibilidade de ambientes Distrobox existentes.
- Sistema de arquivos.
- Resolução de HOME e XDG_DATA_HOME.
- Disponibilidade de /proc/self/fd.
- Características de /tmp.
- Disponibilidade de mktemp e unlink.
- Disponibilidade de ShellCheck.
- Ferramentas de empacotamento Python.

Não exponha informações pessoais desnecessárias.

Não altere configurações globais, permissões do sistema,
arquivos de inicialização ou ambientes pessoais.

Não utilize sudo.

Não crie, remova ou reconfigure Distroboxes.

Não instale dependências globalmente.

Utilize instalações e ambientes temporários isolados
quando necessário e permitido.

## 2. Evidência externa existente

Uma validação independente do commit 2ab727c foi
realizada em Debian 13, Python 3.12.16 e Bash 5.2.37.

A construção da wheel, instalação, cadastro convencional,
cadastro persistente, listagem e jornada com uma venv
real foram aprovadas em ambiente isolado com /tmp 1777.

Em um ambiente com /tmp 0755, a integração recusou a
execução conforme a restrição atualmente implementada.

Considere essas informações como evidências externas
fornecidas pelo autor, distinguindo-as das verificações
realizadas nesta sessão.

Não atribua a esse experimento a execução da suíte
funcional completa.

## 3. Compatibilidade Python

A versão mínima declarada é Python 3.11.

Valide as versões disponíveis, priorizando:

- Python 3.11.
- Python 3.12.
- Python 3.13.
- Python 3.14.
- Python 3.15.

Não exija a instalação de todas as versões para
concluir a tarefa.

Utilize interpretadores existentes e ambientes isolados
quando viáveis.

Verifique:

- Construção da wheel.
- Instalação em venv descartável.
- Importação dos módulos.
- Execução da CLI fora do checkout.
- Testes funcionais.
- Inclusão do integration.bash no pacote.
- Ausência de dependências Python externas de execução.

Não aumente a versão mínima apenas para evitar uma
incompatibilidade potencialmente corrigível.

Diferencie falhas do produto de incompatibilidades das
ferramentas de desenvolvimento.

## 4. Compatibilidade Bash

Investigue a versão mínima efetivamente necessária
para a integração implementada.

Priorize a validação das versões disponíveis de Bash,
especialmente 5.2 e 5.3.

Verifique:

- Inicialização voluntária.
- Inicialização repetida.
- Desativação da função.
- Execução convencional.
- Execução persistente.
- Persistência de PWD.
- Ativação de ambiente virtual.
- Persistência de variáveis.
- Argumentos posicionais.
- Descritores previamente ocupados.
- Execuções aninhadas.
- Interrupções.
- Opções de shell relevantes.

Execute bash -n.

Execute ShellCheck quando disponível.

Analise os avisos individualmente e evite supressões
genéricas.

Não altere comportamentos corretos exclusivamente
para satisfazer uma análise estática.

## 5. Bazzite e Distrobox

Valide o funcionamento em ambientes disponíveis,
respeitando suas fronteiras.

Considere o compartilhamento de HOME e a possibilidade
de diferentes instalações do Rices utilizarem a mesma
biblioteca.

Utilize exclusivamente dados sintéticos em diretórios
temporários.

Teste, quando viável:

- HOME físico.
- HOME com componentes simbólicos.
- XDG_DATA_HOME compartilhado.
- XDG_DATA_HOME independente.
- Mesmo cadastro visível em dois ambientes.
- Cadastro criado em um ambiente e consultado no outro.
- Atualização observada pelo segundo ambiente.
- Remoção observada pelo segundo ambiente.
- Execução utilizando o interpretador do ambiente
  em que o Rices foi chamado.
- Disponibilidade diferente de interpretadores.
- Caminhos existentes em apenas um ambiente.
- Resolução de permissões e identidade do proprietário.
- Inicialização com diferentes configurações de PATH.
- Execução com uma venv previamente ativada.

Não execute scripts pessoais.

Não chame automaticamente aplicações do host a partir
de uma Distrobox nem execute comandos em outra caixa
sem autorização correspondente.

Se não houver acesso adequado aos ambientes reais,
implemente uma simulação isolada dos contratos
compartilhados e documente suas limitações.

Disponibilize uma verificação reproduzível para execução
posterior nos ambientes reais quando necessário.

## 6. Armazenamento e dependências Linux

Verifique os requisitos atuais de:

- O_TMPFILE.
- flock.
- Links físicos.
- /proc/self/fd.
- Permissões Unix.
- Sistema de arquivos sensível à caixa.
- Diretórios privados.
- Dependências do transporte Bash.

Valide os diagnósticos quando algum recurso estiver
indisponível.

Considere diferentes sistemas de arquivos disponíveis
sem modificar montagens reais ou configurações
globais.

Preserve as garantias de atomicidade e integridade.

Não introduza mecanismos de fallback que enfraqueçam
silenciosamente essas garantias.

## 7. Diretório temporário

Avalie a política atual de confiança em /tmp.

Investigue a diferença entre:

- /tmp convencional com modo 1777.
- Diretório temporário privado.
- Diretório temporário indisponível.
- Diretório sem permissões suficientes.
- Ausência de sticky bit.
- Variável TMPDIR personalizada.

Avalie se a política atual é suficiente e proporcional
ao ambiente de utilização pretendido.

Não remova verificações de integridade apenas para
expandir a compatibilidade.

Não altere permissões de /tmp.

Caso identifique uma alternativa que amplie a
compatibilidade sem reduzir garantias, documente os
trade-offs e respeite o procedimento de aprovação
de mudanças contratuais.

## 8. Correções

Corrija incompatibilidades concretas dentro dos
contratos já aprovados.

Antes de corrigir um defeito reproduzível, registre
um teste de regressão que demonstre a falha.

Evite refatorações amplas e mudanças arquiteturais
baseadas apenas em possibilidades hipotéticas.

Preserve o formato de armazenamento e o protocolo Bash.

Quando uma correção exigir alteração de contrato
público, apresente a proposta e prossiga com as
atividades independentes.

## 9. Matriz de compatibilidade

Produza uma matriz de compatibilidade versionada na
documentação de desenvolvimento.

Diferencie explicitamente:

- Verificado integralmente.
- Jornada funcional verificada.
- Verificado parcialmente.
- Simulado.
- Inspecionado sem execução.
- Não verificado.
- Incompatibilidade confirmada.

Registre ambiente, versões, revisão testada, método,
resultado e limitações.

Não apresente compatibilidade presumida como comprovada.

Inclua orientações práticas para Bazzite e Distrobox
na documentação destinada ao usuário.

## 10. Preparação da distribuição

Avalie brevemente as alternativas:

- Wheel.
- pipx.
- uv tool.
- Ambiente virtual dedicado.
- Instalador Bash opcional.

Considere:

- Facilidade de instalação.
- Isolamento das dependências.
- Atualização.
- Desinstalação.
- Preservação dos cadastros.
- Compatibilidade com Bazzite.
- Compatibilidade com Distrobox.
- Disponibilidade do comando no PATH.
- Manutenção do projeto.

Apresente uma recomendação fundamentada para a
próxima entrega.

Não implemente ainda o instalador de produção.

## 11. Validação e metodologia

Registre a referência atual:

- 215 testes funcionais.
- 99,61% de cobertura Python.
- 525 linhas funcionais de produção.
- 459 linhas Python.
- 66 linhas Bash.

Execute as verificações relevantes para cada mudança.

Consolide a suíte funcional no ambiente principal e
evite repetir verificações válidas sobre os mesmos
artefatos sem necessidade.

Preserve a distinção entre cobertura Python e validação
funcional Bash.

Atualize documentação, roadmap, mapa de desenvolvimento,
contratos afetados e histórico de pedidos.

## 12. Limites

Não implemente:

- Novos comandos funcionais.
- Integração com outros shells.
- Instalação automática permanente.
- Publicação no PyPI.
- Releases no GitHub.
- Alterações automáticas no .bashrc.
- Sincronização remota.
- Histórico de versões.
- Interface gráfica.

## 13. Relatório final

Faça commits locais incrementais em inglês utilizando
Conventional Commits.

Apresente o relatório completo da metodologia.

Inclua:

- Matriz de compatibilidade.
- Evidências locais e externas separadamente.
- Ambientes efetivamente testados.
- Limitações encontradas.
- Defeitos corrigidos.
- Riscos restantes.
- Testes e cobertura.
- Dependências operacionais.
- Recomendação de distribuição.
- Métricas e commits.

Não execute git push.
