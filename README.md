# Rices

Guarde um script uma vez e execute-o pelo nome, de qualquer pasta do Linux.

```bash
rices add backup ./backup.sh
rices backup
```

O Rices guarda uma cópia do arquivo. Você pode mover ou apagar o original. Se editar o original, use `rices update` para substituir a cópia.

**[Instalar](#instalar-para-uso-local) · [Primeiro exemplo](#primeira-automação) · [Comandos](#comandos) · [Escrever scripts](#como-escrever-scripts) · [Pedir ajuda à IA](#como-pedir-ajuda-à-ia)**

## Comandos

Clique na tarefa para ver como usar o comando. Substitua `NOME` pelo apelido que você escolheu e `ARQUIVO` pelo caminho do script.

| Quero… | Comando |
| --- | --- |
| [Guardar um script](#cadastrar-e-executar) | `rices add NOME ARQUIVO` |
| [Executar com ou sem argumentos](#cadastrar-e-executar) | `rices NOME [ARG ...]` |
| [Listar os nomes](#listar-e-consultar) | `rices list` |
| [Ver o modo de cada script](#listar-e-consultar) | `rices list --long` |
| [Ler ou recuperar a cópia](#listar-e-consultar) | `rices read NOME` |
| [Substituir a cópia](#atualizar-e-remover) | `rices update NOME ARQUIVO` |
| [Excluir um cadastro](#atualizar-e-remover) | `rices remove NOME` |
| [Ativar a integração com Bash](#entrar-em-um-projeto-no-bash-atual) | `source <(rices --init bash)` |
| [Manter a pasta ou a venv ativa](#entrar-em-um-projeto-no-bash-atual) | `rices add --shell NOME ARQUIVO` |
| [Consultar a ajuda](#ajuda) | `rices --help` |

## Instalar para uso local

**Linux · Bash · Git · Python 3.11+ com venv e pip · internet**

Versão em desenvolvimento. Copie os blocos em ordem no mesmo terminal. Se algum passo falhar, pare e consulte o [guia de instalação](docs/instalacao.md).

**1. Baixe o Rices.** Se já clonou o projeto, abra a pasta do repositório e pule para o passo 2.

```bash
git clone https://github.com/bruno-gabriel-muniz/Rices.git && cd Rices
```

**2. Prepare o pacote.**

```bash
build=$(mktemp -d) &&
python3 -m venv "$build/venv" &&
"$build/venv/bin/python" -m pip install 'setuptools>=77.0.3' wheel &&
"$build/venv/bin/python" scripts/build-wheel.py "$build"
```

**3. Instale e confira.** Se compartilhar a pasta pessoal com uma Distrobox, use um nome diferente em cada ambiente, como `ubuntu-dev` no lugar de `bazzite-pc` nos passos 3 e 4.

```bash
bash install.sh install --env bazzite-pc --wheel "$build"/rices-*-py3-none-any.whl &&
bash install.sh check --env bazzite-pc
```

**4. Ative neste terminal.** Repita apenas este bloco ao abrir outro Bash.

```bash
export PATH="$HOME/.local/opt/rices/bazzite-pc/current/bin:$PATH"
hash -r
rices --help
```

Se aparecer a ajuda, está pronto. A venv do Rices dispensa ativação. Guarde a pasta do repositório para [atualizar, voltar à versão anterior ou desinstalar](docs/instalacao.md). [Usa Python sem ensurepip?](docs/instalacao.md#python-sem-ensurepip)

## Primeira automação

Cole o bloco abaixo para criar o comando `saudar`. Ele usa uma biblioteca temporária e apaga o arquivo de origem antes de executar a cópia.

```bash
(
    set -e
    pasta=$(mktemp -d)
    trap 'rm -rf -- "$pasta"' EXIT
    export XDG_DATA_HOME="$pasta/dados"
    cd "$pasta"
    cat > ola.sh <<'SCRIPT'
#!/bin/bash
printf 'Olá, %s!\n' "$1"
SCRIPT
    rices add saudar ola.sh
    rm -- ola.sh
    rices saudar "Bruno"
)
```

Você verá `Olá, Bruno!`. O exemplo termina sem deixar o cadastro na sua biblioteca.

## Guia dos comandos

### Cadastrar e executar

Se você já tem um arquivo `backup.sh`, escolha um nome curto para ele.

```bash
rices add backup ./backup.sh
rices backup
rices backup "$HOME/Meus documentos"
```

A última chamada passa o caminho inteiro como primeiro argumento. Tudo depois do nome vai para o script, inclusive `--help`. Para nomes com espaços, use aspas, como em `rices "meu backup"`.

O cadastro copia **um arquivo**. Programas, pastas e arquivos auxiliares usados pelo script precisam estar disponíveis onde você o executar. Os nomes `add`, `list`, `read`, `update` e `remove` são reservados.

### Listar e consultar

```bash
rices list
rices list --long
rices read backup
```

A lista curta mostra só os nomes. A lista detalhada mostra também o modo de execução.

| Modo | O que acontece ao terminar |
| --- | --- |
| `exec` | O terminal continua na pasta e no ambiente anteriores. É o padrão. |
| `shell` | As mudanças feitas no Bash atual podem permanecer. Requer a [integração com Bash](#entrar-em-um-projeto-no-bash-atual). |

Perdeu o original? `rices read` devolve o conteúdo exato, sem executar o script. Escolha um **arquivo novo** para evitar sobrescrever outro.

```bash
rices read backup > backup-recuperado.sh
```

### Atualizar e remover

```bash
rices update backup ./backup-novo.sh
rices read backup
```

A atualização troca o conteúdo de um cadastro existente e mantém o nome e o modo. Para mudar o modo, guarde uma cópia, remova o cadastro e cadastre novamente.

```bash
rices remove backup
```

Digite `y` ou `yes` para confirmar. Pressione Enter para cancelar. **A exclusão da cópia é irreversível.** O arquivo original e os efeitos de execuções anteriores permanecem.

### Entrar em um projeto no Bash atual

Use `--shell` quando quiser continuar trabalhando na pasta ou no ambiente que o script preparou. Primeiro, ative a integração no Bash em que vai trabalhar.

```bash
source <(rices --init bash)
type -t rices
```

O resultado esperado é `function`. Repita a ativação em cada nova sessão. Se houver conflito com uma função ou alias, abra um Bash limpo.

Salve o exemplo abaixo em `entrar.sh`. Ajuste o caminho para um projeto que já tenha uma venv em `.venv`.

```bash
#!/bin/bash
cd "$HOME/Projetos/JokerTask" || return 1
source .venv/bin/activate || return 1
```

Na pasta onde salvou o arquivo, cadastre-o e faça a primeira chamada.

```bash
rices add --shell jokertask ./entrar.sh
rices jokertask
pwd
command -v python
```

Confira a pasta do projeto e o caminho do Python em `.venv/bin`. Da próxima vez, com a integração ativa, basta digitar `rices jokertask`. Para sair da venv, use `deactivate`.

### Ajuda

```bash
rices --help
rices add --help
rices remove --help
```

Troque `add` ou `remove` pelo comando que quer consultar. A ajuda do Rices está em inglês.

## Avançado

### Como escrever scripts

Comece pelos comandos que você já digita no terminal. Coloque as etapas em um arquivo e transforme o que muda a cada execução em argumentos. Por exemplo, salve este script como `listar.sh`.

```bash
#!/bin/bash
pasta="${1:-.}"
if [[ ! -d "$pasta" ]]; then
    printf 'Pasta inexistente: %s\n' "$pasta" >&2
    exit 1
fi
ls -A -- "$pasta"
```

```bash
rices add arquivos ./listar.sh
rices arquivos
rices arquivos "$HOME/Meus documentos"
```

- **Interpretador.** A primeira linha, chamada *shebang*, escolhe o programa que lê o arquivo. Em `exec`, use `#!/bin/bash` para Bash ou `#!/usr/bin/env python3` para Python. Sem essa linha, o Rices usa `/bin/bash`.
- **Argumentos.** No Bash, `$1` é o primeiro argumento. Em `${1:-.}`, o ponto indica a pasta atual quando o argumento falta ou está vazio. Use `"$@"` para repassar todos os argumentos sem perder espaços.
- **Caminhos.** A execução começa onde você chamou o Rices. Para acessar sempre a mesma pasta, use um caminho como `"$HOME/Projetos"`.
- **Falhas.** Em `exec`, `exit 1` encerra o script com erro. Em `shell`, prefira `return 1`, pois `exit` pode fechar seu terminal.

### Como pedir ajuda à IA

Se um script ficar longo ou precisar de muitas adaptações entre máquinas, peça a uma IA que o escreva por etapas. Informe o sistema, o modo do Rices, os caminhos que mudam e o resultado esperado. Você pode adaptar este pedido.

> Uso Bash no Bazzite e em uma Distrobox Ubuntu. Quero um script para `rices add --shell` que receba a pasta do projeto como primeiro argumento e ative a venv em `.venv`. Verifique a pasta e o arquivo de ativação antes de mudar de diretório. Aceite caminhos com espaços. Em caso de erro, explique a causa e use `return`. Não instale pacotes nem altere o `.bashrc`. Mostre como testar com um projeto temporário.

Substitua senhas e tokens por valores fictícios antes de compartilhar código. Revise especialmente comandos que apagam arquivos, instalam programas ou enviam dados. Teste com arquivos descartáveis em um Bash separado antes de usar o script no seu terminal habitual.

### Limites da integração

Use `--shell` apenas com scripts Bash de confiança. Se incluir um shebang, use `#!/bin/bash`, `#!/usr/bin/bash` ou `#!/usr/bin/env bash`, sem opções. O Rices carrega o arquivo com `source`. Variáveis, funções, opções e alterações no `PATH` podem persistir mesmo após uma falha. Chame o script diretamente para manter os efeitos. Pipelines e subshells podem isolá-los.

A integração usa `/proc/self/fd`, `/usr/bin/mktemp`, `/usr/bin/unlink` e um `/tmp` confiável com *sticky bit*. Se apenas a integração falhar, use `command rices NOME` para um cadastro convencional. Consulte os [limites da integração](docs/development/bash.md) e os [avisos de set -e no Bash 5.2.21 e 5.2.37](docs/development/portability.md#bash).

## Armazenamento e confiança

As cópias ficam em `$HOME/.local/share/rices` ou em `$XDG_DATA_HOME/rices` quando a variável contém um caminho absoluto. Use um caminho XDG sem links simbólicos. Atualizar ou desinstalar o Rices preserva a biblioteca.

Todo script executado tem acesso aos recursos da sua conta. Confira a cópia com `rices read NOME`. Se compartilhar a biblioteca entre ambientes, evite gravar nela com versões antigas do Rices. Veja [como resolver conflitos](docs/development/contracts.md#quarta-entrega-aprovada).

## Documentação

[Instalação e manutenção](docs/instalacao.md) · [Contratos dos comandos](docs/development/contracts.md) · [Jornadas de terminal](docs/development/interfaces.md) · [Voltar aos comandos](#comandos)

## Desenvolvimento e contribuição

### Preparar o ambiente

Para contribuir, execute na raiz do repositório com uma venv de desenvolvimento separada.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[test]'
.venv/bin/python -m pytest
```

Consulte o [mapa de trabalho](DOCS-AGENTS.md) e o [roteiro](docs/development/roadmap.md).

## Licença

Rices é distribuído sob a [licença MIT](LICENSE), copyright 2026 bruno-gabriel-muniz. O coletor de métricas e seu adaptador mantêm a [licença de origem](docs/development/metrics-LICENSE.txt).
