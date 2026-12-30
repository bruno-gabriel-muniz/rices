# Distribuição local no Linux

## Instalar uma wheel

Use uma wheel confiável. Para produzi-la, veja [como construir](#construir-a-wheel). Execute os blocos na mesma sessão Bash, como usuário comum, e pare se algum comando falhar. Comece em um Bash limpo, sem funções ou aliases conflitantes. Nenhum passo exige ativar a venv do Rices, usar sudo ou editar arquivos de inicialização.

Escolha um identificador simples e exclusivo por ambiente, como `bazzite-pc`, `ubuntu-trabalho` ou `ubuntu-estudo`. Cada instalação ocupa uma pasta nova dentro dele. Mesmo com HOME compartilhado, faça a instalação separadamente no host e em cada caixa, com o Python daquele ambiente. Não reutilize um PATH herdado que contenha lançadores de outro ambiente.

Ajuste o caminho absoluto da wheel e do Python. Use um Python 3.11+ com venv e ensurepip. Confira se o diretório pessoal e os ancestrais do destino são confiáveis, graváveis e permitem execução. Use nomes sem barras, espaços ou dois-pontos para o identificador. Espaços no HOME funcionam. Dois-pontos no caminho impedem seu uso no PATH.

```bash
wheel="$PWD/dist/rices-0.1.0.dev0-py3-none-any.whl"
py=/usr/bin/python3
base="$HOME/.local/opt/rices/bazzite-pc"
destino="$base/a"
"$py" -I -c 'import sys, venv, ensurepip; print(sys.executable, sys.version); sys.exit(sys.version_info < (3, 11))' &&
test -f "$wheel" &&
mkdir -p -m 700 -- "$base" &&
mkdir -m 700 -- "$destino" &&
"$py" -I -m venv "$destino/venv" &&
"$destino/venv/bin/python" -I -m pip --isolated --require-virtualenv install --no-index --no-deps "$wheel"
```

Se algum passo falhar, pare. Se o destino existir, inclusive como link, escolha outra pasta. Nunca continue uma criação parcial por cima de arquivos existentes. Verifique o pacote antes de expor o comando. Para a wheel acima, espere `0.1.0.dev0`, a ajuda e a definição Bash disponível.

```bash
"$destino/venv/bin/python" -I -c 'from importlib.metadata import version; print(version("rices"))' &&
"$destino/venv/bin/rices" --help &&
"$destino/venv/bin/rices" --init bash > /dev/null &&
mkdir -m 700 -- "$destino/bin" &&
ln -sT -- "$destino/venv/bin/rices" "$destino/bin/rices"
```

## Escolher o comando na sessão

Em cada novo Bash, defina `destino` com o caminho escolhido. Inspecione primeiro `type -a rices`. Se o PATH contiver outra versão do Rices, comece com um PATH sem ela. Se houver conflito, veja o [diagnóstico](#diagnóstico-e-alternativas). Guarde o PATH da sessão uma única vez, antes de acrescentar o diretório. Use somente o diretório do link, para manter Python e pip do projeto ativo.

```bash
destino="$HOME/.local/opt/rices/bazzite-pc/a"
path_original=$PATH
export PATH="$destino/bin:$path_original"
hash -r
type -a rices
type -P rices
rices --help
```

O caminho externo deve ser `$destino/bin/rices`. Sem integração já é possível usar [cadastro, leitura](../README.md#guardar-e-consultar) e execução convencional. Para persistentes, confira o conteúdo com `rices read NOME` e carregue a função voluntariamente somente com o executável confiável selecionado.

```bash
source <(rices --init bash)
type -t rices
```

Espere `function`. Confira os [requisitos e riscos do Bash](../README.md#limites-da-integração). A função consulta o PATH a cada despacho. Uma venv ativada ou um script pode mudar a escolha. Confira novamente antes de executar. Em 5.2.21 e 5.2.37 há [evidência de mensagens adicionais com errexit](development/portability.md#bash).

## Atualizar e recuperar

Guarde a wheel anterior e o caminho da instalação funcional. Em um Bash novo, repita a instalação com a nova wheel e `destino="$base/b"`, incluindo a verificação e a criação do link. Só depois de confirmar a versão, selecione `b` no bloco de PATH. Confira `rices list --long` e `rices read NOME`. A função antiga continua carregada em sessões abertas. Mesmo que as duas wheels usem o protocolo v1, prefira um Bash novo com o novo caminho e carregue a integração novamente.

A troca é manual, sem garantia de atomicidade ou recuperação automática. Se houver interrupção, instalação parcial, recurso ausente ou Python removido, mantenha o destino defeituoso fora do PATH. Volte a selecionar `a` em um Bash limpo. Se a base Python sumiu, outras venvs que dependem dela também podem falhar. Recrie em uma pasta nova com um Python funcional e a wheel conhecida. Não mova a venv, pois os lançadores podem conter caminhos absolutos.

## Desinstalar e reinstalar

Saia das sessões com a função carregada. Em Bash sem integração, identifique a pasta exata que criou. Inspecione o link e o local do pacote antes de prosseguir. Pare se a venv estiver danificada, se os caminhos forem alheios ou se a localização do pacote não estiver nessa venv.

```bash
destino="$HOME/.local/opt/rices/bazzite-pc/a"
readlink -- "$destino/bin/rices"
"$destino/venv/bin/python" -I -m pip --isolated --require-virtualenv show rices
```

Para remover somente essa instalação, confira o destino do link e confirme a remoção do pacote pelo pip.

```bash
test "$(readlink -- "$destino/bin/rices")" = "$destino/venv/bin/rices" &&
unlink -- "$destino/bin/rices" &&
"$destino/venv/bin/python" -I -m pip --isolated --require-virtualenv uninstall rices
hash -r
type -a rices
```

Repita apenas para as outras versões que deseja retirar. Restam a pasta e a venv sem o aplicativo. Se o pip falhar, o link já pode ter sido retirado. Inspecione a pasta antes de qualquer limpeza manual. Abra uma sessão sem esses caminhos ou restaure `export PATH="$path_original"` se o PATH não tiver sofrido outras alterações desde a seleção. Reveja eventuais ajustes manuais no shell. Outro comando homônimo pode voltar a aparecer.

A [biblioteca](../README.md#guardar-e-consultar) fica fora da instalação, em `$XDG_DATA_HOME/rices` com XDG absoluto ou `$HOME/.local/share/rices` por padrão. Não use `rices remove` para desinstalar. Reinstale em pasta nova e confira `rices list --long` com o mesmo HOME e XDG. Alterar um **cadastro** compartilhado afeta todos os ambientes. Para dados separados, escolha XDG_DATA_HOME absoluto distinto sem links. Use o mesmo UID e um volume Linux sensível à caixa com permissões Unix, flock, O_TMPFILE, links físicos e procfs. Confira interpretadores e dependências em cada lado.

## Diagnóstico e alternativas

- **Python incorreto ou ASDF**. Confira `type -a python3` e `python3 -I -c 'import sys; print(sys.executable, sys.prefix, sys.base_prefix)'`. Se os prefixos diferirem, você está em outra venv. Escolha o executável base explicitamente. Com ASDF, confira `asdf which python3` no diretório da versão desejada e mantenha essa versão instalada.
- **Sem venv, pip ou ensurepip**. Escolha outro Python já disponível ou solicite as ferramentas do ambiente. Se venv funcionar e houver outro Python local com pip que aceite `--python`, substitua a verificação inicial por uma sem o import de ensurepip e as duas últimas linhas da criação pelos comandos abaixo. Use o mesmo pip com `--python` para show e uninstall. Sem instalador local compatível, interrompa a instalação.
- **Arquivo ausente, wheel inválida ou versão incompatível**. Confira o caminho absoluto, a versão do Python e reconstrua a partir das fontes confiáveis. Não ignore Requires-Python. Se `--init bash` falhar mesmo com a ajuda disponível, verifique `integration.bash` com `pip show -f rices` pelo Python da instalação e recrie a partir da wheel verificada.
- **Permissão negada ou destino ocupado**. Confira proprietário, espaço e montagem com execução permitida. Escolha uma pasta privada nova. Não force links nem altere permissões de terceiros.
- **Comando inesperado**. Use `type -a rices`, `alias rices`, `declare -F rices`, `hash -r`, `type -P rices` e `readlink -f -- "$(type -P rices)"`. Uma função ou alias pode preceder o arquivo. Para a CLI sem integração, chame o caminho absoluto verificado. Para integrar, abra um Bash limpo e escolha o PATH de novo.

Com `ferramenta` apontando para o Python que tem pip, em destino novo já reservado pelo mkdir exclusivo, use

```bash
"$py" -I -m venv --without-pip "$destino/venv" &&
"$ferramenta" -I -m pip --isolated --python "$destino/venv/bin/python" install --no-index --no-deps "$wheel"
```

## Construir a wheel

Na raiz do repositório, use Python 3.11+ com venv e pip. Se a [venv de desenvolvimento](../README.md#preparar-o-ambiente) já contém setuptools 68+ e wheel, use seu Python diretamente no último comando. Para preparar ferramentas separadas, escolha um diretório novo.

```bash
ferramentas=$(mktemp -d) &&
python3 -m venv "$ferramentas/build" &&
"$ferramentas/build/bin/python" -m pip install 'setuptools>=68' wheel &&
"$ferramentas/build/bin/python" scripts/build-wheel.py
```

A preparação pode precisar de rede. Com as ferramentas locais, a construção usa pip sem índice nem isolamento adicional. O [script](../scripts/build-wheel.py) copia apenas entradas explícitas para uma área nova, fixa a data de empacotamento, confere a lista completa e os bytes do pacote e grava `dist/rices-0.1.0.dev0-py3-none-any.whl`. Para repetir sem substituir arquivos, passe outro diretório como argumento. Compare com `cmp` usando as mesmas ferramentas e fontes. A tag any descreve o pacote Python puro. O Rices requer Linux.

Pytest e coverage pertencem ao extra test. Nenhuma dependência Python externa é necessária em execução. A [licença do coletor](development/metrics-LICENSE.txt) acompanha as ferramentas de desenvolvimento. O pacote não declara autoria ou licença própria.
