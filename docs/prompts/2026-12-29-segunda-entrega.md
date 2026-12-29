Implemente a segunda entrega funcional do Rices:
execução de scripts cadastrados pelo nome.

Siga integralmente a metodologia adotada no repositório,
as instruções aplicáveis e os contratos existentes.

Preserve o perfil misto. Trabalhe individualmente.

Realize automaticamente as medições, checkpoints,
registro do pedido e commits locais incrementais.

Não execute git push.

## Objetivo

Permitir que o usuário execute scripts previamente
cadastrados utilizando:

rices "nome do script"

Também deve ser possível encaminhar argumentos:

rices "nome do script" argumento1 argumento2

Preserve integralmente o funcionamento de add, list,
read e dos demais contratos aprovados.

## Contrato aprovado de execução

A execução deve ocorrer exclusivamente mediante uma
chamada explícita do usuário.

Nunca execute conteúdo durante cadastro, consulta,
listagem ou validação.

O Rices deve executar a cópia armazenada internamente,
independentemente da existência do arquivo original.

Preserve:

- Diretório de trabalho do usuário.
- Variáveis de ambiente.
- stdin.
- stdout.
- stderr.
- Argumentos recebidos do usuário.
- Comportamento interativo do terminal.
- Código de retorno do processo executado.

Não adicione mensagens de sucesso, cabeçalhos ou
decorações à execução normal.

Considere a substituição do processo do Rices pela
execução do interpretador quando essa abordagem
simplificar a implementação e preservar os contratos.

Não utilize shell=True, eval ou concatenação de
argumentos para construir comandos.

Não execute comandos derivados do nome do cadastro.

## Seleção do interpretador

Utilize o shebang presente no início do arquivo para
determinar o interpretador declarado pelo usuário.

Devem ser suportados, no mínimo:

#!/bin/bash
#!/usr/bin/bash
#!/usr/bin/env bash
#!/usr/bin/env python3
#!/usr/bin/env node

Os interpretadores acima são exemplos, não uma lista
fechada de linguagens permitidas.

O Rices deve permanecer independente da linguagem
dos scripts.

Adote Bash como interpretador padrão para scripts de
texto sem shebang.

Quando houver um shebang explícito inválido, vazio ou
incompatível, interrompa a operação com diagnóstico
claro em stderr.

Nunca substitua silenciosamente um interpretador
explicitamente declarado por Bash.

Documente a semântica suportada para argumentos no
shebang e suas limitações.

Evite implementar um interpretador de sintaxe shell
próprio.

Não instale interpretadores automaticamente.

Recuse conteúdo binário sem um formato de execução
suportado. Defina um critério simples, documentado e
testável para esse tratamento.

## Argumentos

Todos os argumentos posteriores ao nome de um script
cadastrado pertencem ao script.

Exemplos:

rices hello Bruno
rices backup "/pasta com espaços"
rices development --update
rices example --help
rices example ""
rices example --option=value

Preserve espaços, argumentos vazios, caracteres especiais
e a ordem original recebida pelo processo.

Diferencie:

rices --help

da chamada:

rices example --help

No primeiro caso, apresentar a ajuda do Rices.
No segundo, encaminhar --help ao script.

Preserve os verbos reservados, inclusive update e remove,
mesmo enquanto ainda não estiverem implementados.

## Integridade e armazenamento

Reutilize as garantias de validação implementadas em
storage.py.

Preserve os arquivos cadastrados com permissões 0600.

Não conceda permissões de execução aos arquivos como
forma de contornar limitações técnicas.

Evite reabrir por caminho um arquivo que já tenha sido
validado se isso permitir executar conteúdo diferente
daquele efetivamente verificado.

Considere disponibilizar o arquivo validado ao
interpretador através de um descritor aberto quando
apropriado ao ambiente Linux.

Não utilize stdin para fornecer o conteúdo do script,
pois ele deve permanecer disponível ao programa executado.

Não crie cópias temporárias desnecessárias.

Não introduza novas dependências de execução.

Não altere o formato persistente da biblioteca.

## Falhas e códigos de retorno

Preserve os contratos existentes:

- Código 1 para falhas operacionais do Rices.
- Código 2 para erros de sintaxe ou nomes inválidos.
- Código de retorno original quando o script for iniciado.

Documente o comportamento quando o interpretador não
puder ser iniciado, inclusive falhas delegadas ao env.

Trate adequadamente:

- Cadastro inexistente.
- Nome inválido.
- Interpretador inexistente.
- Interpretador sem permissão de execução.
- Shebang inválido.
- Arquivo armazenado inseguro.
- Falhas de leitura.
- Interrupção pelo usuário.

Não apresente tracebacks para falhas operacionais
esperadas do próprio Rices.

Não oculte erros produzidos pelos scripts executados.

Não tente interpretar, corrigir ou modificar a saída
dos scripts.

## Arquitetura

Preserve a simplicidade da implementação atual.

Considere um módulo execution.py para concentrar as
responsabilidades específicas de execução.

Mantenha o armazenamento responsável por disponibilizar
cadastros validados e a CLI responsável pela interação.

Evite classes por linguagem, registradores de
interpretadores, hierarquias de objetos e abstrações
que não sejam necessárias aos requisitos atuais.

Não generalize antecipadamente para funcionalidades
futuras.

## Testes

Utilize scripts sintéticos e inofensivos em ambientes
temporários e isolados.

Nunca execute scripts pessoais ou instaladores reais.

Implemente testes de integração pela CLI real para:

- Execução de Bash com shebang.
- Execução de Bash sem shebang.
- Execução de Python com shebang.
- Interpretador inexistente.
- Shebang inválido.
- Cadastro inexistente.
- Execução após exclusão da origem.
- Execução em diretório diferente do cadastro.
- Herança de variáveis de ambiente.
- Leitura de stdin pelo script.
- Preservação independente de stdout e stderr.
- Propagação dos códigos de retorno.
- Encaminhamento de argumentos comuns.
- Argumentos vazios e contendo espaços.
- Argumentos iniciados por hífen.
- Encaminhamento de --help ao script.
- Caracteres especiais tratados como argumentos literais.
- Preservação das permissões dos arquivos.
- Recusa de arquivos armazenados inseguros.
- Preservação dos comandos anteriormente implementados.

Inclua uma jornada integrada na qual um script:

1. Recebe argumentos.
2. Lê uma entrada fornecida por stdin.
3. Imprime o diretório de execução.
4. Escreve uma mensagem em stderr.
5. Encerra com código 7.

Verifique separadamente todos os resultados.

Não torne Node.js ou outros interpretadores opcionais
dependências obrigatórias da suíte de testes.

Execute a suíte consolidada e compare a cobertura com
a referência anterior de 99%, sem impor percentuais
arbitrários.

## Documentação

Atualize os contratos, README, roadmap, mapa de
desenvolvimento, instruções afetadas e histórico de
prompts.

Documente exemplos de scripts Bash e Python,
encaminhamento de argumentos e códigos de retorno.

Explique que scripts são executados com os privilégios
do usuário e podem modificar arquivos e acessar recursos
disponíveis no ambiente.

Explique que a execução comum não mantém alterações de
diretório ou variáveis no shell que iniciou o Rices.

A integração persistente com Bash pertence à etapa 4.

## Limites

Não implemente:

- update.
- remove.
- Integração persistente com o shell.
- Alterações automáticas no .bashrc.
- Instalação automática de dependências.
- Gerenciamento de interpretadores.
- Histórico de execuções.
- Interface gráfica.
- Distribuição pública.

## Conclusão

Faça commits locais incrementais utilizando Conventional
Commits em inglês, preservando alterações locais alheias.

Apresente o relatório completo da metodologia.

Inclua a justificativa da estratégia de execução,
limitações do shebang, comportamento dos descritores,
resultados dos testes, cobertura, métricas e commits.

Não execute git push.
