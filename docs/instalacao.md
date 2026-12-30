# Distribuição local no Linux

## Instalar uma wheel

Execute Bash na raiz do checkout, como usuário comum. Mantenha [install.sh](../install.sh) junto de [scripts/installer.py](../scripts/installer.py) para gerenciar as versões. O uso diário independe deles. Use apenas uma [wheel construída localmente](#construir-a-wheel) ou recebida de fonte confiável. Os testes de instalação executam código do pacote. A validação de nome, metadados, conteúdo e compatibilidade pelo pip não autentica a origem.

Escolha um identificador diferente por ambiente, mesmo entre duas caixas Ubuntu com HOME compartilhado. Exemplos incluem `bazzite-pc`, `ubuntu-dev` e `ubuntu-trabalho`. Use de 1 a 64 caracteres ASCII, começando com letra minúscula e continuando com letras minúsculas, dígitos ou hífens. Instale separadamente em cada ambiente com o Python local. O instalador não cria caixas nem encaminha chamadas ao host.

```bash
bash install.sh --help
wheel="$PWD/dist/rices-0.1.0.dev0-py3-none-any.whl"
bash install.sh install --env bazzite-pc --wheel "$wheel" --python /usr/bin/python3
```

Pare em caso de erro. Todos os comandos de gestão aceitam uma vez `--env NAME` (obrigatório) e `--python PATH` (opcional, padrão `python3`). Apenas `install` e `update` exigem e aceitam `--wheel FILE`. Use um arquivo local no formato `rices-VERSÃO-py3-none-any.whl` do projeto. Para caminhos iniciados com hífen use o prefixo `./`. A ajuda é independente.

Use Linux com Bash, utilitários dirname, mkdir e chmod, Python 3.11+ e, para instalar ou atualizar, venv. O instalador procura pip com `--python` no interpretador escolhido e no python3 do PATH. Cria a venv sem pip e usa o instalador externo. Na ausência dele usa o pip incluído via ensurepip na nova venv. Sem ambos, escolha outro Python local já equipado. O pip instala sem índice, dependências adicionais ou cache. Nenhuma etapa do instalador exige rede, sudo, alteração do ASDF ou ativação de venv. Com ASDF, confira `asdf which python3` e mantenha o interpretador instalado.

A pasta privada em `$HOME/.local/opt/rices/bazzite-pc` contém versões em diretórios exclusivos. O link relativo `current` seleciona uma delas. Cada versão guarda a venv e um lançador que chama a entrada instalada com Python isolado e sem gravar bytecode. Repetir a mesma wheel (SHA-256) com a seleção íntegra não cria outra cópia. Para bytes diferentes, mesmo com número de versão igual, use `update`.

## Escolher o comando na sessão

O instalador é um processo filho. Execute no terminal atual, após conferir que não há outro Rices, alias ou função conflitante no Bash limpo.

```bash
export PATH="$HOME/.local/opt/rices/bazzite-pc/current/bin:$PATH"
hash -r
type -a rices
type -P rices
rices --help
bash install.sh check --env bazzite-pc
```

Espere o diretório acima com apenas `rices`. Python e pip do projeto continuam disponíveis. O instalador não edita arquivos de inicialização. Evite compartilhar uma seleção fixa em .bashrc entre host e caixas. Abra um novo terminal para descartar a seleção temporária.

A CLI convencional já funciona. Para persistentes, leia a cópia com `rices read NOME`, confira os [limites da integração](../README.md#limites-da-integração) e carregue voluntariamente a função em Bash limpo.

```bash
source <(rices --init bash)
type -t rices
```

Espere `function`. A função consulta o PATH a cada chamada. Confira a seleção após ativar projetos. Em Bash 5.2.21 e 5.2.37 há [avisos adicionais com errexit](development/portability.md#bash).

## Atualizar e recuperar

```bash
bash install.sh update --env bazzite-pc --wheel /caminho/para/nova/rices-0.1.0.dev0-py3-none-any.whl
bash install.sh check --env bazzite-pc
rices list --long
```

A atualização exige versão gerenciada íntegra. A nova venv é preparada no destino final, sem mover a antiga. A validação fora da árvore confere importação, versão, entrada, ajuda e integração. A troca de `current` usa substituição atômica no mesmo diretório. Antes da troca, uma falha preserva a seleção anterior. A atomicidade vale para o link. Não há transação dos demais arquivos, garantia de durabilidade após queda de energia ou atualização de processos abertos.

Para voltar à predecessora verificada da versão selecionada, execute

```bash
bash install.sh rollback --env bazzite-pc
bash install.sh check --env bazzite-pc
```

Cada recuperação segue mais um passo para trás, até a primeira versão. As versões permanecem no disco até a desinstalação. Reserve espaço para outra venv e temporários do pip a cada atualização. Depois de cada troca, abra um Bash limpo, selecione o PATH e recarregue a integração se usada. A função já carregada conserva sua implementação anterior.

## Desinstalar e reinstalar

```bash
bash install.sh uninstall --env bazzite-pc
```

Confira ambiente, caminho e versões. Digite `yes` e Enter para remover a instalação inteira. Enter sozinho, outra resposta, Ctrl+C ou EOF antes da confirmação cancelam. A confirmação não mantém bloqueio. O instalador verifica novamente a seleção e os inventários antes de retirar o link e apagar os itens identificados. Arquivos desconhecidos, alterados ou ausentes impedem a remoção. Feche as sessões com a função ou o caminho antigos. Revise ajustes pessoais feitos à mão.

A [biblioteca](../README.md#guardar-e-consultar) fica em `$XDG_DATA_HOME/rices` quando XDG_DATA_HOME é absoluto ou `$HOME/.local/share/rices` por padrão. Mantenha os caminhos separados da árvore de instalação. Para reinstalar, repita a instalação e confira `rices list --long` com o mesmo HOME e XDG. Alterações de cadastro afetam todos os ambientes que compartilham dados. Para separá-los use XDG_DATA_HOME absoluto distinto sem links. A biblioteca requer o mesmo UID e volume Linux sensível à caixa com permissões Unix, flock, O_TMPFILE, links físicos e procfs.

## Diagnóstico e alternativas

- `check` funciona em leitura. Mostra Python selecionado, ferramentas, caminho, resolução pelo PATH recebido, versão, interpretador instalado e situação da recuperação quando disponíveis. Ausência de ferramentas de instalação pode impedir uma atualização sem afetar a CLI existente. A integração requer /usr/bin/mktemp, /usr/bin/unlink e /tmp gravável com sticky bit. A falta isolada de integration.bash permite uso convencional. A falta de /proc/self/fd também afeta publicação na biblioteca.
- O processo não vê o estado interno do shell pai. Confira `type -a rices`, `alias rices`, `declare -F rices`, `hash -r`, `type -P rices` e `readlink -f -- "$(type -P rices)"`. Verifique o Python com `type -a python3` e `python3 -I -c 'import sys; print(sys.executable, sys.prefix, sys.base_prefix)'`.
- Use HOME absoluto confiável, sem controles nem dois-pontos. Espaços e componentes simbólicos do HOME são aceitos. Abaixo dele use diretórios reais do usuário sem escrita de grupo ou terceiros, execução permitida, flock e suporte a links. Marcadores privados associam caminho, dispositivo e inode ao ambiente e à versão. O inventário registra tipos, modos, inodes, destinos de links e hashes de arquivos. Não mova, edite ou use a venv para instalar outras ferramentas. Uma instalação manual anterior exige outro identificador.
- O bloqueio coordena instaladores na mesma raiz. Em caso de ocupação aguarde o outro processo e repita. Use ferramentas, PATH, interpretadores e diretórios confiáveis. A verificação não protege de um processo hostil com o mesmo UID ou privilégios superiores que altere arquivos simultaneamente.
- Após falha, examine `current` com `readlink` e rode `check`. Uma candidata parcial em `release-*`, um link `.next-*` ou arquivos de remoção interrompida podem permanecer. A remoção não é atômica. Preserve esses itens, confira a pasta indicada na saída e compare com backup antes de qualquer limpeza manual. Não force a troca nem apague pastas por padrão de nome. Se a seleção funciona, uma nova atualização usa pasta nova. Se identidade, integridade ou Python não puderem ser recuperados, instale uma wheel conhecida com outro identificador e confira os cadastros. O rollback depende do inventário e de um interpretador anterior funcional. Não restaura arquivos externos.

## Construir a wheel

Na raiz do repositório, use Python 3.11+ com venv e pip. Se a [venv de desenvolvimento](../README.md#preparar-o-ambiente) já contém setuptools 77.0.3+ e wheel, use seu Python diretamente no último comando. Para preparar ferramentas separadas, escolha um diretório novo.

```bash
ferramentas=$(mktemp -d) &&
python3 -m venv "$ferramentas/build" &&
"$ferramentas/build/bin/python" -m pip install 'setuptools>=77.0.3' wheel &&
"$ferramentas/build/bin/python" scripts/build-wheel.py
```

A preparação pode precisar de rede. Com as ferramentas locais, a construção usa pip sem índice nem isolamento adicional. O [script](../scripts/build-wheel.py) copia apenas entradas explícitas para uma área nova, fixa a data de empacotamento, confere a lista completa, a entrada, os metadados MIT e os bytes do pacote e de LICENSE e grava `dist/rices-0.1.0.dev0-py3-none-any.whl`. Para repetir sem substituir arquivos, passe outro diretório como argumento. Compare com `cmp` usando as mesmas ferramentas e fontes. A tag any descreve o pacote Python puro. O Rices requer Linux.

Pytest e coverage pertencem ao extra test. Nenhuma dependência Python externa é necessária em execução. A [licença do coletor](development/metrics-LICENSE.txt) acompanha as ferramentas de desenvolvimento. O Rices tem [licença MIT](../LICENSE) própria.
