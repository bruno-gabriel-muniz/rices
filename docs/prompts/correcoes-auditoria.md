Implemente as correções selecionadas da auditoria
independente do Rices.

Referência auditada: a15fa27.
Referência atual: a1200bc.

Leia o relatório:

docs/development/audit-0.1.0.md

Siga integralmente a metodologia vigente, o AGENTS.md
e as instruções aplicáveis aos arquivos afetados.

Preserve o perfil misto e trabalhe individualmente.

Realize automaticamente as medições, checkpoints,
registro do pedido e commits locais incrementais.

Não execute git push.

## Escopo aprovado

Corrigir os achados:

- A01
- A02
- A03
- A04
- A05

O achado A06 permanece adiado para avaliação posterior
ao lançamento da versão 0.1.0.

Preserve a arquitetura atual, os contratos funcionais,
as garantias de integridade e as decisões que a auditoria
recomendou manter.

Não implemente novas funcionalidades.

## A01 — Diagnóstico de rollback

Reproduza o cenário descrito na auditoria mediante
teste de regressão antes da correção.

Faça o diagnóstico distinguir:

- Existência de predecessora.
- Integridade da predecessora.
- Disponibilidade efetiva do rollback.

O instalador somente deve anunciar o rollback como
disponível quando os requisitos necessários à operação
estiverem satisfeitos.

Preserve integralmente as verificações de integridade
da instalação ativa e da predecessora.

Não flexibilize a operação de rollback para fazê-la
corresponder ao diagnóstico anterior.

Preserve a possibilidade de diagnosticar a CLI
convencional quando faltar exclusivamente o recurso
opcional da integração Bash.

Inclua orientações acionáveis para recuperação.

Verifique que a seleção current e as instalações
permanecem intactas durante diagnósticos e recusas.

## A02 — Recurso Bash ausente

Corrija o diagnóstico de rices --init bash quando
integration.bash estiver ausente ou indisponível.

Diferencie falhas de recursos da instalação de falhas
relacionadas aos scripts cadastrados pelo usuário.

Preserve:

- Código de retorno 1 para falha operacional.
- stdout vazio.
- Diagnóstico específico em stderr.
- Funcionamento convencional da CLI.
- Diagnósticos dos demais comandos.

Evite tratamentos genéricos de exceções que ocultem
a origem real do problema.

Inclua teste de regressão.

Verifique também o comportamento do diagnóstico
do instalador diante da mesma ausência.

## A03 — Versão nos testes de distribuição

Elimine a dependência da versão literal 0.1.0.dev0
na preparação dos artefatos de teste.

Utilize o pyproject.toml como fonte de verdade da
versão atual do produto.

Preserve uma verificação independente da versão
esperada durante a futura preparação de uma candidata
pública.

Não faça testes tautológicos que apenas comparem
uma informação com ela própria.

Garanta que os artefatos destinados aos testes de
atualização possuam versões distinguíveis e válidas.

Valide os testes em cópias temporárias do projeto
com pelo menos:

- A versão atual 0.1.0.dev0.
- A futura versão 0.1.0.
- Uma versão posterior sintética.

Não modifique permanentemente a versão atual durante
esta entrega.

Verifique os testes de distribuição e do instalador
que compartilham as mesmas fixtures.

Preserve as verificações de conteúdo, metadados,
licença MIT, integridade e rollback legado.

## A04 — Espera limitada nos testes

Corrija a espera potencialmente indefinida em
test_lock_and_confirmation.

Utilize um prazo monotônico para a operação completa
de espera pela confirmação.

Evite renovar o prazo indefinidamente a cada byte
recebido.

Preserve a sincronização determinística e as asserções
originais do teste.

Garanta diagnóstico útil quando o processo filho:

- Não apresentar a confirmação.
- Apresentar uma confirmação incompleta.
- Encerrar prematuramente.
- Produzir saída inesperada.

Garanta a finalização e coleta dos processos filhos
quando o teste falhar.

Não substitua a sincronização por atrasos arbitrários.

Inspecione brevemente os testes relacionados e corrija
somente ocorrências equivalentes comprovadas.

## A05 — Experiência inicial do README

Reorganize o README priorizando usuários finais.

O objetivo é que uma pessoa consiga compreender
rapidamente o propósito do Rices e realizar sua
primeira automação sem conhecer a arquitetura interna.

Organize o conteúdo preferencialmente nesta sequência:

1. Nome e proposta de valor.
2. Exemplo curto de utilização.
3. Instalação recomendada.
4. Primeira automação completa.
5. Integração opcional com Bash.
6. Referência concisa dos comandos.
7. Armazenamento, confiança e limitações relevantes.
8. Documentação complementar.
9. Desenvolvimento e contribuição.
10. Licença.

Utilize como sugestão de apresentação:

Rices

Suas automações, a um comando de distância.

O Rices permite guardar scripts e executá-los pelo
nome, de qualquer diretório do terminal.

Adapte a redação naturalmente ao projeto.

Apresente os dois casos de uso principais:

- Guardar e executar uma automação convencional.
- Entrar em um projeto mantendo o ambiente virtual
  ativado no Bash atual.

Disponibilize pelo menos um exemplo mínimo e
reproduzível que demonstre:

- Criação de script sintético inofensivo.
- Cadastro.
- Execução.
- Independência do arquivo original.

Execute os exemplos em ambiente descartável para
comprovar sua correção.

Separe claramente a instalação para utilização da
instalação editável para desenvolvimento.

Explique que a venv dedicada ao Rices não precisa
ser ativada para utilização cotidiana.

Preserve as instruções de segurança e confiança
necessárias ao uso de scripts persistentes.

Evite detalhes arquiteturais excessivos no README.

Direcione procedimentos avançados aos guias existentes.

Não apresente uma GitHub Release, tag ou pacote
público ainda inexistente como disponível.

Não introduza imagens, badges, dependências ou
material promocional desnecessário nesta entrega.

## A06 — Retenção de versões

Não implemente política de retenção, limpeza automática
ou novos comandos.

Preserve a medição registrada na auditoria.

Registre no roadmap a avaliação futura de uma limpeza
voluntária com prévia, confirmação e preservação das
versões necessárias à recuperação.

Não transforme essa possibilidade em contrato aprovado.

## Validação

Utilize como referências:

- 217 testes funcionais.
- 4 testes de distribuição.
- 15 testes do instalador.
- 22 testes da metodologia.
- 99,61% de cobertura Python.
- 530 linhas funcionais do produto.
- 443 linhas funcionais do instalador.

Execute testes dirigidos durante as correções e uma
validação consolidada após a integração.

Verifique:

- Regressões de A01 e A02.
- Construções com as versões sintéticas de A03.
- Encerramento limitado e determinístico de A04.
- Exemplos do README de A05.
- Testes funcionais.
- Testes do instalador.
- Testes de distribuição.
- Cobertura Python.
- bash -n.
- ShellCheck quando disponível.
- Links locais.
- Integridade das alterações do Git.

Não repita integralmente a matriz de portabilidade
quando as alterações não justificarem essa repetição.

Não enfraqueça verificações existentes.

## Documentação e rastreabilidade

Preserve integralmente o relatório histórico da
auditoria independente.

Não reescreva os achados originais para aparentar
que nunca existiram.

Registre a resolução de cada achado em documentação
complementar ou seção apropriada do roadmap.

Associe os identificadores A01 a A05 aos respectivos
commits e testes quando possível.

Mantenha A06 explicitamente adiado.

Atualize somente os contratos e documentos afetados.

## Limites

Não altere a versão oficial 0.1.0.dev0.

Não implemente:

- Novos comandos.
- Novas funcionalidades.
- Mudanças no protocolo Bash.
- Reestruturação arquitetural ampla.
- Limpeza de versões.
- Downloads automáticos.
- Alterações em arquivos pessoais.
- Instalação permanente.
- GitHub Releases.
- Publicação no PyPI.
- Tags de lançamento.

Não altere a licença MIT.

## Encerramento

Faça commits incrementais em inglês utilizando
Conventional Commits.

Separe correções, melhorias dos testes e documentação
em unidades coerentes e verificadas.

Apresente o relatório previsto pela metodologia.

Inclua uma tabela com:

- Identificador do achado.
- Estado final.
- Correção realizada.
- Evidência de validação.
- Commit correspondente.
- Risco residual.

Informe métricas, cobertura, evolução do tamanho
do código, limitações e estado final do Git.

Indique se ainda existe algum impedimento concreto
para iniciar a preparação da versão 0.1.0.

Não execute git push.
