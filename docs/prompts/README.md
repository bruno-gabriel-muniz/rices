# Histórico de pedidos

Textos de referência histórica. Consulte o plano vigente para distinguir requisitos de propostas.

## 29 de dezembro de 2026

> Leia ~/Downloads/Rices-Prompt-Codex.md e execute
> integralmente as instruções contidas nele.
>
> Utilize ~/Downloads/Rices-Planejamento.md como
> referência complementar para o planejamento.

[Pedido original](2026-12-29-rices.md) de adoção do Método Codex com perfil misto e planejamento da CLI. Pedido registrado em `f0fac1a`. A [proposta complementar original](2026-12-29-planejamento.md) foi sintetizada no [plano de entregas](../development/roadmap.md). Desenvolvimento funcional reservado para sessões futuras.

O [pedido de importação do kit 1.0](2026-12-29-importar.md) foi preservado integralmente. Plano em `dd81ade` e coletor em `0c7a3e7`. Método adotado em `9e6c8b4` com perfil misto, sem decisões substituídas. Registre nos próximos pedidos a data, anexos, estado, decisões substituídas, cortes de privacidade e commits conhecidos. As instruções vigentes ficam em [AGENTS.md](../../AGENTS.md).

[Primeira entrega funcional](2026-12-29-primeira-entrega.md), mensagem integral da conversa, sem anexos ou cortes. Etapa implementada e testada, com contrato em `4071ec8` e armazenamento em `426a4ad`. Aprova Python 3.11+, Linux, armazenamento privado e os [contratos](../development/contracts.md) de cadastro, listagem e leitura, resolvendo as propostas correspondentes do planejamento.

[Correção de HOME simbólico](2026-12-29-home.md) de 2026-12-29, pedido integral sem anexos ou cortes. Corrige a restrição de caminhos físicos em HOME observada em `5d91ef2`. Implementada e testada com publicação por O_TMPFILE preservada.

[Segunda entrega funcional](2026-12-29-segunda-entrega.md), mensagem integral da conversa, sem anexos ou cortes. Aprova a execução explícita da cópia por nome e o encaminhamento de argumentos, resolvendo as propostas correspondentes da etapa 2. Pedido registrado em `2cae9b2`. Etapa implementada e testada conforme os [contratos](../development/contracts.md#segunda-entrega-aprovada).

[Terceira entrega funcional](2026-12-29-terceira-entrega.md), mensagem da conversa, sem anexos ou cortes. Aprova atualização atômica e remoção por confirmação explícita, resolvendo as propostas da etapa 3. Pedido registrado em `5cf7cb2` e atualização implementada em `d6bf83e`. Etapa implementada e testada conforme os [contratos](../development/contracts.md#terceira-entrega-aprovada).

[Planejamento da quarta entrega](2026-12-29-bash.md) de 2026-12-29, pedido integral da conversa, sem anexos ou cortes. Pedido em `ab77433` e [ensaios isolados](../development/bash-experiments.md) em `4bf2ed4`. Planejamento documentado na [proposta v1](../development/bash.md) em `8366300`. A aprovação posterior está no pedido seguinte.

[Modos da quarta entrega](2026-12-29-modos.md) de 2026-12-29, pedido integral da conversa sem cortes ou anexos. Aprova a arquitetura v1 e autoriza somente seleção unificada, gerenciamento e recusa segura. Pedido em `1a7d0f5`. Seleção e armazenamento em `0d2154d`. Gerenciamento e recusa em `c09277d` conforme os [contratos](../development/contracts.md#quarta-entrega-aprovada). O pedido seguinte autoriza transporte e função Bash.

[Integração Bash v1](2026-12-29-integracao.md) de 2026-12-29, pedido integral da conversa, sem anexos ou cortes. Autoriza os incrementos 3 e 4 sobre `5d579e1`. Pedido em `421d705`. Despacho e função em `a4c58c6`. Jornada instalada, desempenho e [instruções de uso](../../README.md#entrar-em-um-projeto-no-bash-atual) concluídos.

[Portabilidade antes da distribuição](portabilidade.md) de 2026-12-29, pedido integral da conversa sem cortes ou anexos. Pedido em `e7c17a2`. Validação de `2ab727c` concluída com correção em `0b7f7c3`, teste em `14bb47a` e [matriz com ressalvas](../development/portability.md). A instalação permanente permanece fora do escopo.

[Distribuição local](distribuicao.md) de 2026-12-30, pedido integral da conversa sem cortes ou anexos. Aprova wheel e venv por ambiente. Pedido e evidência externa em `282a3a2`, build em `9549fe4`. [Guia](../instalacao.md) e [jornada](../../scripts/test_distribution.py) concluídos com [limites registrados](../development/portability.md#distribuição-local). Instalador futuro fora do escopo.

[Instalador Bash](instalador.md) de 2026-12-30, pedido integral da conversa sem cortes ou anexos. Aprova o ciclo local sobre `9984ec4`. Pedido em `0fb2f8f`, instalação e diagnóstico em `f47537c`, ciclo em `6305e6c`, correções em `93e58f1` e `93afaa5`. Entrega concluída com [guia](../instalacao.md) e [matriz](../development/portability.md#instalador-bash).

[Preparação para auditoria](pre-auditoria.md) de 2026-12-30, pedido integral da conversa sem cortes ou anexos. Autoriza MIT, PEP 639 e ensaio real com a caixa existente sobre `f653c36`. Pedido em `7908890`, licença em `0e40acb`, correção em `6103170`, ajuste Bash em `9ee0061`, build em `e267a6c` e testes em `f3dcbf6`. Concluída com [matriz](../development/portability.md#preparação-para-auditoria) e [guia](../instalacao.md).

[Auditoria independente para 0.1.0](auditoria.md) de 2026-12-30, pedido integral da conversa sem cortes ou anexos. Pedido em `2817784`. Avaliação de `a15fa27` concluída no [relatório](../development/audit-0.1.0.md), sem correções ou publicação.

[Correções selecionadas da auditoria](correcoes-auditoria.md) de 2026-12-30, pedido integral da conversa sem anexos. Autoriza A01 a A05 em `a1200bc` e adia A06. Pedido em `457161d`. Correções e verificações concluídas no [roteiro](../development/roadmap.md#correções-selecionadas-da-auditoria--concluídas).
