Realize uma auditoria técnica independente do projeto
Rices, tomando como referência o commit a15fa27.

Esta é uma auditoria de preparação para a primeira
versão pública 0.1.0.

Siga a metodologia vigente do repositório, incluindo
medições, checkpoints, registro do pedido e commits
locais de documentação.

Preserve o perfil misto.

Trabalhe individualmente nesta auditoria.

Não execute git push.

## 1. Postura de revisão

Assuma a perspectiva de um mantenedor experiente que
recebeu este projeto para avaliar sua qualidade,
confiabilidade e preparação para distribuição pública.

Avalie criticamente as decisões existentes, inclusive
as decisões anteriormente aprovadas pelo autor.

Não considere uma decisão correta apenas porque está
documentada, já foi aprovada ou possui testes.

Não presuma que uma implementação complexa seja
necessariamente superior.

Não presuma que uma implementação simples seja
necessariamente suficiente.

Avalie cada decisão considerando:

- Problema efetivamente resolvido.
- Evidências disponíveis.
- Benefício proporcionado.
- Complexidade introduzida.
- Custo de manutenção.
- Consequências de sua remoção ou simplificação.
- Compatibilidade com os objetivos reais do produto.

Não procure produzir uma quantidade artificial de
problemas ou recomendações.

Reconheça explicitamente decisões bem fundamentadas
que devam ser preservadas.

Diferencie fatos demonstrados, observações,
inferências, hipóteses e preferências pessoais.

## 2. Limites desta auditoria

Não modifique o código funcional do produto.

Não modifique o instalador.

Não altere testes existentes.

Não altere contratos públicos.

Não implemente correções ou funcionalidades.

Não refatore o projeto durante a auditoria.

São permitidos experimentos descartáveis, verificações
locais, testes adicionais temporários e documentação
dos resultados.

Não execute scripts pessoais.

Não utilize dados reais da biblioteca do usuário.

Não altere configurações globais ou arquivos pessoais.

Não instale permanentemente o Rices.

Não execute testes contra sistemas externos.

Não publique artefatos, releases ou tags.

Preserve integralmente alterações locais alheias à tarefa.

## 3. Referência inicial

Os últimos resultados registrados foram:

- Versão 0.1.0.dev0.
- Licença MIT.
- 217 testes funcionais.
- 4 testes de distribuição.
- 15 testes do instalador.
- 22 testes do coletor.
- 258 testes consolidados.
- Cobertura Python do produto de 99,61%.
- 530 linhas funcionais do produto.
- 443 linhas funcionais do instalador.
- Wheel de 16.310 bytes nas condições documentadas.
- Instalação real validada em Bazzite e Distrobox Ubuntu.

Utilize esses valores como referências a verificar.

Não os apresente como evidência independente sem
examinar seus métodos de obtenção.

## 4. Correção funcional

Avalie os contratos e comportamentos observáveis de:

- rices add
- rices add --shell
- rices list
- rices list --long
- rices read
- rices update
- rices remove
- rices NAME
- rices --init bash
- rices --help

Verifique a coerência entre documentação,
implementação e testes.

Considere os casos normais, limites documentados,
mensagens de erro, cancelamentos, argumentos,
códigos de retorno e preservação de dados.

Avalie se as duas jornadas principais do produto
estão integralmente atendidas:

1. Cadastrar e executar automações reutilizáveis.
2. Entrar em um projeto e manter o ambiente virtual
   ativado no Bash atual.

Identifique inconsistências funcionais demonstráveis
e diferenças entre o comportamento esperado e o
comportamento observado.

## 5. Integridade e manutenção defensiva

Revise as garantias de engenharia defensiva já
implementadas no projeto.

Considere:

- Preservação dos arquivos originais.
- Integridade das cópias.
- Permissões privadas.
- Tratamento de links.
- Proprietário dos recursos.
- Atomicidade declarada.
- Coordenação de processos cooperativos.
- Revalidação das operações.
- Recuperação de falhas.
- Interrupções.
- Isolamento das instalações.
- Preservação de arquivos desconhecidos.
- Separação entre instalação e biblioteca.
- Limites de confiança explicitamente documentados.

Verifique a correspondência entre essas garantias e
os testes defensivos existentes.

Utilize exclusivamente cenários sintéticos, isolados
e compatíveis com os contratos do produto.

Não realize exploração ofensiva, desenvolvimento de
exploits ou intervenções em instalações reais.

Avalie se a documentação comunica adequadamente
os limites das verificações de integridade e a
necessidade de utilizar distribuições confiáveis.

Não apresente validação de formato ou integridade
como autenticação da procedência de um artefato.

## 6. Arquitetura e simplicidade

Revise individualmente os módulos do produto,
a integração Bash, o instalador e suas dependências.

Produza um mapa resumido das responsabilidades e
dependências efetivas.

Avalie:

- Coesão.
- Acoplamento.
- Separação de responsabilidades.
- Duplicação.
- Clareza das interfaces internas.
- Complexidade das funções.
- Profundidade de chamadas.
- Tratamento de erros.
- Ciclo de vida de recursos.
- Legibilidade.
- Facilidade de alteração.
- Abstrações especulativas.
- Dependências desnecessárias.

Investigue especialmente:

- A concentração de responsabilidades em storage.py.
- A necessidade de separar ou preservar storage.py.
- As responsabilidades de execution.py e content.py.
- A simplicidade do protocolo Bash v1.
- A divisão entre install.sh e scripts/installer.py.
- A necessidade dos mecanismos de inventário.
- A manutenção de versões anteriores.
- Possíveis duplicações entre construção, instalação
  e validação da wheel.

Não recomende dividir arquivos exclusivamente por
sua quantidade de linhas.

Não recomende criar classes, padrões de projeto,
camadas ou abstrações sem um problema concreto.

Para cada simplificação relevante, informe:

- Estrutura atual.
- Responsabilidade atendida.
- Alternativa mais simples.
- Garantias que seriam preservadas.
- Garantias que poderiam ser perdidas.
- Custo aproximado da mudança.
- Benefício esperado.
- Recomendação fundamentada.

Aceite como resultado válido a manutenção integral
de uma estrutura existente.

## 7. Auditoria específica do instalador

O instalador possui aproximadamente 443 linhas
funcionais diante de 530 linhas funcionais do produto.

Investigue se essa complexidade é proporcional às
necessidades de distribuição.

Compare, sob critérios equivalentes:

- Instalador próprio atual.
- Instalação por wheel e venv dedicada.
- pipx.
- uv tool.
- Outras alternativas já consideradas no projeto.

Considere:

- Instalação offline.
- Ambientes sem ensurepip.
- Bazzite.
- Distrobox.
- HOME compartilhada.
- Instalações independentes.
- Atualização.
- Rollback.
- Remoção conservadora.
- Dependências adicionais.
- Experiência do usuário.
- Custos futuros de manutenção.

Não proponha substituição automática por ferramentas
externas sem avaliar a perda de funcionalidades.

Avalie também a retenção de versões.

Diferencie custos observados em instalações com e
sem pip interno.

Indique se o crescimento do armazenamento justifica
uma política de retenção antes da versão 0.1.0 ou
se pode permanecer como melhoria futura.

## 8. Testes e cobertura

Avalie criticamente a qualidade dos testes,
independentemente do percentual de cobertura.

Verifique:

- Comportamentos efetivamente demonstrados.
- Independência entre testes.
- Clareza das asserções.
- Redundâncias.
- Dependência de detalhes internos.
- Testes frágeis.
- Simulações excessivas.
- Sincronização dos testes concorrentes.
- Representatividade dos testes de integração.
- Representatividade dos testes de instalação.
- Isolamento dos ambientes.
- Cobertura das jornadas principais.
- Tratamento de falhas intermediárias.
- Tempo de execução e manutenção.

Identifique testes que possam ser simplificados ou
consolidados sem reduzir a proteção contra regressões.

Não recomende exclusão apenas pela semelhança textual.

Diferencie:

- Cobertura Python do produto.
- Validação comportamental Bash.
- Testes do instalador.
- Testes de distribuição.
- Testes da metodologia.

Avalie os pontos atualmente não cobertos e sua
relevância prática.

Não trate 100% de cobertura como objetivo obrigatório.

## 9. Experiência do usuário

Avalie o projeto sob a perspectiva de:

1. Usuário Linux com pouca experiência em Python.
2. Desenvolvedor Python.
3. Usuário avançado de terminal.
4. Usuário de Bazzite e Distrobox.

Considere as jornadas:

- Primeiro contato com README.
- Compreensão do propósito.
- Obtenção dos arquivos necessários.
- Instalação.
- Configuração do PATH.
- Primeiro cadastro.
- Primeira execução.
- Ativação opcional do Bash.
- Atualização.
- Recuperação.
- Desinstalação.

Avalie a quantidade de conhecimento prévio exigido,
a clareza das mensagens e a dificuldade de recuperação
após erros.

Verifique se um usuário consegue distinguir:

- Script convencional.
- Script persistente.
- Ambiente de instalação.
- Biblioteca de scripts.
- Ambiente virtual do próprio Rices.
- Ambiente virtual de um projeto.

Considere a possibilidade de simplificação das
instruções e redução da carga cognitiva.

Não invente feedback de usuários reais.

Identifique claramente avaliações heurísticas e
resultados obtidos por execução.

## 10. Documentação

Audite:

- README.
- Guia de instalação.
- Roadmap.
- Contratos.
- Matriz de portabilidade.
- Documentação da integração Bash.
- Instruções de manutenção.
- Mapa de desenvolvimento.

Avalie:

- Exatidão.
- Atualidade.
- Navegabilidade.
- Duplicação.
- Clareza.
- Inconsistências.
- Separação entre informações destinadas a usuários
  e informações destinadas a desenvolvedores.
- Relação entre o volume de documentação e o produto.

Preserve documentos históricos como registros.

Não considere documentos históricos desatualizados
como contratos vigentes.

Avalie se o README comunica rapidamente:

- Qual problema o projeto resolve.
- Como começar.
- Como instalar.
- Como executar o primeiro script.
- Quais limitações são relevantes.
- Qual licença se aplica.

## 11. Portabilidade e preparação para lançamento

Revise as evidências existentes sobre:

- Python 3.11 até 3.15.
- Bash 5.2.21.
- Bash 5.2.37.
- Bash 5.3.15.
- Bazzite.
- Distrobox Ubuntu.
- Btrfs.
- tmpfs.
- /proc/self/fd.
- Ambientes sem ensurepip.
- Instalação offline.

Diferencie claramente os ambientes verificados,
simulados, inspecionados e ainda não testados.

Avalie a incompatibilidade documentada de errexit
nas revisões verificadas do Bash 5.2.

Indique se ela impede o lançamento, exige apenas
documentação ou demanda investigação adicional.

Revise também:

- Licença MIT.
- Preservação das licenças de terceiros.
- Metadados de distribuição.
- Conteúdo da wheel.
- Reprodutibilidade nas condições declaradas.
- Arquivos necessários para instalação fora do Git.
- Preparação do futuro pacote de lançamento.

Não realize publicação ou alteração de versão.

## 12. Avaliação preliminar da metodologia

Avalie resumidamente se o fluxo de desenvolvimento
adotado favorece a manutenção deste projeto.

Considere:

- Volume das instruções.
- Organização dos documentos.
- Histórico dos pedidos.
- Checkpoints.
- Métricas.
- Custos de leitura de contexto.
- Possíveis duplicações entre instruções.
- Facilidade de retomada.
- Proporcionalidade dos procedimentos.

Não altere a metodologia.

Não abra históricos privados de conversas.

Não reproduza logs completos ou dados pessoais.

Não atribua economia ou desperdício de tokens sem
evidência comparativa suficiente.

Uma avaliação aprofundada da metodologia ocorrerá
em etapa posterior.

## 13. Estratégia de validação

Comece pela inspeção dos contratos e das evidências.

Execute a suíte consolidada principal quando viável.

Utilize experimentos temporários direcionados para
confirmar dúvidas relevantes.

Não repita automaticamente toda a matriz de
portabilidade já validada.

Não execute construções e testes equivalentes
repetidamente sobre entradas inalteradas.

Utilize diretórios temporários e dados sintéticos.

Não modifique instalações permanentes.

Não utilize sudo.

Não altere configurações pessoais ou globais.

Caso alguma verificação não possa ser realizada,
registre a limitação e prossiga com as demais.

## 14. Classificação dos achados

Classifique cada achado utilizando:

P0 — Impede o lançamento.
P1 — Deve ser corrigido antes do lançamento.
P2 — Melhoria recomendada após o lançamento.
P3 — Refinamento opcional.

Para cada achado, apresente:

- Identificador.
- Prioridade.
- Categoria.
- Componente afetado.
- Evidência verificável.
- Cenário mínimo ou referência relevante.
- Impacto concreto.
- Recomendação.
- Custo relativo da correção.
- Grau de confiança.
- Consequência de manter o estado atual.

Não classifique preferências estilísticas como
defeitos funcionais.

Não transforme ausência de funcionalidade fora do
escopo em falha de implementação.

Não estabeleça uma quantidade mínima de achados.

## 15. Avaliação quantitativa

Apresente uma avaliação de 0 a 10 para as dimensões:

- Correção funcional: 20%.
- Integridade e preservação dos dados: 20%.
- Manutenibilidade: 15%.
- Simplicidade arquitetural: 15%.
- Qualidade dos testes: 10%.
- Experiência do usuário: 10%.
- Portabilidade e distribuição: 5%.
- Documentação: 5%.

Justifique cada nota com evidências concretas.

Calcule a média ponderada.

Apresente a pontuação como uma avaliação técnica
heurística, sem precisão estatística presumida.

Problemas críticos devem prevalecer sobre a média.

Não aumente ou reduza artificialmente as notas para
obter uma conclusão previamente desejada.

## 16. Entregáveis

Produza um relatório de auditoria versionado em:

docs/development/audit-0.1.0.md

Inclua:

1. Resumo executivo.
2. Escopo e limitações.
3. Revisão efetivamente auditada.
4. Evidências e verificações realizadas.
5. Pontos fortes.
6. Achados classificados.
7. Avaliação arquitetural.
8. Avaliação do instalador.
9. Avaliação dos testes.
10. Experiência do usuário.
11. Preparação para lançamento.
12. Avaliação quantitativa.
13. Plano priorizado de melhorias.
14. Parecer final.

Registre o pedido original e atualize seu índice
conforme a metodologia.

Atualize somente os índices de documentação necessários
para localizar o relatório.

Não altere o conteúdo funcional do projeto sob o
pretexto de produzir a auditoria.

## 17. Parecer final

Escolha e justifique uma das conclusões:

- Apto para lançamento.
- Apto após correções específicas.
- Necessita revisão arquitetural.
- Necessita investigação adicional.

Apresente separadamente:

- Correções obrigatórias.
- Melhorias recomendadas.
- Melhorias dispensáveis.
- Componentes que devem permanecer como estão.
- Limitações aceitáveis para a versão 0.1.0.

Indique a menor sequência de alterações necessária
para realizar um lançamento responsável.

## 18. Encerramento

Faça commits locais incrementais exclusivamente
para os documentos autorizados nesta auditoria.

Utilize Conventional Commits em inglês.

Verifique o conteúdo versionado e o estado final
do Git.

Apresente o relatório previsto pela metodologia,
incluindo testes, erros, limitações, métricas e commits.

Não execute git push.
