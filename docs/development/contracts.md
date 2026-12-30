# Contratos de arquitetura
## Primeira entrega aprovada

O [pedido](../prompts/2026-12-29-primeira-entrega.md) define a interface para Linux e Python 3.11+, com argparse e biblioteca padrão em execução. O [esquema de métricas](metrics.schema.json) pertence ao desenvolvimento.

| Chamada | stdout em caso de sucesso | Efeito |
|---|---|---|
| `rices add NAME FILE` | vazio | Copia um arquivo regular legível sem alterar a origem nem substituir cadastro. |
| `rices list` | nomes em ordem determinística, um por linha | Biblioteca ausente ou vazia produz saída vazia. |
| `rices read NAME` | bytes exatos da cópia, inclusive ao redirecionar | Falha se ausente. |

Consultas não criam a biblioteca. Cadastro, listagem e leitura não executam conteúdo. Os nomes são identificadores de armazenamento. Ajuda com `--help`. Sucesso retorna 0, falha operacional 1 e sintaxe ou nome inválido 2. Diagnósticos em inglês vão para stderr.

Cada nome em NFC identifica um arquivo independente, sem extensão imposta. A caixa importa. Espaços internos e acentos são válidos. Recusam-se nomes vazios, espaços nas pontas, controles, barras, ponto e ponto duplo, hífen inicial e os verbos `add`, `list`, `read`, `update` e `remove`.

A raiz de dados é `$XDG_DATA_HOME` absoluto ou, se ausente, vazio ou relativo, `$HOME/.local/share`. Sob ela, `rices/` e `rices/scripts/` usam 0700. Cada cadastro em `scripts/` usa 0600. Preservar permissões externas, impedir desvios por links, publicar apenas cópias completas e recusar colisões inclusive entre processos.

## Segunda entrega aprovada

O [pedido](../prompts/2026-12-29-segunda-entrega.md) aprova `rices NAME [ARG ...]` no Linux. A chamada explícita executa a cópia do cadastro com as mesmas credenciais, diretório de trabalho, ambiente, stdin, stdout, stderr e terminal. O Rices passa os argumentos posteriores ao nome diretamente na ordem recebida, incluindo vazios e `--help`. A ajuda do Rices continua disponível com `rices --help`. Os verbos reservados mantêm essa condição.

O Rices examina os primeiros 4096 bytes. Um shebang começa com `#!` no primeiro byte e ocupa até 255 bytes na primeira linha, sem contar LF. A declaração deve indicar um caminho absoluto. Espaços e tabulações delimitam o caminho e são removidos das bordas da declaração. Todo o texto restante, se houver, é entregue como um único argumento opcional. Aspas e escapes ficam literais. CR, NUL e outros controles ASCII, exceto tabulação, invalidam a declaração. Assim, `#!/bin/bash -e` fornece um argumento ao Bash e `#!/usr/bin/env python3` fornece um nome para o `env` buscar no PATH. Para dividir vários argumentos com `env -S`, o próprio `env` instalado precisa oferecer essa opção.

Sem shebang, a presença de um byte NUL no prefixo examinado identifica conteúdo binário e impede a execução. Para os demais arquivos sem shebang, o Rices usa `/bin/bash`, inclusive para um arquivo vazio. Esse critério verifica apenas uma amostra e deixa a gramática e a codificação a cargo do interpretador. Cadastro e leitura continuam aceitando bytes arbitrários.

O armazenamento abre e valida o cadastro por descritor com as mesmas regras da leitura. O Rices chama `execv` com o caminho do interpretador, o argumento opcional, `/proc/self/fd/N` e os argumentos do usuário. A cópia continua em 0600. A execução herda um descritor de leitura da cópia que pode permanecer aberto nos descendentes. A referência aponta ao mesmo inode mesmo após renomear ou remover a entrada. A cópia permanece gravável pelo proprietário e a abertura por descritor não cria um instantâneo. O interpretador pode exibir o caminho em procfs, resolver o caminho físico ou aplicar suas próprias regras para importações, extensões e arquivos auxiliares. Um interpretador que feche o descritor antes de abrir o script pode falhar.

O Rices retorna 1 e escreve em stderr se a preparação falhar, inclusive para shebang inválido, cadastro ausente ou inseguro, erro de leitura ou erro ao iniciar diretamente o interpretador. Nome ou sintaxe inválidos retornam 2. Um SIGINT tratado pelo Rices durante a preparação retorna 130. Após a substituição do processo, a saída, o estado e os sinais são do programa iniciado. Quando o interpretador direto é `env`, a resolução do programa delegado e seus diagnósticos ficam a cargo dele. GNU `env` usa 127 quando não encontra o programa, 126 quando o encontra mas não consegue iniciá-lo e 125 para falhas do próprio `env`. Terminação por sinal é apresentada conforme o chamador, por exemplo 130 pelo Bash para SIGINT.

## Terceira entrega aprovada

O [pedido](../prompts/2026-12-29-terceira-entrega.md) aprova `rices update NAME FILE`. Ele exige um cadastro válido e aplica as mesmas regras de origem de `add`. Preserva o nome, o modo 0600 e todos os bytes novos, inclusive se o conteúdo for idêntico. A origem fica intacta. Sucesso retorna 0 sem saída ou confirmação. Falhas operacionais retornam 1 e nome ou sintaxe inválidos retornam 2. O comando realiza apenas operações de armazenamento.

`add` e `update` preparam a cópia anônima no mesmo volume. Na publicação, `add` usa o link direto sem sobrescrever e `update` usa um link temporário com hífen inicial seguido de substituição atômica. Esse nome é inválido como cadastro. Falhas anteriores à troca preservam a cópia registrada e a limpeza do link é tentada em caso de falha. Uma interrupção abrupta pode deixar o link inválido no diretório.

Entre processos cooperativos, o Rices usa `flock` no diretório de scripts durante a publicação e um bloqueio compartilhado durante a listagem ou abertura validada. A cópia é preparada fora do bloqueio. Antes de publicar, `update` compara a entrada atual com a versão selecionada. O descritor mantido aberto evita reuso do inode nesse intervalo. Se a entrada mudou, a operação falha e pode ser repetida após nova consulta. Leitura e execução mantêm o descritor selecionado e liberam o bloqueio antes de consumir o conteúdo. Novas aberturas observam a entrada vigente.

`rices remove NAME` valida a entrada antes de apresentar o nome canônico e o aviso de irreversibilidade em stderr. A CLI lê uma linha de stdin. Após remover espaços externos e converter para minúsculas, só `y` e `yes` confirmam. Linha vazia, `n` e `no` cancelam com mensagem em stderr e retorno 0. Resposta desconhecida ou EOF antes do fim da linha retorna 1. Sintaxe ou nome inválido retorna 2 e Ctrl+C durante a confirmação retorna 130. Concluída a remoção, o retorno é 0 e stdout fica vazio.

A confirmação mantém aberto o descritor da versão apresentada e libera o bloqueio durante a espera. Após receber a resposta afirmativa, o armazenamento revalida a identidade e a integridade sob o mesmo bloqueio exclusivo usado na publicação. Qualquer substituição ou remoção intermediária detectada retorna 1, mesmo se houver um novo cadastro com o mesmo nome. Uma atualização pendente também falha se o alvo desaparecer antes da publicação. Descritores abertos antes da remoção continuam utilizáveis. A origem e os diretórios da biblioteca permanecem, inclusive após remover o último cadastro.

Alterações externas feitas diretamente na biblioteca podem ignorar o bloqueio, inclusive entre a validação e a operação no diretório. Uma escrita externa no mesmo inode pode afetar descritores abertos. As regras de integridade reduzem a exposição a entradas inseguras, mas a biblioteca deve permanecer sob controle do proprietário.

## Quarta entrega aprovada

O [pedido](../prompts/2026-12-29-modos.md) aprova a [arquitetura v1](bash.md). O primeiro incremento mantém os arquivos convencionais em `scripts/` (modo `exec`) e reconhece a irmã dedicada `shell/` (modo `shell`). Mesma raiz, dono, 0700 nos diretórios, 0600 e um link por arquivo. Sem migração. Só criar a irmã para cadastro persistente. Consultas aceitam ausência de ambas ou só de `shell/`. A presença de `shell/` sem a âncora `scripts/` exige inspeção.

Cada seleção resolve o nome NFC em ambas sob flock compartilhado na âncora. Entrada insegura homônima impede seleção e publicação. A lista filtra entradas inválidas e falha antes da saída se duas válidas colidirem. Publicações e remoções conferem as duas pastas sob bloqueio exclusivo, inclusive se a irmã surgiu durante a cópia. Update e remoção exigem o mesmo modo, dispositivo, inode, ctime em nanossegundos e integridade. A cópia anônima e sua validação ocorrem fora da trava no volume de destino. A confirmação identifica o modo para persistentes. O descritor escolhido continua válido após troca de modo por remoção e novo cadastro.

O segundo incremento acrescenta as formas abaixo. Sucesso de gerenciamento retorna 0, falha operacional 1 e erro de sintaxe ou nome 2. Vale o tratamento de interrupção anterior. As novas opções exigem grafia completa. Depois de um nome de execução, inclusive `init`, são argumentos do script.

| Chamada | Comportamento entregue |
|---|---|
| `rices add --shell NAME FILE` | Publica silenciosamente a cópia persistente validada. Sem a opção, aceita bytes arbitrários em `exec`. Nome único global. |
| `rices list --long` | Mesmo conjunto e ordem global de `rices list`. Modo literal `exec` ou `shell`, TAB, nome UTF-8 e LF. A forma simples mantém só nome e LF. |
| `rices read NAME` | Bytes exatos em ambos os modos. |
| `rices update NAME FILE` | Preserva o modo e valida o conteúdo novo conforme o destino. |
| `rices remove NAME` | Mesma confirmação por stdin e revalidação da terceira entrega. A conversão requer remover e cadastrar novamente, sem reserva de nome. |
| `rices NAME [ARG ...]` | Em `exec`, mantém a segunda entrega. Em `shell` sem integração, retorna 1 com stdout vazio e orientação de ativação em stderr. Com a função, carrega a versão selecionada no próprio Bash e devolve seu estado. |

Para `shell`, aceitar vazio ou corpo sem shebang sob declaração do autor. Se começar com `#!`, aplicar a gramática e o limite de 255 bytes da segunda entrega. Admitir apenas `/bin/bash` ou `/usr/bin/bash` sem argumento, ou `/usr/bin/env` com argumento literal `bash`. Recusar NUL em qualquer posição. A validação não interpreta sintaxe. Conteúdo externo incompatível em cadastro estruturalmente válido ainda permite leitura, reparo e remoção.

Escritores antigos podem duplicar nomes porque desconhecem a irmã. Em caso de conflito, pare os escritores. Preserve cópias privadas separadas, confira conteúdo, dono e permissões e retire as entradas conflitantes antes de recadastrar com nomes distintos.

O [pedido final](../prompts/2026-12-29-integracao.md) autoriza `rices --init bash`. Sucesso emite exclusivamente a integração estática em stdout e retorna 0. Outro alvo ou argumentos extras retornam 2. O nome `init` continua disponível. Nenhum arquivo pessoal é configurado. A função encaminha opções e verbos administrativos diretamente, inclusive sem argumentos. Para nomes usa o [protocolo privado](bash.md#protocolo-python-e-bash-v1) em primeiro plano. Falhas de preparação impedem o carregamento. Depois do início do corpo valem os efeitos e sinais do próprio Bash.

Se `shell/` desaparecer entre a criação e a abertura ou for substituído durante a preparação, o cadastro persistente falha com diagnóstico de mudança no armazenamento. Para testar a diferença entre ausência normal e falha de escrita, [test_storage.py](../../tests/test_storage.py) intercala remoção após mkdir e troca após a cópia. Uma falha de publicação deve preservar o erro inicial e qualquer link temporário alheio.

### Fronteiras internas para o despacho

- `storage.select(name)` fornece uma `Selection` no contexto. Consumir `name`, `mode`, `version` e o fluxo binário `script` dentro dele, já sem trava. Os descritores de diretório servem à revalidação interna em `_current`.
- `execution.run_selected(selected, arguments)` recebe essa mesma seleção. Só aceita `exec`. `bash.dispatch` fecha o controle e reutiliza a abertura. A rota sem integração mantém a recusa de persistentes.
- `content.interpreter_for(prefix)` aplica a gramática convencional. `content.validate_shell(script)` lê a partir do início até EOF na cópia preparada. Ambos os caminhos de validação persistente usam `content.shell_blocks`. No despacho, só esses blocos seguem para o transporte, com conferência de tamanho e fechamento antes do sucesso.

## Distribuição local aprovada

O [pedido](../prompts/distribuicao.md) aprova wheel e venv dedicada por ambiente Linux, por usuário, sem instalação global, sudo ou alteração automática do shell. Python 3.11+, sem dependências Python externas de execução. A entrada instalada e o recurso Bash mantêm a quarta entrega. Instalar, atualizar, recuperar ou desinstalar o aplicativo preserva os cadastros e não os executa.

O [guia](../instalacao.md) implementa a seleção manual por PATH com identificadores explícitos. O layout é uma escolha operacional. Não há novo contrato de API, formato, protocolo ou atualização atômica do aplicativo.

## Revisão

Ao revisar mensagens do terminal, confira se algum consumidor depende do texto, do canal de saída ou do código de retorno. Para mudar um contrato aprovado, siga esta sequência.

1. Descreva o problema com um exemplo mínimo e o comportamento atual.
2. Proponha o menor diff possível. Mostre consumidores afetados, compatibilidade, migração e recuperação.
3. Guarde a proposta separada do contrato vigente. Aguarde aprovação explícita do diff público.
4. Depois da aprovação, integre em etapas, atualize a referência e teste versões anteriores.
5. Quando houver representação canônica, compare-a com a referência aprovada de forma automatizada.

Mantenha regras de negócio fora da apresentação. Use as fronteiras existentes.
Evite criar módulos, serviços ou camadas sem uma necessidade concreta.

## Implementação da biblioteca

A ordem é a comparação de strings Unicode do Python após NFC. Rejeitam-se ambas as barras, controles Cc, substitutos Cs e separadores de linha e parágrafo. Entradas ocultas válidas contam como nomes. A biblioteca é dedicada ao Rices. Um arquivo regular do proprietário com modo 0600, um único link e nome canônico válido é um cadastro, mesmo se colocado ali manualmente.

Use caminhos absolutos sem `..`. No caminho padrão, a implementação segue links simbólicos nos componentes de `HOME`, inclusive no último. A abertura por descritor aplica O_NOFOLLOW a partir de `.local`. Com `XDG_DATA_HOME` absoluto, aplica O_NOFOLLOW desde a raiz. Recusa diretórios privados preexistentes de outro dono ou com modo diferente de 0700. A origem pode ter caminho relativo ao diretório de chamada. Seu componente final precisa ser arquivo regular direto.

Exige sistema de arquivos Linux sensível à caixa, com permissões Unix, O_TMPFILE, flock, links físicos e acesso a `/proc/self/fd`. O limite por nome é o do volume em bytes após NFC (frequentemente 255). A cópia anônima recebe os bytes e passa por flush e fsync antes da publicação. Falha anterior à publicação descarta a cópia ao fechar. Não há garantia de instantâneo se outra aplicação editar a origem durante a cópia, nem de persistência da entrada de diretório após queda de energia.

Se a publicação falhar com `cannot publish copy via /proc/self/fd`, confira o acesso a procfs no ambiente da chamada. A falha ao criar o link da cópia anônima preserva a versão anterior.

## Instalador local aprovado

O [pedido](../prompts/instalador.md) acrescenta uma interface operacional Bash independente da CLI. `bash install.sh install --env NAME --wheel FILE` cria uma venv privada e publica `current/bin/rices` após validação. `check --env NAME` inspeciona sem gravar. Ambos aceitam `--python PATH`. Identificadores seguem `[a-z][a-z0-9-]{0,63}`. Repetir a mesma wheel por SHA-256 preserva a versão íntegra. A CLI e o protocolo v1 permanecem inalterados.

`update` exige os argumentos de instalação e uma seleção existente. `rollback` e `uninstall` aceitam os argumentos de diagnóstico. A troca de link é atômica no mesmo diretório. Cada versão guarda sua predecessora. A remoção exige `yes` seguido de Enter e nova conferência de identidade e inventário sob bloqueio. A [jornada](../../scripts/test_installer.py) testa a troca durante a confirmação, preservação de cadastros e falhas antes da seleção.

A ausência isolada de `integration.bash` permite diagnosticar a CLI convencional com aviso. Só o diagnóstico da seleção corrente tolera essa ausência. O inventário continua obrigatório para alterar ou remover uma instalação.

A raiz de instalação e a biblioteca precisam ser disjuntas. O instalador recusa sobreposição antes de criar diretórios, inclusive quando XDG_DATA_HOME aponta para `$HOME/.local/opt`.

O instalador exige a lista exata dos módulos e do recurso Bash da distribuição. Um módulo Python adicional, mesmo diretamente em `rices/`, deve falhar antes da criação da instalação.

### Wheel MIT e compatibilidade

O [pedido de preparação](../prompts/pre-auditoria.md) aprova PEP 639. A construção exige Metadata-Version 2.4, License-Expression MIT, License-File LICENSE e `licenses/LICENSE` dentro do único diretório dist-info. Compara a licença com a raiz e mantém os seis módulos, integration.bash, METADATA, WHEEL, entry_points.txt, top_level.txt e RECORD. A única entrada é `rices = rices.__main__:main`.

O [auxiliar](../../scripts/installer.py) confere também o SHA-256 do aviso MIT. Ao revisar a licença, reveja esse valor e a compatibilidade antes de distribuir. O legado aceito tem os mesmos arquivos básicos sem o aviso e sem declarações de licença. Combinações parciais e nomes duplicados são inválidos. O formato não autentica a procedência. A recuperação verifica o inventário instalado e a execução da versão anterior sem reabrir a wheel.
