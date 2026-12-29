# Quarta entrega · Integração voluntária com Bash

**Arquitetura v1 de 2026-12-29, aprovada no [pedido dos incrementos 1 e 2](../prompts/2026-12-29-modos.md).** O texto de projeto abaixo registra o desenho de `8366300`, baseado em `2edc2e2` e nos [ensaios](bash-experiments.md). Consulte os [contratos](contracts.md) para o comportamento entregue. O [pedido final](../prompts/2026-12-29-integracao.md) autorizou função e transporte. A seção a seguir distingue a implementação dos trechos de projeto originais.

## Implementação v1

A [integração estática](../../rices/integration.bash) compara as funções existentes com as definições em subshell para aceitar recarga sem substituir funções alheias. A auxiliar de instalação é removida. A variável do temporário vive em substituição de comando e a leitora do cabeçalho acaba antes do corpo. A leitura limitada em duas partes usa NUL como delimitador para rejeitar NUL no cabeçalho. Os testes literais continuam sensíveis à caixa com nocasematch.

No Bash 5.3.15, `f {fd}</dev/null` com `f() { echo "$fd"; }` conservou 10 aberto ao retornar. Com varredir_close fechou o novo 11. A alocação dinâmica evitaria ocupar números do chamador, mas exigiria comunicar o número, gerenciar a variável e o fechamento sem depender dessa opção. Mantivemos 8 e 9. A chamada com `9<&-` delimita a restauração e permite tratar a falha de `exec 9<"$1"` dentro dela sem colocar o source em condição que suprima errexit. Uma falha de unlink motiva nova tentativa antes da recusa. Falha persistente pode deixar um arquivo vazio.

O [produtor](../../rices/bash.py) exige 8 aberto só para escrita com append. Escreve sem buffer, recusa escrita curta, confere o tamanho final contra a versão aberta mais o cabeçalho e exige fechamento. A seleção é única. A leitura em blocos valida antes de entregar cada bloco. A barreira é o sucesso do processo inteiro. Veja [falhas de transporte](../../tests/test_dispatch.py) e [testes de terminal](../../tests/test_bash.py).

## Projeto original

## Problema e recomendação

Hoje, se a cópia de `jokertask` muda para JokerTask e ativa uma venv, as duas mudanças terminam com o filho. O aceite exige que, depois de `rices jokertask`, o próprio Bash chamador esteja no projeto, com VIRTUAL_ENV correto e `command -v python` apontando para o Python da venv.

Recomendo **duas pastas, um bloqueio e uma seleção por chamada**. A pasta determina o modo. Uma função voluntária deixa a decisão com o Python em primeiro plano. Para o modo comum o Python continua até o interpretador. Só para o modo persistente entrega uma cópia completa por um arquivo privado já desvinculado. O Bash espera sucesso antes de fazer `source`. Esse é o desenho mais simples entre os avaliados que mantém os canais livres, distingue todos os estados de saída e permite descartar uma entrega parcial.

### Pontos de extensão observados na base original

- [main](../../rices/__main__.py) separa o primeiro token antes de argparse e passa o restante intacto a `execution.run`. As opções novas podem ocupar a posição de opção sem reservar nomes.
- [run e _interpreter](../../rices/execution.py) usam o prefixo de 4096 bytes, reposicionam a cópia, restauram sinais e chamam `execv` com o descritor via procfs. Extrair internamente o caminho de execução que recebe a abertura já selecionada evita repetir a busca.
- [normalize, _library, _selection e _require_current](../../rices/storage.py) concentram NFC, navegação privada, bloqueio e comparação de versão. `_prepared_copy` abre para escrita. Para validar os bytes preparados, seria preciso permitir leitura desse mesmo inode, por exemplo com O_RDWR e reposicionamento. Reler a origem depois da cópia validaria outro objeto potencialmente diferente.

## Escolha da representação

Comparação arquitetural sob os requisitos Linux atuais. Na alternativa de metadados externos, considera-se um arquivo auxiliar por nome, com modo e identidade da versão.

| Critério | Pastas irmãs | Atributo user.rices.mode | Arquivo auxiliar |
|---|---|---|---|
| Simplicidade | Local determina modo | Uma entrada e leitura de atributo | Associar dois objetos |
| Manutenção | Centralizar resolução dupla | Tratar ausente, inválido e sem suporte | Versionar formato e reconciliar divergências |
| Portabilidade | Mesmos recursos da biblioteca | Depende de volume, montagem e cópia de atributos | Arquivos comuns, mais regras de caminho |
| Integridade | Movimento manual muda confiança. Duplicata detectável | Perda da marca pode rebaixar silenciosamente | Marca órfã pode promover conteúdo novo |
| Recuperação manual | Inspecionar as duas pastas e preservar localização | Exige inspecionar atributos e backups | Conferir vínculo e reconstruir pares |
| Compatibilidade antiga | Cliente antigo só vê comuns | Cliente antigo executa persistente como comum | Cliente antigo ignora a marca |
| Publicação atômica | Um link ou replace no destino | Gravar atributo no inode antes de publicar | Duas trocas admitem falha intermediária |
| Concorrência | Uma trava para ambas as buscas | Mesma trava e atributo do FD selecionado | Trava conjunta mais recuperação após queda |
| Update | Substituir na mesma pasta | Reaplicar marca no novo inode | Atualizar também identidade auxiliar |
| Remove | Um unlink | Atributo acompanha inode | Remover par e tratar sobras |
| Unicidade global | Verificar as duas entradas sob trava | Natural por nome | Natural para conteúdo, conferir órfãos |
| Migração | Nenhuma cópia movida | Ausência significa comum legado | Ausência significa comum ou perda de registro |
| Testes | Corridas cruzadas, pastas ausentes e conflitos | Capacidade, perda, erros e ferramentas de cópia | Permutações de falha entre duas publicações |
| Dependências | Biblioteca padrão atual | APIs os disponíveis localmente, suporte a xattrs exigido | Biblioteca padrão, recuperação adicional |

O atributo funcionou no volume do ensaio. A dificuldade é distinguir ausência legítima de perda da marca. O arquivo auxiliar exigiria um protocolo de recuperação só para representar um bit. Nenhum dos dois justifica substituir a publicação de um objeto nem introduzir banco de dados. Codificar o modo no próprio texto violaria a leitura byte a byte ou exigiria interpretar marcadores em cadastros antigos.

## Diferença pública proposta

Todas as formas abaixo preservam os códigos de sintaxe ou nome inválido (2), falha operacional (1), sucesso de gerenciamento (0) e diagnósticos em inglês em stderr. Interrupção tratada na preparação ou confirmação retorna 130. Os estados do programa executado e do corpo carregado têm precedência depois da entrega.

| Chamada | Regra candidata |
|---|---|
| `rices add NAME FILE` | Mesmo cadastro comum, bytes arbitrários. Recusar nome ocupado em qualquer modo. |
| `rices add --shell NAME FILE` | Criar cópia persistente após validação Bash. Como no comum, sucesso silencioso. |
| `rices list` | União em ordem Unicode após NFC, só nomes UTF-8 terminados por LF. Ausente ou vazia continua sem saída. |
| `rices list --long` | Mesma ordem, sem cabeçalho. Cada linha tem `exec` ou `shell`, um TAB, nome literal e LF. TAB já é inválido no nome. |
| `rices read NAME` | Bytes armazenados exatos em ambos, sem cabeçalho de transporte. |
| `rices update NAME FILE` | Preservar nome e modo. Validar a nova cópia segundo o modo antes da publicação. Erro mantém a versão antiga. Sem opção de conversão. |
| `rices remove NAME` | Manter aviso, confirmação explícita por stdin, cancelamento e códigos atuais. Acrescentar indicação de modo ao aviso para persistentes. Revalidar inclusive o modo. |
| `rices --init bash` | Só emitir em stdout a definição estática da função e auxiliares privados. Nenhuma consulta, alteração pessoal ou execução de cadastro. Alvo diferente ou argumentos extras dão 2. |
| `rices NAME [ARG ...]` | Comum continua com o interpretador vigente, com ou sem função. Persistente exige a função. Sem ela, retornar 1 sem executar, stdout vazio e stderr como `rices: shell integration required. Run: source <(rices --init bash)`. |

A única conversão proposta é o procedimento explícito de guardar a origem, confirmar remoção e cadastrar de novo. Há intervalo sem registro e outro processo pode ocupar o nome. Não automatizar nem prometer reversão. Cadastro, consulta, atualização e remoção nunca interpretam o conteúdo.

Manter caixa, espaços internos, acentos, nomes ocultos e os cinco verbos reservados atuais. `rices init` continua uma execução por nome. Reconhecer opções novas por inteiro, sem abreviação, apenas na posição de gerenciamento. `rices init --init bash`, `rices projeto --shell` e `rices projeto --help` enviam tudo após o nome ao cadastro. Manter ajuda e tratamento atual de `--` do parser.

### Política de conteúdo persistente

Aceitar corpo vazio ou sem shebang e rejeitar NUL em qualquer posição. Se começar por `#!`, reutilizar o limite de 255 bytes e a gramática de controles e espaços vigente. Admitir apenas caminho `/bin/bash` ou `/usr/bin/bash` sem argumento, ou `/usr/bin/env` com argumento único literal `bash`. Recusar `sh`, Python, caminhos relativos, CR na declaração, `bash -e`, `env -S` e demais variantes com erro operacional. O Bash corrente lê a declaração como comentário. Não resolver PATH nem aplicar opções do shebang. A lista evita prometer a semântica de outro interpretador.

Aplicar a política na cópia preparada de add e update e novamente na entrega persistente. A checagem de bytes não certifica sintaxe, intenção ou segurança. Permitir read, remoção e reparo por update de entrada estruturalmente válida com conteúdo incompatível. Não executar nem carregar para validar. Nenhuma mudança nos critérios de binário ou shebang dos comuns.

## Biblioteca e concorrência

1. Manter a raiz XDG ou HOME, regras para links e descritores de diretório, dono e permissões atuais. Preservar `rices/scripts/` para comuns e acrescentar `rices/shell/` para persistentes, ambas 0700, arquivos regulares 0600 de um link. A segunda pasta é dedicada. Inspecionar antes da adoção se já existir. Um arquivo válido ali seria tratado como autorizado para Bash. Nunca inferir modo pela extensão ou pelo shebang.
2. Criar `scripts/` inclusive no primeiro add persistente. Usar seu FD como âncora única de `flock`, sem remover a pasta ao esvaziar. Abrir a irmã a partir do pai validado, sob a trava, inclusive ao verificar sua ausência. Criá-la apenas para escrita persistente. Consultas não criam nada. Ausência de ambas equivale a biblioteca vazia. Só `shell/` sem âncora ou pasta privada insegura indica inconsistência e exige diagnóstico.
3. Sob trava compartilhada, resolver o nome NFC nas duas pastas sem seguir links. Uma entrada insegura homônima impede seleção e publicação. Duplicidade nunca tem preferência implícita. Falhar com 1 e orientar inspeção. Na listagem, reunir antes de imprimir, manter a filtragem atual de entradas inválidas e temporárias e falhar sem saída parcial em conflito entre cadastros válidos. Manter a pasta, modo, FD da cópia e versão da mesma seleção. Soltar a trava antes de ler, copiar, confirmar, executar ou esperar o Bash.
4. Preparar com O_TMPFILE no volume de destino, validar e sincronizar fora da trava de publicação. Para add, sob trava exclusiva rever as duas pastas e publicar com link sem substituição. Para update, revalidar unicidade, modo, integridade e versão (dispositivo, inode e ctime em ns) com o FD antigo ainda aberto. Usar o link temporário inválido como nome e replace no mesmo diretório. Para remove, após a resposta afirmativa revalidar da mesma forma e só então desvincular. Mudança detectada dá 1, sem nova seleção automática. Manter limpeza de falhas e limites de durabilidade atuais.
5. O instante de escolha para execução é a abertura validada. Troca, remoção ou recadastro em outro modo depois disso permitem terminar **a versão escolhida no modo escolhido**. A próxima chamada observa o novo estado. Nenhum bloqueio acompanha o interpretador ou o código carregado.

A garantia vale entre clientes cooperativos atualizados. Cliente antigo ainda pode criar um comum homônimo de um persistente. Evitar escritores mistos, inclusive com HOME compartilhado. Na recuperação, parar escritores, preservar cópias privadas de ambas as pastas, conferir dono, permissões e intenção, retirar conflitos da biblioteca e recadastrar explicitamente o conteúdo revisto. Restaurar backups mantendo a pasta de origem. Nunca promover por tentativa. Edição direta no mesmo inode durante leitura pode misturar bytes. O FD protege contra troca da entrada, sem congelar escritas externas. Manter os limites atuais para queda de energia e limpeza após morte abrupta.

## Protocolo Python e Bash v1

### Ativação e despacho

A pessoa carrega voluntariamente `source <(rices --init bash)` a partir de um executável confiável no PATH. Emitir somente definições fixas dentro de uma unidade sintática completa, sem interpolar dados da biblioteca, ambiente ou argumentos. Reservar a função `rices` e auxiliares com prefixo `__rices_v1_`. Conferir colisões antes da instalação e recusar redefinir funções alheias. Em caso de dúvida, conservar as definições existentes e orientar o uso de um Bash limpo. Verificar a instalação com `type -t rices` em Bash limpo. A substituição de processos aqui transporta definições conhecidas. O status de `source` sozinho não comprova sucesso do gerador. Nenhum arquivo de inicialização é editado. Uma nova sessão sem ativação permanece independente.

A função usa `command rices` para evitar recursão. Sem argumentos, com opção inicial ou com um dos cinco verbos exatos, encaminhar `"$@"` diretamente. Comparação literal sensível à caixa mesmo sob nocasematch. Testar paridade com a classificação de main. Para os demais casos usar uma opção privada versionada, por exemplo `command rices --_bash-v1 "$@"`, com descritor de controle obrigatório. O Python confirma a classificação, valida o nome e faz a única seleção. Uma opção privada desconhecida, versão incompatível ou descritor inválido falha sem tentar outra execução. Não transportar autorização por variável exportada nem permitir que uma chamada convencional herde o protocolo.

### Um canal privado por chamada

Sequência candidata baseada no [ensaio de transporte](bash-experiments.md). O identificador de modo só tem sentido junto da entrega concluída na mesma chamada.

1. Na função, obter um arquivo regular novo 0600 com criação exclusiva e nome imprevisível em diretório temporário confiável, por exemplo `/usr/bin/mktemp /tmp/rices.XXXXXXXXXX` sob umask 077 restrita ao criador. Exigir /tmp protegido contra remoção por terceiros, como raiz com sticky bit. Verificar sucesso **e** formato do caminho. Uma auxiliar pode usar variável local, testar a atribuição e imprimir só o caminho válido. Passá-lo como posicional, sem dividir palavras. Abrir para leitura com redirecionamento 9 na chamada da próxima função e desvincular imediatamente com `/usr/bin/unlink`. Abortar em qualquer falha. Tratar falha de abertura ainda na etapa que conhece o caminho.
2. Retirar o caminho com shift. Iniciar o despachante em primeiro plano, com `8>>/proc/self/fd/9 9<&-` nessa ordem. O escritor tem posição independente. Validar em Python que 8 é regular, privado, do dono, sem links, vazio e gravável. Os canais 0, 1 e 2 continuam com o chamador. Nenhuma captura da saída do programa. Proibir uso de `eval` em todo o fluxo.
3. **Comum.** Escrever exatamente `C\n` no controle, verificar a escrita, fechar 8 e usar a abertura original no caminho de execução vigente. O Bash aguarda o processo e devolve inclusive 1, 2, 3, 7 ou 130 sem reinterpretar esses valores. Em sucesso, o registro C encerra a chamada com 0. Uma impressão do programa idêntica a um cabeçalho não entra no controle.
4. **Persistente.** Escrever `#rices-v1\n` e transferir integralmente os bytes selecionados, validando o mesmo fluxo em blocos até EOF. Verificar tamanho esperado da cópia, escritas completas, flush e fechamento. Erro em qualquer ponto invalida toda a entrega, mesmo se já houver um prefixo executável. Nenhum interpretador filho nessa rota. Finalizar com 0 somente após concluir tudo.
5. O Bash exige primeiro o término bem-sucedido do processo em primeiro plano. Qualquer outro estado volta imediatamente, sem leitura para execução. Só então uma auxiliar de escopo curto lê a primeira linha completa do FD 9 com `IFS= read -r -u 9`. Comparar literalmente, rejeitar ausência, truncamento ou marca desconhecida com diagnóstico e 1. Usar um resultado privado dessa auxiliar para selecionar a ação, separado do estado do programa. Sua variável local deve ter saído de escopo antes de interpretar o corpo. Falha ao criar o local, inclusive por variável readonly, aborta.
6. Só com a marca persistente, remover também o nome com shift e terminar a função com `builtin source /proc/self/fd/9`. Reabrir esse arquivo regular em procfs começa no início do **transporte**, sem resolver de novo o cadastro. A primeira linha é comentário. As demais preservam os bytes, inclusive ausência de LF final. O Bash recebe os posicionais já ajustados da função, inclusive zero argumentos. Cada chamada ganha seu próprio quadro e o retorno natural conserva o estado do source. Evitar qualquer comando posterior que o substitua.

### Custo e limites da escolha

- O arquivo privado permite esperar a validação completa sem bloquear em um pipe cheio. `source <(rices read ...)` aceita um prefixo apesar do erro final. Esperar o produtor antes de drenar um pipe grande pode travar. Consultar o modo e abrir por nome em seguida perde a identidade. O FD de um filho não passa espontaneamente ao pai e um caminho em procfs desse filho pode desaparecer quando ele sai.
- Reservar um código de saída roubaria um retorno válido do programa comum. Capturar o texto em substituição de comando remove quebras finais e exige separar stdout e controlar a memória. FIFO, processo auxiliar vivo ou troca de descritores por socket acrescentam sincronização e limpeza. Um subshell não mantém o estado desejado.
- Custo por chamada integrada por nome, inclusive comum, de criar e desvincular um arquivo. Duas ferramentas locais de caminho fixo permitem criação exclusiva e desvinculação antes do despacho sem iniciar outro Python nem depender do PATH após cd ou ativação. Confirmar disponibilidade e caminhos antes de aprovar. Sem elas ou sem espaço, a função deve falhar antes da execução e orientar `command rices NAME` para comuns. Sem função, nenhuma dependência adicional. Para persistentes há uma cópia transitória do tamanho do script e as linhas de diagnóstico ficam deslocadas em uma pelo comentário.
- O redirecionamento de função restaura 9 ao retornar, inclusive após chamada aninhada normal. O escritor 8 só existe no despacho, fechado antes de exec. O comum integrado perde acesso a eventuais descritores particulares 8 e 9 herdados do chamador. Esses números ficam indisponíveis para usos privados do chamador durante os trechos respectivos. Um persistente pode ver 9 e legá-lo a descendentes, prolongando a vida da cópia. Não reservar stdin para controle. Não manter variáveis locais de caminho, resultado ou conteúdo no quadro que envolve source, pois o escopo dinâmico pode ocultar alterações legítimas.
- Tratar falhas normais de preparação com fechamento e remoção do nome ainda presente. Sinal antes de unlink ou morte abrupta pode deixar arquivo vazio privado. Após unlink o kernel libera o objeto no último fechamento. Não instalar trap global para limpar nem varrer nomes de outras chamadas. Se interrompido antes do sucesso, nunca carregar. Após iniciar source, valem os sinais e traps do próprio Bash.
- A barreira de sucesso cobre a leitura da biblioteca e a produção do transporte. Não garante atomicidade do interpretador, da releitura local por Bash diante de defeito de E/S, nem resistência a alterações por outro processo do mesmo usuário. Um erro de sintaxe posterior pode ocorrer após efeitos anteriores.

## Confiança e semântica no terminal

Habilitar a integração e cadastrar com `--shell` concede ao conteúdo a autoridade do Bash chamador em cada chamada explícita. Inspecionar a cópia e suas dependências antes de usar. Uma leitura anterior não fixa a versão de uma execução futura. A função também pode ser chamada por outro código do usuário. Não representa prova de presença humana.

| Situação | Consequência para o autor |
|---|---|
| `cd`, export, funções e PATH | Atribuições normais, exportações e funções podem persistir. PATH alterado muda a resolução de comandos futuros, inclusive de rices. Se a ativação falhar após cd, o diretório pode já ter mudado. |
| `return N`, fim ou `exit N` | Preferir return para devolver estado. Sem ele vale o último comando, ou 0 no vazio. exit pode fechar a própria sessão. |
| `set -e` e `set -u` | Opções herdadas ou alteradas afetam o corpo e podem encerrar o shell. Testar a chamada isolada e sob if ou listas condicionais, que podem suprimir errexit. Evitar envolver o source em teste de sucesso. |
| `trap`, aliases e opções | Podem intervir em sinais, erros e retornos, alterar a interpretação e persistir. Não prometer restaurá-los. |
| Posições e escopo | `$0` é o do chamador. shift e set dentro do quadro da função não devem sobrescrever os posicionais externos. local e declare podem ficar restritos à função. Variáveis locais do próprio chamador também influem por escopo dinâmico. |
| Pipeline, substituição, segundo plano ou subshell | Alterações só alcançam o processo em que o Bash realmente executou a função. Para persistência, chamar diretamente no Bash de trabalho. |

Falhas de seleção, transporte ou validação devem ter diagnóstico do Rices e impedir o início do corpo. Depois do início, preservar stdout, stderr e retorno do próprio Bash, sem converter todo estado 1 em erro de integração. Não há isolamento, reversão automática ou garantia contra código deliberadamente destrutivo.

## Implementação posterior e testes de aceite

Executar conforme a autorização de cada incremento. Preservar a CLI instalada e os testes das três entregas. Não liberar cadastro persistente com execução convencional temporária.

1. **Seleção privada e bloqueio.** Estender [test_storage](../../tests/test_storage.py) antes de alterar a resolução. Cobrir árvore antiga sem migração, primeira criação simultânea, pasta ausente ou insegura, links, nomes NFC equivalentes, duplicata externa, listagem concorrente, remoção seguida de recriação em outro modo e trava liberada com consumidor parado. Verificar os dois sentidos de troca com barreiras determinísticas.
2. **Gerenciamento e recusa segura.** Entregar juntos add persistente e recusa sem integração. Estender [CLI](../../tests/test_cli.py), [update](../../tests/test_update_cli.py) e [remove](../../tests/test_remove_cli.py). Comparar bytes e canais, ordem e TAB, nome init, vazios, NUL tardio, CR, limites de shebang e opções incompatíveis. Simular escrita falha e publicação interrompida. Confirmar por teclado, cancelar, EOF, Ctrl+C e trocar o alvo durante a espera. Marcadores devem permanecer ausentes.
3. **Despacho e função como conjunto.** Estender [execução](../../tests/test_execution_cli.py) e testar a função emitida pela CLI instalada em Bash limpo com HOME e XDG descartáveis. Comparar com e sem função, TTY, stdin, stdout binário, stderr, sinais, todos os retornos críticos, argumentos vazios, glob literal, espaços, hífens, caracteres de comando e zero argumentos. Injetar prefixo válido seguido de falha, cabeçalho inválido, disco cheio, escrita curta, falhas de criação, abertura, unlink e fechamento. Testar arquivo maior que um pipe, sem LF final, FD 9 ocupado, recursão, traps, readonly, nocasematch e interrupções antes e durante source.
4. **Jornada e documentação de uso.** Repetir os [ensaios](bash-experiments.md) com cadastro real sintético, inclusive ativação repetida, venv ausente, estado após retorno e confirmação de que arquivos pessoais permanecem intactos. Rodar suíte e cobertura do [mapa](../../DOCS-AGENTS.md#cli-e-testes) na venv. Medir custo por chamada e verificar ambiente compartilhado quando disponível. Atualizar ajuda, contratos e README apenas com comportamento aprovado e verificado.

## Decisões submetidas na proposta original

1. Aprovar a diferença pública da tabela, inclusive nomes dos modos, TAB, aviso de remoção e ausência de conversão direta.
2. Aprovar a lista restrita de shebangs, varredura integral para NUL e validação em três momentos.
3. Aprovar `shell/` como pasta dedicada de confiança, bloqueio em `scripts/`, política de conflitos e restrição a escritores atualizados.
4. Aprovar a função e o protocolo privado v1, inclusive prefixo reservado de auxiliares, descritores 8 e 9, comentário de transporte e custo temporário também no caminho comum integrado. Confirmar ambientes Bash suportados e disponibilidade de mktemp e unlink. O ensaio cobre uma versão local.
5. Aceitar a semântica de execução da versão já aberta e os limites de confiança, interrupção e recuperação descritos acima. A aprovação do plano deve preceder um pedido separado de implementação.
