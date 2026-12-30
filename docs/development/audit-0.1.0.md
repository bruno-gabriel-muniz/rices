# Auditoria técnica para o Rices 0.1.0

30 de dezembro de 2026 · [Pedido integral](../prompts/auditoria.md) · [Mapa](../../DOCS-AGENTS.md)

## 1. Resumo executivo

**Apto após correções específicas.** As duas jornadas centrais funcionaram na instalação descartável. Os 258 testes passaram no host. O principal desvio está na recuperação. Com a integração ausente na versão ativa, o instalador anuncia uma volta que ele próprio recusa. A recusa preserva os dados. A orientação pode levar a tentativas inúteis justamente quando a instalação já está degradada.

Antes da publicação, corrigir o diagnóstico, alinhar a validação com a versão final e ensaiar o pacote que será entregue. Nenhum P0 identificado. A nota heurística de **8,55/10** não dispensa esses passos. A arquitetura atual atende ao escopo. A maior oportunidade de simplificação imediata está no caminho de entrada do usuário.

## 2. Escopo e limitações

Revisão individual dos [contratos](contracts.md), [jornadas](interfaces.md), fontes, distribuição, testes, documentação e processo. Só dados sintéticos em HOME e XDG separados, Bash sem perfis nas jornadas e instalações temporárias. Nenhuma mudança de produto, testes, contrato, perfil ou versão. Sem publicação, instalação permanente ou ensaios contra serviços externos.

**Execução** identifica observações desta auditoria. **Inspeção** identifica leitura de fontes ou artefatos. **Histórico** remete a ensaios anteriores com a revisão e o alcance registrados. Notas, prioridades, custos e UX são juízos de manutenção. Riscos não reproduzidos aparecem como inferências ou hipóteses. Sem pesquisa com usuários, prova de ausência de falhas, ensaio de queda de energia ou revisão jurídica. O modelo defensivo considera processos cooperativos e diretórios confiáveis.

## 3. Revisão efetivamente auditada

`main` limpa no início, `a15fa275d20d38dc19f8cf24f24939fca7a2e7bc`. A [configuração](../../pyproject.toml) declara 0.1.0.dev0. Os commits da auditoria só documentam o trabalho. Por comparação de árvores, `rices/` e `tests/` coincidem com `14bb47a`. Desde `e267a6c` mudaram documentação externa ao build e testes do instalador. Isso permite confrontar a wheel anterior diretamente e aproveitar a matriz funcional sem estendê-la ao instalador atual.

## 4. Evidências e verificações realizadas

### Medições independentes

Bazzite 45, Python 3.15.3, Bash 5.3.15, venv do checkout, Pytest 9.2.0, coverage 7.18.1. Espaço inicial indicado por df de 137 GiB no volume do checkout e 6,8 GiB em /tmp. Para repetir, isolar HOME e XDG em diretório novo, usar COVERAGE_FILE absoluto exclusivo, desativar o cache do Pytest e seguir o [mapa de comandos](../../DOCS-AGENTS.md#cli-e-testes) e o [ensaio sem rede](portability.md#distribuição-local).

| Execução | Resultado | O que foi medido |
|---|---:|---|
| coverage run -m pytest, combine e report | 217 em 54,71 s | tests/, com subprocessos e salvamento antes de execv |
| Pytest em uma única chamada sobre test_installer.py e test_distribution.py em Bubblewrap com rede separada e checkout somente leitura | 15 + 4 em 77,82 s | Ciclos de instalação e distribuição |
| python3 scripts/test-metrics.py | 22 em 7,457 s | Coletor e adaptador, fora do produto |
| bash -n separado em install.sh e integration.bash | ambos passaram | Sintaxe. ShellCheck ausente no PATH, só há o resultado histórico 0.12.0 |
| Build local, cmp com dist/pre-auditoria, SHA-256 e leitura ZIP | idêntico, 16.310 bytes | Detalhes na seção 11 |

**258** é a soma dos casos aprovados por esses três conjuntos, incluindo parametrizações. Não são 258 jornadas independentes. A cobertura da referência e a nova foram **99,61%** pelo quociente (400 instruções + 115 ramos) / (401 + 116). Nenhum Bash, instalador, build ou coletor integra o denominador.

Recontagem com awk, somando linhas com campos e descartando as iniciadas por `#` após espaços. Produto **464** nos seis .py mais **66** na função Bash, total **530**. Instalador **213** em Bash mais **230** no auxiliar, total **443**. A convenção inclui docstrings, dados de ajuda e continuações. Mede volume físico filtrado, com pouca informação sobre custo cognitivo.

### Contrato versus resultado

A tabela resume a execução da suíte após inspeção das asserções. As sondagens adicionais usaram o lançador da wheel fora do Git.

| Interface | Evidência observável e limites |
|---|---|
| add | [CLI](../../tests/test_cli.py) e [armazenamento](../../tests/test_storage.py) verificam origem independente, cópia silenciosa, bytes arbitrários, permissões, NFC, colisão e falhas. Consulta vazia não cria biblioteca. |
| add --shell | [Modos](../../tests/test_modes_cli.py) e armazenamento verificam unicidade entre pastas, corpo vazio, shebang Bash restrito e NUL tardio. A validação incide na cópia. Sintaxe e intenção ficam com o autor. |
| list e list --long | Ordem global por nome canônico, uma linha por nome, prefixo de modo e TAB só na forma longa. Filtra inválidos, recusa duplicatas válidas antes da saída. Uma entrada insegura homônima ainda pode impedir abrir um nome listado. |
| read | Bytes exatos, inclusive sem LF final, em ambos os modos. Erro de saída coberto. Redirecionar sobre a origem pode truncá-la no shell antes da chamada. |
| update | [Atualização](../../tests/test_update_cli.py) e modos demonstram substituição silenciosa, preservação do modo e da versão anterior em falha antes da troca, inclusive conteúdo persistente recusado. |
| remove | [Confirmação](../../tests/test_remove_cli.py) verifica nome, aviso em stderr, stdout vazio, y/yes após normalização, cancelamento por vazio/n/no com 0, inválido ou EOF incompleto com 1 e Ctrl+C com 130. Sondagem com yes seguido só de CR deu 1 e manteve o cadastro. |
| NAME | [Execução](../../tests/test_execution_cli.py) verifica ambiente, diretório, canais, terminal, estado 7, sinais e erros do interpretador. Na wheel, --help, vazio e espaço chegaram intactos depois do nome. Sem integração, persistente retorna 1 com instrução de ativação. |
| --init bash | Definição estática, recarga, conflitos, alvo inválido e argumentos extras cobertos entre modos, [Bash](../../tests/test_bash.py) e distribuição. Desvio com recurso ausente em A02. |
| --help | Na wheel, 0, verbos, execução e ativação no epílogo. Opções específicas nas subajudas. Uso inválido ou nome reservado em cadastro dá 2, falha operacional dá 1, sucesso administrativo dá 0. |

**Jornada 1 atendida.** A cópia sobrevive à mudança da origem. Gerenciar não executa o corpo. Sem shebang, Bash é o padrão e apenas os primeiros 4096 bytes são examinados para NUL na execução comum. A declaração inicial admite até 255 bytes e um argumento opcional literal. O estado do programa substitui o da CLI, inclusive erros de resolução por env.

**Jornada 2 atendida no Bash testado.** [Projeto](../../tests/test_project.py) verifica PWD, PATH, VIRTUAL_ENV, Python selecionado, função, exportação, isolamento do filho, deactivate e perfis intactos. Fora do checkout também cadastrei um corpo que muda de diretório e carrega uma venv real sem pip. Após retorno 0, o Bash chamador conservou diretório e VIRTUAL_ENV. A persistência exige chamada direta na sessão.

## 5. Pontos fortes e limites defensivos

- **Identidade durante a decisão.** [storage.py](../../rices/storage.py) ancora buscas em descritores. HOME padrão admite links até o próprio HOME, XDG absoluto exige caminho sem links. A origem exige componente final regular direto. Diretórios privados exigem dono e 0700, cadastros exigem arquivo regular do usuário, 0600 e link único. Testes exercitam ancestrais, links, modos, órfãos e conflitos. A divergência de UID tem evidência simulada na [matriz](portability.md#armazenamento-e-transporte).
- **Publicação curta.** O_TMPFILE, cópia, flush, validação quando aplicável e fsync precedem link sem sobrescrita ou link temporário e replace. flock na âncora comum serializa publicação, seleção usa trava compartilhada. O descritor fica aberto durante confirmação ou cópia sem prender a trava. Nova comparação de modo, dispositivo, inode, ctime e integridade rejeita troca ou remoção. Os testes intercalam operações, inclusive mudança de modo e interrupção após link.
- **Limite correto da promessa.** Um leitor pode terminar a versão aberta. Escrita externa no mesmo inode ou alteração da origem durante a cópia pode misturar bytes. Falta sincronização durável do diretório. Morte abrupta pode deixar nome temporário inválido. Não há transação de efeitos de um script. Os contratos explicam essas fronteiras.
- **Instalação separada.** [Testes do instalador](../../scripts/test_installer.py) exercitam raiz desconhecida, conflito de XDG, alterações de arquivo, bloqueio ocupado, troca durante confirmação e SIGTERM antes da seleção. Uma candidata incompleta pode impedir desinstalação automática. A orientação de inspecionar e preservar resíduos é prudente. O inventário pressupõe marcadores confiáveis e não protege contra outro escritor hostil com o mesmo UID.

## 6. Achados classificados

P0 impede publicar, P1 deve ser resolvido antes, P2 fica para depois e P3 é opcional. Custo baixo indica alteração localizada com teste ou texto. Médio envolve mais de uma fronteira e nova jornada de integração. Confiança diz respeito à evidência, não à frequência na população.

### A01 · P1 · Recuperação · install.sh e scripts/installer.py

**Execução.** Em HOME descartável, instalar a wheel, atualizar com a mesma carga reempacotada em outro ZIP e guardar temporariamente fora da instalação apenas o integration.bash da ativa. Rodar `check` e depois `rollback` no mesmo ambiente. O primeiro retornou 0, avisou da integração indisponível e imprimiu `Rollback available`. O segundo retornou 1 por inventário divergente. O link ficou intacto. Restaurado o mesmo arquivo, o rollback voltou à predecessora.

**Causa e impacto.** A exceção de diagnóstico em `release` só vale para check. A função `recoverable` verifica a anterior, enquanto rollback também exige integridade estrita da ativa. Manter a promessa induz a seguir uma recuperação inviável sem intervenção. **Recomendação** de preservar a trava de integridade, distinguir predecessora íntegra de operação disponível e indicar restauração ou novo identificador. Estender test_optional_resource com duas versões e confirmar link inalterado. Custo baixo, confiança alta.

### A02 · P2 · Diagnóstico · rices/__main__.py

**Execução.** Na mesma ausência isolada, `rices --init bash` retornou 1 e `rices: script not found` em stderr. O check também deixou escapar essa frase. O FileNotFoundError de `bash.definition` cai no tratamento de cadastro ausente. O usuário pode investigar a biblioteca intacta. Identificar o recurso da instalação e orientar check, preservando status e canais. Testar a mensagem diretamente, inclusive stdout vazio. Custo baixo, confiança alta. Sem mudança, o aviso do instalador ainda permite reconhecer a causa.

### A03 · P1 · Validação da versão · scripts/test_distribution.py e pacote

**Inspeção e inferência determinística.** A fixture `wheels` fixa BASE em 0.1.0.dev0, substitui essa cadeia para gerar NEW e devolve caminhos derivados da constante. Com apenas a versão do pyproject alterada para 0.1.0, a substituição perde o alvo, o segundo build tenta repetir o nome em destino exclusivo e os caminhos esperados ficam errados. O instalador importa a mesma fixture. Nenhuma versão foi alterada neste ensaio.

É uma dependência do corte de versão, sem falha na suíte atual. Mantê-la sem atualização impede validar a candidata. Sincronizar BASE, exemplos e nomes do conjunto no corte, ou ler a versão do TOML e exigir a versão pública esperada em uma verificação independente da candidata. Executar ambos os conjuntos sobre os arquivos finais. Custo baixo, confiança alta.

### A04 · P2 · Robustez de testes · test_lock_and_confirmation

**Inspeção.** A espera por `confirm: ` lê um byte por vez sem prazo antes de communicate. Se a pergunta mudar e o filho aguardar stdin, o timeout posterior nunca começa. Travamento é hipótese, a execução passou. Usar prazo monotônico para o prompt inteiro com leitura sem buffer e preservar a atualização concorrente e a asserção de recusa. Custo baixo, confiança alta no caminho sem prazo. Mantê-lo deixa uma regressão capaz de exigir cancelamento manual.

### A05 · P2 · Primeiros passos · README

**Heurística.** Depois da instalação local vem o ambiente editável. Os exemplos falam em venv ativa e o primeiro bloco termina sem executar a cópia. Isso pode levar quem já selecionou current/bin a instalar de novo ou trocar o executável em avaliação. Antecipar um exemplo de cadastro e chamada na mesma biblioteca temporária, mover o preparo editável para desenvolvimento e indicar que a venv privada dispensa ativação. Custo baixo, confiança média. Sem ajuste, os comandos corretos continuam acessíveis em seções separadas.

### A06 · P2 · Espaço e manutenção · retenção do instalador

**Execução e projeção.** A seção 8 mostra aumento de 12,32 MiB com pip interno em uma atualização e zero liberação no retorno. Repetições podem consumir espaço e aumentar o trabalho de conferir todos os inventários na remoção. Informar tamanho acumulado e quantidade retida antes de considerar descarte explícito. Sem mudança, só desinstalar integralmente recupera o espaço pelo fluxo gerenciado. Custo baixo para informar, médio para alterar retenção, confiança alta na medição local e limitada na extrapolação.

## 7. Avaliação arquitetural

### Mapa das dependências efetivas

| Unidade | Responsabilidade e julgamento |
|---|---|
| [__init__.py](../../rices/__init__.py) | Marcador vazio. Importação sem configuração ou efeito de instalação. |
| [__main__.py](../../rices/__main__.py) | argparse, bifurcação antes de consumir argumentos do script, confirmação e tradução de erros. Chama storage, execution e bash. A ordem é importante para --help. Tratamento amplo de exceções perde contexto em A02. |
| [storage.py](../../rices/storage.py) | Nomes, diretórios, identidade, seleção, publicação e remoção. Usa os, fcntl, stat, ExitStack, cópia da biblioteca padrão e validação persistente de content. Selection carrega também descritores internos válidos só no contexto. |
| [content.py](../../rices/content.py) | Gramática de bytes compartilhada e política específica de shell. Não abre a biblioteca nem decide quando executar. A iteração permite verificar NUL tardio sem carregar o corpo inteiro em Python. |
| [execution.py](../../rices/execution.py) | Seleciona ou recebe Selection, consulta content, prepara procfs, herança e sinais, substitui o processo. Restaura disposições se execv falhar. A dependência de Linux é explícita. |
| [bash.py](../../rices/bash.py) | Lê recurso estático, verifica o canal e usa storage, content e execution. Fecha o escritor antes do execv. A seleção é única nos dois modos. |
| [integration.bash](../../rices/integration.bash) | Função no pai, conflito e recarga, mktemp, unlink, descritores 8/9, cabeçalho, estado e source. Repete os verbos administrativos. Mudar o vocabulário exige conferir também _RESERVED e o parser. |
| [install.sh](../../install.sh) e [installer.py](../../scripts/installer.py) | Bash resolve ferramentas, argumentos, passos, confirmação e PATH. Python isolado inspeciona wheel, trava, marcadores, inventários e seleção. A interface privada transmite campos posicionais via stdout. Mensagens extras ali podem quebrar o leitor. |
| [build-wheel.py](../../scripts/build-wheel.py) | Prepara entradas explícitas, delega a pip/setuptools e confere o ZIP contra a fonte. Independente do aplicativo instalado. |

O caminho mais difícil de alterar é `update → select → _library → _private`, seguido de preparação e `_current → _directories → _private`. A profundidade resulta da posse dos recursos. ExitStack fecha descritores inclusive no retorno antecipado. O custo de revisão está em saber quais contextos ainda estão ativos e qual pasta precisa ser reaberta sob trava. Um exemplo é o intervalo entre preparar e publicar quando aparece a pasta irmã. Essa regra atravessaria qualquer divisão por operação.

### Simplificações avaliadas

| Estrutura e alternativa | O que se mantém, risco e benefício | Custo e decisão |
|---|---|---|
| storage concentra a invariável dos dois modos. Extrair só a política de nomes ou separar por CRUD | Nomes puros seriam fáceis de mover, mas sem novo consumidor. Separar CRUD espalharia regras de trava e de versão. Hoje seleção e revalidação são compartilhadas. | Baixo para nomes, médio para operações. Manter unido enquanto a política e o backend forem únicos. |
| execution e content separados. Fundir e analisar o cabeçalho no executor | A rota convencional ficaria local. O armazenamento passaria a depender de execução, com risco de importação circular ou gramáticas divergentes. | Baixo a médio, ganho de uma importação insuficiente. Preservar ambos. |
| Canal v1 com duas marcas e arquivo sem nome. Usar consulta de modo mais source por fluxo | Preserva o caso feliz e reduz temporários. Perde seleção única ou permite interpretar um prefixo antes de falha final. Reservar status roubaria um retorno do programa. | Médio. Preservar o protocolo. A complexidade está no transporte, não na gramática. |
| Orquestração Bash e auxiliar isolado. Concentrar o fluxo em Python com lançador fino | Poderia manter os comandos e tipar resultados internos. Exige refazer descoberta de Python, duração do bloqueio, sinais e mensagens. | Alto. Adiar até haver mudanças frequentes nessa fronteira. Evitar reimplementar ZIP ou inventário em Bash. |
| Inventário completo e marcadores. Usar apenas diretório dedicado e marcador | Reduz E/S e formatação. Perde detecção de arquivo pessoal novo ou alterado dentro da venv e a base da confirmação revalidada. | Médio, perda relevante. Manter inventário e recusa conservadora. |
| Listas de arquivos e metadados no build e instalador. Importar um verificador comum | Reduz deriva. O build compara fontes e exige MIT, o instalador roda fora do clone e aceita legado. Módulo extra amplia o conjunto distribuído e compartilhar o mesmo erro enfraquece a conferência. | Médio. Manter verificações distintas e testar a compatibilidade a cada mudança de conteúdo. |
| Cadeia de versões. Guardar só a última anterior | Mantém um retorno simples, perde retornos sucessivos e exige decidir sobre ramificações após rollback, processos vivos e arquivos desconhecidos. | Médio. Preservar em 0.1.0, medir e informar primeiro, conforme A06. |

O [desenho Bash](bash.md) explica por que a carga só começa com produtor bem-sucedido, tamanho conferido e cabeçalho literal. A solução paga duas ferramentas, armazenamento transitório proporcional ao corpo e dependência de /tmp sticky até no exec integrado. O [ensaio histórico](bash-experiments.md#desempenho-local) encontrou diferença de medianas de 3,039 ms no caso mínimo convencional. A rota direta continua disponível. Os descritores ocupados são restaurados ao retorno, mas o filho comum perde os números originais e descendentes do source podem prolongar a cópia. Esses custos são aceitáveis para automações interativas.

## 8. Avaliação do instalador

As 443 linhas equivalem a cerca de 84% do volume filtrado do produto. O custo seria difícil de justificar apenas para colocar um executável no PATH. O requisito de administrar instalações independentes no mesmo HOME, preservar dados estranhos e voltar a uma versão validada muda a avaliação. O instalador já usa wheel e venv. O objeto da comparação é quem administra seu ciclo de vida.

| Caminho | Offline e Python | Bazzite, caixa e HOME compartilhada | Atualizar, voltar, remover e custo |
|---|---|---|---|
| Próprio | Wheel local, Bash, Python com venv, pip externo com --python ou ensurepip. Sem os dois é preciso preparar a ferramenta. | Identificador por sistema, lançador privado no PATH sem expor o Python da ferramenta. Evidência real anterior e host atual. | Nova venv, seleção por link, cadeia e inventários. Boa recuperação de versões íntegras, maior manutenção própria e A01. |
| Wheel e venv manual | Mesmos caminhos de pip sem índice, inclusive --without-pip com instalador externo. | Diretórios separados por usuário e sistema. Ativar ou priorizar bin inteiro também muda o Python do terminal. | Reinstalar ou criar venv vizinha. Voltar requer manter e selecionar a anterior. Conferir extras antes de apagar fica com o operador. Menos código, mais instruções. |
| Wheel em Python existente | Exige ferramenta local e ambiente que permita instalar. Wheel sozinha não isola. | Pode misturar aplicações ou expor a mesma entrada em duas caixas. | Reinstalação por artefato e remoção pelo gerenciador. Baixo custo inicial, maior risco de interferência. Inadequado como padrão. |
| pipx | Requer pipx preparado e insumos locais do instalador usado pelo pipx. Verificar bootstrap sem ensurepip em ambiente limpo antes de prometer uso offline. | Separar [PIPX_HOME e PIPX_BIN_DIR](https://pipx.pypa.io/latest/how-to/configure-paths.html) por ambiente e escolher o Python local. | Gestão por aplicativo reduz manutenção própria para usuários existentes. Reinstalar wheel anterior é uma estratégia a ensaiar. Equivalência de inventário e retorno não demonstrada. |
| uv tool | Requer uv disponível. O [modo offline](https://docs.astral.sh/uv/reference/cli/) restringe as fontes aos arquivos e cache locais. Usar Python local e evitar downloads. Candidato para dispensar bootstrap de pip. | Separar [UV_TOOL_DIR e UV_TOOL_BIN_DIR](https://docs.astral.sh/uv/reference/environment/) e PATH por sistema. | [Gestão de ferramentas](https://docs.astral.sh/uv/concepts/tools/) simplifica instalação e substituição. Verificar restauração e proteção de extras antes de trocar. Acrescenta binário e suporte a outro fluxo. |

pipx e uv foram comparados por documentação e inferência, sem execução. Nenhuma ferramenta resolve sozinha a escolha da biblioteca XDG ou a disponibilidade de interpretadores dos scripts dentro da caixa. Recomendo um caminho principal, com a venv manual como alternativa técnica. Trocar de gerenciador requer ensaiar os mesmos critérios de falha e recuperação.

### Retenção observada

Instalação fora do Git com os quatro arquivos do guia. Em Btrfs, usei dois identificadores em HOME temporário. Para o segundo, um wrapper de python3 recusou apenas a sondagem de pip, como no teste do fallback. O ensurepip e a instalação interna foram reais. Reempacotei as mesmas entradas em ZIP sem compressão para mudar o SHA-256 sem mudar a versão nem o conteúdo instalado. Após cada ação, somei `st_blocks × 512` na raiz de cada identificador, sem seguir links, equivalente a `find "$root" -printf '%b\\n'` e soma dos blocos vezes 512.

| Bytes alocados | Instalação | Após update | Após rollback | Acréscimo |
|---|---:|---:|---:|---:|
| pip externo | 151.552 | 294.912 | 294.912 | 143.360 |
| pip interno | 12.931.072 | 25.853.952 | 25.853.952 | 12.922.880 |

Uma amostra por caminho, sem medir pico nem deduplicação física. No [histórico em tmpfs](portability.md#jornada-real), três atualizações sem pip interno acrescentaram 131.072 bytes cada, com 528.384 ao final mesmo após três retornos. A retenção cresce também quando se atualiza depois de voltar. Versões fora da cadeia ativa ficam no inventário de remoção. No ensaio atual, a remoção confirmada dos dois ambientes preservou as duas cópias sintéticas em 0600.

**Decisão** de adiar a política automática. A diferença observada justifica comunicar o custo do fallback e reservar espaço. Não há evidência de frequência de atualização que compense retirar recuperação sucessiva antes da primeira versão. Uma futura limpeza precisa de prévia, escopo explícito, nova conferência e proteção de versões em uso.

## 9. Avaliação dos testes

- **Funcionais.** A fixture automática troca diretório, HOME e XDG_DATA_HOME a cada teste. Asserções sobre bytes, estado, stderr, ausência de marcadores e sobrevivência da cópia são mais informativas que verificar apenas o código de saída. Há jornadas com entrada instalada e chamadas diretas a módulos. O teste do projeto pressupõe python ao lado da CLI da venv de testes. A jornada do lançador privado tem outra topologia e precisa continuar separada.
- **Bash e despacho.** [Despacho](../../tests/test_dispatch.py) injeta leitura truncada, escrita curta, falha tardia e troca após seleção. Os testes Bash usam terminal, Ctrl+C, recarga, descritores, argumentos, opções e chamadas aninhadas. Substituir texto da definição para simular ferramenta indisponível acopla o teste à grafia. Preservar o caso com limite real de escrita e o teste do canal desvinculado. Cobertura Python do produtor não mede o consumidor.
- **Concorrência.** Barrier e Event com prazo controlam a ordem das operações durante a cópia. Oito escritores por threads verificam um vencedor NFC sem garantir disputa simultânea em toda rodada. Processos reais esperam o prompt e trocam a entrada durante a confirmação. O pseudoterminal sincroniza pelo que o usuário vê. Isso é superior a esperas fixas. Resta A04. Não extrapolar para concorrência entre máquinas.
- **Distribuição e instalação.** [Distribuição](../../scripts/test_distribution.py) exercita pacote, resolução pelo PATH, ciclo manual e recuperação. O instalador acrescenta lançador, idempotência, inventário, legado, sinal e confirmação. O cenário de SIGTERM demonstra preservação de current antes da instalação, sem cobrir todos os instantes da remoção. Snapshots de modo, conteúdo e links não provam identidade de inode. Host e caixa da suíte usam o mesmo Python. A matriz real complementa essa simulação.
- **Tempo e manutenção.** test_journey do instalador levou 14,23 s, test_cycle manual 9,76 s e test_legacy_rollback 8,33 s. A fixture wheels tem escopo de módulo e é importada nos dois módulos. Avaliar escopo de sessão para os artefatos imutáveis, mantendo HOME por teste e cópias independentes para alterações. Compartilhar só a espera limitada de confirmação entre cenários compatíveis. Manter asserções próprias de modo, troca e cancelamento. Não fundir ciclos manual e gerenciado. Os 22 testes do coletor medem a metodologia.
- **Lacunas.** A linha 21 de __main__ converte UnicodeError durante leitura da resposta. É rara com a decodificação padrão. Uma entrada com decodificador estrito poderia exercitá-la verificando preservação. A aresta 41→saída de execution está no laço de restauração em finally. execv bem-sucedido substitui o processo e uma exceção propaga após a restauração. A marca não demonstra sinal restaurado incorretamente. Se houver mudança ali, verificar disposições após execv recusado. Priorizar A01 sobre perseguir 100%.

## 10. Experiência do usuário e documentação

Avaliação heurística baseada nas jornadas executadas, sem atribuir opiniões a usuários reais.

| Perfil | O que ajuda | Onde pode haver dúvida |
|---|---|---|
| Linux com pouco Python | A abertura do [README](../../README.md) explica cópia privada e execução pelo nome. A remoção confirma pelo teclado. | Ainda é necessário obter a wheel ou preparar ferramentas. Separar obtenção, seleção do PATH e primeiro resultado visível. Evitar o desvio de A05. |
| Desenvolvedor Python | O [guia](../instalacao.md) explica venv isolada, pip externo e build. | Distinguir venv da ferramenta, venv editável de desenvolvimento e venv carregada pelo projeto. Só a última deve permanecer ativa na jornada de projeto. |
| Terminal avançado | Canais limpos, argumentos literais, lista com TAB, status e ajuda por verbo. | A função usa o PATH vigente. Após ativar projeto ou trocar versão, conferir type -a, hash e a função carregada. Falha de source pode deixar efeitos parciais. |
| Bazzite e Distrobox | Identificadores distintos e biblioteca compartilhável. Guia para falta de ensurepip e recuperação por outra instalação. | Mesmo HOME não fornece os executáveis da outra máquina. Escolher explicitamente Python e PATH em cada sessão. Um cadastro alterado afeta ambos. |

A distinção mais útil para começar é entre **ambiente de instalação** (Python e lançador locais), **biblioteca** (dados que sobrevivem à remoção) e **ambiente do projeto** (efeito de um shell confiável). O README distingue bem exec e shell, inclusive risco de exit e isolamento de pipelines. A primeira execução convencional aparece tarde. A MIT é localizável pelo título ao final. Mensagens em inglês seguem o contrato. O guia orienta atualização, rollback e remoção por yes, mais restrita que y/yes da CLI. Recuperação de resíduos exige conhecimento de links e inventários. A01 agrava esse ponto.

O [roteiro](roadmap.md) mantém a sequência de entregas e a versão de desenvolvimento. A abertura destaca etapas antigas, o final registra o estado mais recente. Os contratos detalham o que testar. A arquitetura Bash distingue projeto original de implementação. A matriz identifica revisões, simulações e relatos externos. O mapa leva às suítes separadas e às instruções de [escrita](writing.md). A conferência dos destinos locais dos links Markdown em README, guia, instruções, mapa e textos de desenvolvimento não encontrou arquivo ausente. Isso não verifica cada âncora renderizada.

### Metodologia preliminar

Na referência, 227 linhas de instruções gerais e cerca de 14,5 mil palavras nos Markdown de desenvolvimento por wc, incluindo tabelas e comandos. O volume é alto para revisar uma alteração pequena. A sobreposição de jornadas em interfaces, roteiro e README obriga a verificar exemplos em mais de um lugar. O mapa e a distinção entre proposta e contrato reduzem a necessidade de ler históricos. Manter históricos como evidência, checkpoint privado com próxima ação e medições ligadas à revisão. Em avaliação posterior, considerar apontar do roteiro para os critérios vigentes e concentrar exemplos executáveis em um destino. Não houve retomada nesta tarefa nem comparação controlada de uso de tokens.

## 11. Preparação para lançamento

### Alcance da portabilidade

| Evidência | Alcance e interpretação |
|---|---|
| Atual | Bazzite 45, Python 3.15.3, Bash 5.3.15, Btrfs na instalação e biblioteca adicional, tmpfs em /tmp, procfs presente. As 19 verificações de distribuição e instalação rodaram sem rede por namespace. |
| [Histórica funcional](portability.md#matriz) | Em 14bb47a, wheels em venv separada e 217 casos em cada 3.11.18, 3.12.16, 3.13.18, 3.14.11 e 3.15.3 no host. Não comprova todos os patches nem o instalador novo em cada versão. |
| Histórica real em caixa | Distrobox Ubuntu 24.04.5 com 3.12.3 e Bash 5.2.21, 216/217 em 0b7f7c3. Na preparação posterior, instalação com venv sem ensurepip nem pip de sistema, pip externo temporário e teste offline com bloqueio de sockets. Uso cruzado sequencial com mesmo UID, caminhos, perfis e preservação verificados conforme a matriz. Não repetido nesta auditoria. |
| Relato externo | Debian 13, Bash 5.2.37, jornada funcional em 2ab727c. Reprodução adicional do sintoma de errexit sem Rices. Sem suíte integral nesse ambiente. |
| Histórico de limites | Btrfs e tmpfs aceitaram O_TMPFILE, links, flock e distinção de caixa. Ocultação de /proc e variação de /tmp em namespace, primitivas indisponíveis e dono divergente simulados. Não há fallback transparente para falta de procfs. |
| Inspeção ou lacuna | Bash anterior a 5.2 apenas inspecionado. Não extrapolar para outros shells, volumes sem as primitivas, ASDF não exercitado ou todos os sistemas Linux. |

**errexit.** Nas duas revisões 5.2 observadas, false durante source sob set -e produz diagnóstico adicional pop_var_context e estado 1. O caso mínimo externo e a variação de formas de source sustentam a atribuição ao Bash. A divergência de stderr é real. Basta manter a ressalva visível para 0.1.0 e o teste estrito. Condicionar source altera errexit e filtrar stderr pode ocultar erros do usuário. Investigar novamente se mudarem estado, efeitos ou compromisso de suporte.

### Artefato e confiança

Uma construção nova com pip 26.1.2, setuptools 84.2.1, wheel 0.48.0 e SOURCE_DATE_EPOCH 1577836800 coincidiu por cmp com a referência local. SHA-256 `b4512147a234bb9a74d1dfd5bd1f747f91882ac24d98f98ecd5c39e7e9e8a9ad`. O [par histórico](portability.md#preparação-para-auditoria) com setuptools 77.0.3 tinha 16.309 bytes. Reprodutibilidade condicionada às fontes, README inclusive, e ferramentas.

Conferi as 13 entradas, correspondência de nomes, tamanhos e hashes declarados em RECORD, exceto o autorregistro sem hash. Seis módulos, integration.bash, cinco arquivos de metadados e licenses/LICENSE. Metadata-Version 2.4, MIT, License-File LICENSE, Python >=3.11, Linux, só extra test e entrada rices.__main__:main. A tag py3-none-any não garante portabilidade do sistema. O aviso [MIT](../../LICENSE) coincide com a wheel e o hash fixado no auxiliar. O [aviso de origem](metrics-LICENSE.txt) permanece para o coletor e adaptador, com atribuição no mapa. Eles não entram na wheel. Preservar esses avisos ao redistribuir fontes e conferir licenças próprias se vierem a incluir ferramentas externas.

O conjunto de [instalação fora do clone](../instalacao.md#instalar-fora-do-clone) funcionou com LICENSE, install.sh, scripts/installer.py e dist contendo a wheel. Guardar o par de scripts para manutenção. O guia alerta corretamente que validar o pacote executa código. CRC, lista exata, metadados, licença e inventário detectam desvios específicos. O auxiliar não autentica o produtor nem valida cada hash de RECORD como fiz nesta inspeção. Um resumo recebido junto de arquivos de procedência desconhecida não estabelece confiança. Obter todo o conjunto por canal confiável e conferir o resumo contra referência confiável antes do uso.

## 12. Avaliação quantitativa

Julgamento heurístico de 0 a 10, sem interpretação estatística. Os centésimos expressam apenas a aritmética dos pesos.

| Dimensão | Peso | Nota | Fundamentação |
|---|---:|---:|---|
| Correção funcional | 20% | 9,0 | Duas jornadas e estados verificados. Diagnóstico incorreto na instalação degradada. |
| Integridade e preservação | 20% | 9,5 | Seleção por descritor, revalidação e inventário eficazes. Remoção interrompida pode exigir intervenção. |
| Manutenibilidade | 15% | 8,0 | Fronteiras claras, mas listas, versão e critérios de recuperação precisam evoluir juntos. |
| Simplicidade arquitetural | 15% | 8,0 | Poucas dependências, protocolo pequeno, custo de contextos e dois runtimes no instalador. |
| Qualidade dos testes | 10% | 9,0 | Terminal e falhas intermediárias reais complementam injeções. Faltam combinação de A01 e prazo em A04. |
| Experiência do usuário | 10% | 7,5 | Bom uso diário, entrada longa e recuperação contraditória. |
| Portabilidade e distribuição | 5% | 8,0 | Wheel reproduzida e offline demonstrado, matriz parcial do instalador e ressalva Bash. |
| Documentação | 5% | 8,0 | Limites explícitos, histórico rastreável e alguma sobreposição entre desenvolvimento e uso. |

Média ponderada = (180 + 190 + 120 + 120 + 90 + 75 + 40 + 40) / 100 = **8,55**. Uma falha impeditiva prevaleceria sobre a nota.

## 13. Plano priorizado de melhorias

1. **Obrigatório antes do corte.** Reproduzir A01 em regressão com duas versões. Tornar a indicação de rollback compatível com o inventário exigido, preservar o aviso de CLI utilizável e confirmar que a recusa mantém a seleção. Submeter previamente qualquer mudança de contrato.
2. **Obrigatório no corte autorizado.** Resolver A03 junto da versão, atualizar os caminhos de exemplo e construir a candidata com ferramentas registradas. Conferir duas saídas equivalentes, conteúdo, licença e resumo. O hash desta auditoria vale só para dev0.
3. **Obrigatório antes de distribuir.** Rodar funcional com cobertura, Bash, instalador e distribuição na candidata. Ensaiar os quatro arquivos finais fora do Git, offline, incluindo as duas jornadas, atualização a partir da anterior, retorno e remoção preservando a biblioteca. Conferir host e caixa sem repetir automaticamente toda a matriz. Registrar ressalvas e origem do conjunto.
4. **Recomendado após o lançamento.** A02 e A05 para reduzir suporte, A04 para limitar esperas e A06 para tornar custo visível. Avaliar retenção explícita com dados de uso antes de mudar o ciclo.
5. **Dispensável para esta versão.** Reorganização por tamanho, gerenciadores adicionais como requisito, limpeza automática, supressão de stderr ou testes artificiais para fechar a cobertura.

## 14. Parecer final

**Apto após correções específicas.** Preservar a biblioteca por descritores, a separação entre conteúdo e execução, o protocolo Bash v1, a wheel com venv dedicada, o inventário e o rollback conservador. Aceitar para 0.1.0 o recorte Linux com procfs e sistema de arquivos compatível, a integração voluntária em Bash, os avisos conhecidos em 5.2.21 e 5.2.37, a retenção integral e a recuperação manual de resíduos documentada. A sequência mínima é corrigir a informação de recuperação, alinhar versão e validação e aprovar o ensaio do conjunto final. Esta revisão de desenvolvimento não constitui autorização para publicar.
