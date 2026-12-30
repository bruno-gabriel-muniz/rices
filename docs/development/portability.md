# Portabilidade antes da distribuição

Medição de 2026-12-29 para o [pedido](../prompts/portabilidade.md). Linux x86_64. Base `2ab727c`, correção de diagnóstico em `0b7f7c3` e sincronização do teste interativo em `14bb47a`. Os dois últimos têm produção idêntica. Sem mudança de contrato, formato ou protocolo.

## Matriz

“Integralmente” cobre build, instalação, importações, recurso Bash, CLI fora da árvore e suíte completa na combinação indicada. O empacotamento foi verificado separadamente da suíte principal editável. A matriz não certifica outras compilações, arquiteturas ou configurações.

| Origem e ambiente | Python / Bash | Revisão | Classificação | Método, resultado e limite |
|---|---|---|---|---|
| Local, Bazzite KDE, sistema | 3.15.3 / 5.3.15 | 2ab727c | Verificado parcialmente | Referência reproduzida com wheel e 215 testes, 99,61%. Diagnóstico incorreto na publicação sem procfs |
| Local, mesmo host | 3.15.3 / 5.3.15 | 14bb47a | Verificado integralmente | Wheel em venv separada, suíte do projeto 217/217 e cobertura Python 99,61% |
| Local, Bazzite, CPython temporário via uv | 3.11.18 / 5.3.15 | 14bb47a | Verificado integralmente | Wheel própria e 217/217 fora do checkout |
| Local, idem | 3.12.16 / 5.3.15 | 14bb47a | Verificado integralmente | Wheel própria e 217/217 |
| Local, idem | 3.13.18 / 5.3.15 | 14bb47a | Verificado integralmente | Wheel própria e 217/217 |
| Local, idem | 3.14.11 / 5.3.15 | 14bb47a | Verificado integralmente | Wheel própria e 217/217 |
| Local, Distrobox Ubuntu 24.04.5, sistema | 3.12.3 / 5.2.21 | 0b7f7c3 | Verificado parcialmente | Wheel local, suíte instalada 216/217. Jornada com venv aprovada. Os três casos de Ctrl+C também passaram com o teste de 14bb47a |
| Local, mesmo Ubuntu | 3.12.3 / 5.2.21 | 0b7f7c3 | Incompatibilidade confirmada | Em Bash com errexit, stderr adicional em test_errexit com false. Estado 1 correto |
| Local, host ↔ caixa | 3.15.3, 3.11.18 e 3.12.3 / 5.3.15 e 5.2.21 | 0b7f7c3 | Jornada funcional verificada | Mesmos dados Btrfs, instalações independentes, leitura, execução, atualização e remoção cruzadas |
| Local, Bazzite com namespaces e falhas injetadas | 3.15.3 / 5.3.15 | 2ab727c e 0b7f7c3 | Simulado | Restrições de /tmp, procfs, dono e primitivas de publicação descritas abaixo |
| Inspeção da função v1 | Bash anterior a 5.2 | 14bb47a | Inspecionado sem execução | Requisitos de recursos abaixo, sem piso de suporte comprovado |
| ASDF, volumes sem distinção de caixa, NFS, outras arquiteturas | — | 14bb47a | Não verificado | Sem ensaio nesses ambientes |
| Externa, Debian 13, autor | 3.12.16 / 5.2.37 | 2ab727c | Jornada funcional verificada | Wheel, instalação, dois cadastros, listagem e projeto com venv real, /tmp 1777. Sem resultado da suíte completa |
| Externa, autor | mesmo relato | 2ab727c | Incompatibilidade confirmada | /tmp 0755 impede a chamada integrada conforme previsto |
| Externa, Debian 13, [relato adicional](../prompts/distribuicao.md) | Bash 5.2.37 | sem Rices | Reprodução independente | Com set -e e arquivo contendo false, builtin source, source, command source e ponto emitiram pop_var_context e retornaram 1. Sem execução da suíte nesse ensaio |

## Ambiente e método

O host não indicou virtualização em systemd-detect-virt. KDE, HOME com componente simbólico, XDG_DATA_HOME vazio ou ausente, Btrfs e /tmp tmpfs 1777. A caixa Podman existente estava parada e voltou a esse estado após o ensaio autorizado. Nela /tmp também tinha 1777, com proprietário apresentado como 65534. Nos dois ambientes havia procfs, /usr/bin/mktemp e /usr/bin/unlink. Sem instalação global ou configuração de perfis.

A venv do projeto tinha pip 26.1.2, setuptools 84.2.1, wheel 0.48.0, Pytest 9.2.0 e coverage 7.18.1. uv 0.14.0 temporário forneceu quatro CPythons adicionais no host. Na caixa havia venv sem ensurepip e sem pip. Criamos a venv com `--without-pip` e usamos o wheel do pip via PYTHONPATH só para instalar ferramentas locais. Ausência de ferramentas de build não indica incompatibilidade da CLI.

Para repetir, em cópia descartável da revisão, com HOME e XDG_DATA_HOME sintéticos, use uma venv por versão. Com pip, setuptools e wheel disponíveis nela, execute `python -m pip wheel --no-index --no-build-isolation -w dist .` e `python -m pip install --no-index dist/rices-*.whl`. Copie somente tests para outro diretório, entre nele, confira `rices --help`, compare `rices --init bash` com [integration.bash](../../rices/integration.bash) e execute `python -m pytest -q` com Pytest instalado. Confira se a importação vem da venv. O pacote inclui o recurso idêntico ao original. Os únicos Requires-Dist observados pertencem ao extra test. O Python mínimo continua 3.11.

A [cobertura principal](../../DOCS-AGENTS.md#cli-e-testes) passou de 395/396 para 400/401 instruções, mantendo 115/116 ramos. Faltam a linha 21 de __main__.py e a saída do ramo da linha 41 de execution.py. Contando linhas não vazias sem comentários de linha em rices, passamos de 459 Python + 66 Bash = 525 para 464 + 66 = 530.

Uma execução anterior teve corrida no prompt (216/217 no host), SIGINT ignorado em job assíncrono (212/217 no 3.11) e rodada interrompida no 3.12. A combinação intermediária encontrou também um log com prefixo de cobertura. Usamos [sincronização pelo prompt](bash-experiments.md#reproduzir-interrupções), processos em primeiro plano e prefixo exclusivo na medição consolidada.

## Bash

bash -n passou nas duas versões locais. ShellCheck 0.12.0 temporário com `-s bash` não emitiu avisos. A validação comportamental em [Bash](../../tests/test_bash.py) e no [projeto](../../tests/test_project.py) inclui carga voluntária e repetida, desativação, PWD, venv, funções, exportações, posicionais, descritores 8 e 9 ocupados, aninhamento, sinais, traps, nounset, pipefail, nocasematch e errexit. Cobertura Python não mede Bash.

A função precisa de substituição de processos para a ativação documentada, declare -F, leitura delimitada com contagem e descritor, redirecionamentos e source. O [histórico do Bash](https://tiswww.case.edu/php/chet/bash/NEWS) situa `read -u` em 2.05b. Isso só impõe um limite inferior de recursos. Nenhum teste comprova que 2.05b baste. A menor versão local com a jornada foi 5.2.21 e a menor com toda a suíte verde foi 5.3.15.

Reprodução independente em diretório descartável no Ubuntu, sem a CLI:

```bash
printf 'false\n' > falha
bash --noprofile --norc -c 'set -e; f(){ builtin source ./falha; }; g(){ f; }; g'
```

O Bash 5.2.21 emitiu duas mensagens pop_var_context. O mesmo ocorreu com source, command source e ponto. Depois do início do corpo valem os efeitos do Bash. Capturar stderr esconderia mensagens legítimas e condicionar source alteraria errexit. Preservamos o [contrato](contracts.md#quarta-entrega-aprovada) e o teste que exige stderr vazio. O resultado local e o relato externo cobrem apenas 5.2.21 e 5.2.37.

## Repetir o compartilhamento

Use dois Bash limpos, cada um com sua própria instalação no PATH. Execute os blocos diretamente em cada ambiente. Não encaminhe comandos ao host. Em A, dentro do HOME compartilhado, crie uma pasta nova e anote só o nome mostrado.

```bash
base=$(mktemp -d "$HOME/.rices-check.XXXXXXXX") || exit 1
printf '%s\n' "${base##*/}"
cd "$base" || exit 1
export HOME="$PWD" XDG_DATA_HOME="$(pwd -P)/dados"
printf '#!/usr/bin/env python3\nimport sys\nprint(sys.executable)\n' > origem
rices add teste origem
rices teste
```

Em B, substitua o nome pelo valor anotado. Confirme os bytes com read antes da chamada.

```bash
cd "$HOME/.rices-check.XXXXXXXX" || exit 1
export HOME="$PWD" XDG_DATA_HOME="$(pwd -P)/dados"
rices list
rices read teste
rices teste
XDG_DATA_HOME="$(pwd -P)/outros" rices list
printf 'echo novo\n' > outra
rices update teste outra
```

Em A, `rices read teste` deve mostrar a atualização. Execute `rices remove teste` e confirme com y. Em B, `rices list` deve ficar vazio. Saia dos shells e descarte apenas a pasta criada. Os caminhos físicos podem ter prefixos diferentes. O XDG independente ficou vazio e o HOME padrão funcionou também por alias simbólico.

No ensaio real, a caixa consultou e atualizou a cópia do host e observou a remoção confirmada nele. O mesmo shebang env python3 escolheu 3.11.18 ou 3.15.3 conforme o PATH do host e 3.12.3 na caixa. A carga persistente funcionou com venv já ativa. O caminho direto /usr/bin/python3.15 funcionou no host e deu 1 na caixa. Via env, o programa ausente deu 127. A biblioteca compartilhada não fornece os executáveis.

## Armazenamento e transporte

- Em Btrfs e tmpfs funcionaram nomes Demo e demo distintos, publicação por O_TMPFILE e link físico via procfs, flock, atualização e remoção. A suíte cobre concorrência local. O ensaio cruzado foi sequencial. Mesmo UID efetivo nos dois lados, diretórios 0700 e cópias 0600. Diretório 0755 real e UID divergente simulado por substituição de geteuid foram recusados.
- Injetar EOPNOTSUPP em os.open para O_TMPFILE, fcntl.flock ou os.link durante add retornou 1 com Operation not supported e nenhuma publicação. O diagnóstico é genérico. Sem /proc em namespace Bubblewrap, add e update em 2ab727c confundiam ENOENT com origem ou cadastro ausente. Os [dois testes de regressão](../../tests/test_storage.py) falharam antes da correção. Repetir com /proc oculto confirmou o diagnóstico de publicação e a preservação da cópia. Execução direta falha ao expor o descritor e a função já carregada falha na abertura de /proc/self/fd/9.
- Com a definição carregada por arquivo, Bubblewrap permitiu variar apenas a visão de /tmp. 1777 e 1700 funcionaram. Ausência, 0700 privado, 0755, 0777 e 0000 falharam na pré-condição. 1555 passou pelo sticky bit e falhou no mktemp por falta de escrita. TMPDIR personalizado, inclusive inexistente, não mudou o destino. Os testes também simulam ferramenta ausente, falha de abertura e de unlink.
- A exigência é conservadora e adequada ao /tmp compartilhado confiável. Sticky bit por si só não autentica o proprietário da pasta. O canal ainda exige arquivo regular do usuário, 0600, vazio, desvinculado e aberto para anexar. Não deduzir confiança só pelo modo nem exigir UID 0 visível em toda caixa.
- **Proposta sem aprovação**, para futura revisão do [transporte v1](bash.md#protocolo-python-e-bash-v1). Avaliar diretório privado 0700 do usuário, com ancestrais confiáveis, sem links e com criação, abertura e desvinculação ancoradas no mesmo diretório validado. Preservar as verificações do canal. Aceitaria alguns sistemas sem /tmp compartilhado adequado, ao custo de novas verificações contra troca de caminho e possível auxiliar. Apenas obedecer a TMPDIR não oferece essas garantias.

## Alternativas consideradas antes da etapa 5

| Opção | Instalar e localizar | Atualizar, remover e manter |
|---|---|---|
| Wheel | Artefato único instalado por ferramenta Python, sem isolamento próprio | Reinstalar a nova wheel ou remover o pacote com a mesma ferramenta. Exige processo de build |
| Venv dedicada | Uma por ambiente, bin no PATH da sessão ou caminho absoluto, requer venv e instalador | Trocar a wheel ou recriar a venv. Remover só o ambiente dedicado. Pouca manutenção no projeto |
| pipx | Isolamento por aplicação, exige pipx e diretório de comandos no PATH | Gerencia reinstalação e remoção. Separar destinos no HOME comum |
| uv tool | Isolamento por ferramenta, requer uv e seleção de Python e PATH | Gerencia substituição e remoção. Separar ferramentas e entradas entre host e caixa |
| Instalador Bash | A etapa 6 verifica a wheel local e publica current | Atualização em venv nova, recuperação da predecessora e remoção por inventário |

A etapa 5 adotou wheel local com venv dedicada. pipx e uv tool continuam sem ensaio.

## Distribuição local

Em 2026-12-30, no Bazzite 45 x86_64 com Python do sistema 3.15.3 e Bash 5.3.15, duas construções de `9549fe4` com as ferramentas da matriz produziram arquivos idênticos de 15.129 bytes. A [verificação](../../scripts/build-wheel.py) exige seis módulos Python, integration.bash e cinco entradas dist-info. Nenhum arquivo de desenvolvimento acompanha a instalação. A versão local +upgrade existe apenas na árvore temporária. A produção em rices permanece idêntica a 80d8e93, sem necessidade de repetir as cinco versões.

Para reproduzir os quatro [testes de distribuição](../../scripts/test_distribution.py) sem rede, use Bubblewrap onde namespaces forem permitidos. O checkout fica somente para leitura e os dados temporários desaparecem ao final.

```bash
bwrap --unshare-net --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --chmod 1777 /tmp \
  --setenv HOME /tmp --setenv XDG_DATA_HOME /tmp/data \
  .venv/bin/python -B -m pytest -p no:cacheprovider -q scripts/test_distribution.py
```

Na preparação autorizada de uma candidata, forneça ao Pytest a versão pública prevista no plano de lançamento, por exemplo `RICES_EXPECTED_VERSION=0.1.0`. Passe essa variável ao namespace se ele limpar o ambiente. O teste de metadados compara esse valor independente com o campo Version da wheel base. A fixture lê a versão de `pyproject.toml` e gera uma variante local distinta para a atualização. Rode os testes de distribuição e instalador juntos sobre as fontes da candidata.

As duas instalações simulam host e caixa com o mesmo Python e HOME. O ensaio usou pip interno e pip externo com --python em venv criada sem pip. O segundo caminho evita ensurepip. Não houve novo ensaio em Distrobox real, ASDF ou Python compilado sem ensurepip. Para incompatibilidade, o teste altera Requires-Python em uma cópia descartável. A interrupção por SIGTERM ocorre entre criação da venv e instalação, antes de trocar o PATH. A falha de instalação usa wheels ausente, inválida e incompatível. O teste de permissão exige usuário sem privilégios.

A jornada compara nomes, modos e hashes da biblioteca, da segunda instalação e do projeto. Eventos sintéticos distinguem execução explícita de efeitos indevidos. O cache de ferramentas fica fora do HOME de teste, pois pip pode não criar .cache. O [guia](../instalacao.md) passou a orientar o uso do instalador na etapa 6. A suíte funcional e a do coletor são independentes.

## Instalador Bash

No mesmo host, em 2026-12-30, Bash 5.3.15 e Python 3.15.3, código de `93afaa5` com README atualizado para o build final. Repita o comando Bubblewrap acima com `scripts/test_installer.py scripts/test_distribution.py`. A [suíte do instalador](../../scripts/test_installer.py) reutiliza as duas wheels e a biblioteca sintética. Ela cobre os dois caminhos de pip, indisponibilidade simulada de ferramentas, sinal durante atualização, confirmação concorrente e recusa de arquivos estranhos. O HOME simbólico usa um link para o diretório temporário com espaços. A segunda instalação simula outra caixa. A matriz de outras versões, ASDF e Distrobox real não foi reexecutada para o instalador.

A medição separada em Btrfs sob /var/tmp, com HOME e TMPDIR temporários, pip externo e venv sem pip, somou st_blocks × 512 sem seguir links. Wheel de 15.259 bytes, instalação de 147.456 bytes (144 KiB). A versão sintética +upgrade de 15.356 bytes levou o total a 286.720 bytes (280 KiB). O acréscimo persistente e o maior acréscimo observado na árvore temporária durante a atualização foram 139.264 bytes (136 KiB). Amostras com espera de 5 ms entre varreduras podem perder picos breves. Não use esses valores como mínimo de espaço livre. Blocos, compressão e versão do Python variam. A venv com pip interno pode ocupar muito mais.

A contagem sem linhas vazias nem comentários de linha continua em 530 no produto. O instalador soma 213 linhas em install.sh e 213 no auxiliar Python. Os testes próprios somam 235 linhas além das funções compartilhadas. Bash controla argumentos, ferramentas, fluxo e confirmação. A biblioteca padrão trata ZIP, metadados, bloqueio por descritor, inventários e operações de arquivos. Isso mantém o instalador independente da versão instalada. Na regressão do diagnóstico, a ausência isolada do recurso Bash exigiu um teste próprio para distinguir aviso de falha da CLI. Mantenha também o teste de colisão de XDG antes de criar diretórios.

Passaram 12 testes do instalador e 4 de distribuição juntos sem rede. Fora dessa suíte, passaram 217 testes funcionais, com 400/401 instruções e 115/116 ramos (99,61%), e 22 do coletor. `bash -n install.sh` passou. ShellCheck ausente no PATH. A cobertura Python do produto não mede o instalador.

## Preparação para auditoria

Em 2026-12-30, fontes da wheel em `e267a6c`, validação consolidada em `f3dcbf6`. A [licença MIT](../../LICENSE) do produto segue a [OSI](https://opensource.org/license/mit). O [guia de empacotamento](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/#license) indica setuptools 77.0.3 para PEP 639. Python 3.15.3, pip 26.1.2 e wheel 0.48.0 no build. Duas construções por versão de setuptools, com destinos novos, passaram em cmp dentro de cada par.

| setuptools | Bytes | SHA-256 de rices-0.1.0.dev0-py3-none-any.whl |
|---|---:|---|
| 84.2.1 | 16310 | `b4512147a234bb9a74d1dfd5bd1f747f91882ac24d98f98ecd5c39e7e9e8a9ad` |
| 77.0.3 | 16309 | `bc9ce8bbcc4dd46e54c8dc8a1a72baed53cb9311b598c0a9476dca02df63b938` |

O artefato principal ficou em `dist/pre-auditoria/`. As 13 entradas seguem o [contrato](contracts.md#wheel-mit-e-compatibilidade). O SHA-256 identifica os bytes desta construção. Alterar o README muda os metadados. Um módulo extra em rices/ era aceito pelo instalador. A regressão em test_unlisted_module exige recusa antes de criar a instalação. Há testes de licença adulterada, ausente, campos incoerentes, entrada indevida e retorno ao legado. Em ensaio separado, o instalador e a wheel reconstruídos de `f653c36` criaram uma instalação real no host. O novo instalador atualizou, diagnosticou, restaurou a seleção original e removeu com confirmação.

### Jornada real

| Ambiente | Python e Bash | Resultado |
|---|---|---|
| Bazzite 45 | 3.15.3 e 5.3.15 | pip externo do sistema, atualizações, recuperação, remoção e reinstalação |
| Distrobox Ubuntu 24.04.5 | 3.12.3 e 5.2.21 | Python do sistema sem pip e sem ensurepip, com venv. [pip externo temporário](../instalacao.md#python-sem-ensurepip) 26.1.2 via PATH, alvo explícito /usr/bin/python3 |

Use diretório temporário compartilhado, HOME sintético, XDG_DATA_HOME separado da instalação e Bash sem perfis nos dois sistemas. No ensaio, a caixa Podman existente, identificada pelo rótulo Distrobox, imagem e os-release interno, iniciou parada e voltou a esse estado após conferir sessões e processos. Usamos podman exec com UID comum, ambiente limpo e arquivos locais fora do checkout. Instalação e repetição nos dois ambientes, check, importação privada sem pip na venv, entrada e comparação da saída de --init bash com o recurso passaram. Em outro ensaio no Ubuntu, um filtro seccomp local aos processos negou socket e connect. A criação de socket falhou como previsto. Instalação, check, consulta, recurso e remoção passaram offline. Antes e depois, a disponibilidade de pip e ensurepip no sistema permaneceu igual e rices ausente do Python base.

No host cadastramos um exec com shebang /usr/bin/python3 e um shell para entrar no projeto e ativar a venv local de cada sistema. Listagem, leitura dos dois corpos, execução com espaço e argumento vazio, versão de Python, carregamento voluntário em Bash limpo, diretório e sys.prefix passaram em ambos. Conferimos inventários, seleção e a outra instalação durante a jornada. Após a remoção do host, a caixa continuou funcional e a biblioteca manteve os mesmos arquivos, modos, inodes e hashes. Reinstalação, nova consulta e execução nos dois sistemas passaram. Os hashes dos arquivos sintéticos .bashrc, .bash_profile, .profile e .tool-versions permaneceram iguais. Removemos as instalações descartáveis com confirmação.

No tmpfs compartilhado, somando st_blocks × 512 sem seguir links, o host ocupou 135168, 266240, 397312 e 528384 bytes após a base e três atualizações sintéticas sucessivas (+test1 a +test3). Cada uma acrescentou 131072 bytes. Três rollbacks seguiram os links esperados até a primeira seleção, sempre com 528384 bytes. O instalador conserva todas as versões até a desinstalação. Não extrapole essa medida para Btrfs ou para venv com pip interno.

### Verificações

Passaram bash -n nos dois arquivos e ShellCheck 0.12.0 temporário com -s bash. O único aviso inicial SC2016 apontava as variáveis literais na instrução de PATH. O formato agora escapa os cifrões explicitamente e test_install confere a linha entregue ao usuário. Nenhuma supressão.

No Bazzite passaram 217 testes funcionais, entre eles 33 de Bash, 16 de despacho e 1 de projeto. Cobertura do produto estável em 400/401 instruções e 115/116 ramos (99,61%). Permanecem __main__.py linha 21 e a saída da linha 41 de execution.py. Em Bubblewrap sem rede passaram os 15 testes do instalador e 4 de distribuição. Separadamente passaram os 22 do coletor. Sem linhas vazias e comentários de linha, produto 530, instalador 443 (213 Bash e 230 Python, antes 426), testes próprios do instalador 287. A jornada Ubuntu não reexecutou a matriz funcional. Permanece a ressalva anterior sobre stderr com errexit.
