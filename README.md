# Rices

**Suas automações, a um comando de distância.**

O Rices guarda cópias privadas dos seus scripts no Linux e permite executá-las pelo nome de qualquer diretório do terminal.

Cadastre `backup.sh` com `rices add backup backup.sh` e execute a cópia com `rices backup`. Com a integração opcional para Bash, um comando como `rices entrar-projeto` também pode mudar de pasta e deixar a venv do projeto ativa no terminal atual.

## Instalar para uso local

Use Linux, Bash e Python 3.11 ou superior. Na raiz do checkout, [construa uma wheel local](docs/instalacao.md#construir-a-wheel) ou use uma cópia de origem confiável. O exemplo usa a wheel da versão de desenvolvimento atual. Ajuste o caminho se necessário e escolha um identificador diferente para cada ambiente, como o host e uma caixa Distrobox.

```bash
bash install.sh install --env bazzite-pc --wheel dist/rices-0.1.0.dev0-py3-none-any.whl &&
export PATH="$HOME/.local/opt/rices/bazzite-pc/current/bin:$PATH" &&
hash -r &&
type -a rices &&
rices --help
```

Confira se o primeiro caminho em `type -a rices` é o lançador que acabou de selecionar. A venv dedicada ao Rices já é usada pelo lançador e dispensa ativação no uso diário. O instalador usa o arquivo local e deixa os perfis do shell intactos. O [guia de instalação](docs/instalacao.md) cobre diagnóstico, atualização, rollback e remoção.

## Primeira automação

Com `rices` no PATH, execute em Bash. O exemplo usa uma biblioteca descartável e roda a cópia a partir de outra pasta, depois de apagar o arquivo original.

```bash
(
    set -e
    pasta=$(mktemp -d)
    trap 'rm -rf -- "$pasta"' EXIT
    export HOME="$pasta" XDG_DATA_HOME="$pasta/dados"
    cd "$pasta"
    cat > ola.sh <<'SCRIPT'
#!/bin/bash
printf 'Olá, %s!\n' "$1"
SCRIPT

    rices add saudar ola.sh
    rices list
    rm -- ola.sh
    mkdir outro
    cd outro
    rices saudar mundo
)
```

A lista mostra `saudar` e a execução imprime `Olá, mundo!`. Para guardar suas automações de uso diário, use `rices add NOME ARQUIVO` fora do exemplo, no seu ambiente habitual. O cadastro copia apenas o arquivo indicado. Programas, arquivos e outras dependências mencionados no script continuam externos.

## Entrar em um projeto no Bash atual

A integração opcional carrega uma função na sessão. Abra um Bash limpo com o executável confiável no PATH. O exemplo cria um projeto e uma venv descartáveis. A mudança de diretório e a ativação persistem no Bash do exemplo até seu encerramento.

```bash
(
    set -e
    pasta=$(mktemp -d)
    trap 'rm -rf -- "$pasta"' EXIT
    export HOME="$pasta" XDG_DATA_HOME="$pasta/dados"
    export PROJETO="$pasta/projeto"
    cd "$pasta"
    python3 -m venv --without-pip "$PROJETO/.venv"
    cat > entrar.sh <<'SCRIPT'
cd "$PROJETO" || return 1
source .venv/bin/activate
SCRIPT

    source <(rices --init bash)
    type -t rices
    rices add --shell entrar-projeto entrar.sh
    rices entrar-projeto
    printf '%s\n' "$PWD" "$VIRTUAL_ENV"
    command -v python
)
```

A saída mostra `function`, o caminho do projeto, o da venv e o do Python nela. Para usar com seu projeto, revise o conteúdo, ajuste os caminhos e execute `source <(rices --init bash)` e a chamada cadastrada diretamente na sessão em que quer trabalhar. Confira `type -t rices` após carregar a integração. Se houver conflito com um alias ou função, use um Bash limpo. Para sair da venv do projeto, use `deactivate`. Para descartar a função, encerre o Bash em que a carregou.

### Limites da integração

- Use `--shell` apenas com conteúdo confiável e destinado ao Bash. A função carrega a cópia com `source`, com os privilégios da sua sessão. O script pode mudar variáveis, diretório, funções e PATH. Uma falha pode deixar efeitos parciais. Use `return` para devolver um estado. `exit` pode encerrar o Bash.
- Chame diretamente para manter os efeitos. Pipelines, subshells e substituições de comando podem isolá-los. A validação do cadastro verifica o formato, incluindo o shebang Bash quando presente e a ausência de bytes NUL. A revisão de sintaxe e segurança fica a cargo do autor.
- A integração requer procfs, `/tmp` confiável com sticky bit e os utilitários `/usr/bin/mktemp` e `/usr/bin/unlink`. Se só o transporte integrado falhar, use `command rices NOME` para executar um cadastro convencional com procfs. No Bash 5.2.21 e 5.2.37, uma falha durante a carga sob `set -e` pode emitir avisos adicionais. Consulte a [matriz Linux](docs/development/portability.md#bash) e os [limites da integração](docs/development/bash.md).

## Comandos

| Comando | O que faz |
| --- | --- |
| `rices add NOME ARQUIVO` | Guarda uma cópia convencional. |
| `rices add --shell NOME ARQUIVO` | Guarda um script para o Bash da sessão. |
| `rices NOME [ARG ...]` | Executa a cópia e encaminha os argumentos após o nome. |
| `rices list [--long]` | Lista nomes em ordem. A forma longa inclui o modo `exec` ou `shell`, seguido de TAB. |
| `rices read NOME` | Escreve os bytes exatos da cópia em stdout. |
| `rices update NOME ARQUIVO` | Substitui a cópia e preserva o modo. |
| `rices remove NOME` | Remove só a cópia cadastrada, após confirmação. |
| `rices --init bash` | Emite a função que pode ser carregada no Bash. |
| `rices --help` | Mostra a ajuda. Use também `rices add --help` e as demais subajudas. |

Para remover, digite `y` ou `yes` e pressione Enter. Responda `n`, `no` ou pressione Enter em branco para cancelar. A confirmação é lida de stdin e o aviso vai para stderr. Ao redirecionar `rices read`, escolha um arquivo de destino novo. O shell pode truncar um destino existente antes da leitura.

Uma execução convencional usa o interpretador do shebang ou `/bin/bash` quando ele está ausente. Ela recebe o diretório, ambiente e canais da chamada e devolve o estado do programa. A CLI usa 1 para falha operacional e 2 para uso inválido antes de iniciar o programa.

## Armazenamento e confiança

As cópias ficam em `$XDG_DATA_HOME/rices` se o caminho for absoluto, ou em `$HOME/.local/share/rices` por padrão. A instalação e a biblioteca são separadas. Atualizar ou desinstalar o aplicativo preserva os cadastros. Os scripts ficam em `scripts/` ou `shell/`, conforme o modo. Use caminhos XDG sem links simbólicos e preserve o dono e as permissões privadas da biblioteca.

Cadastre e execute apenas scripts confiáveis. Use `rices read NOME` para inspecionar a cópia. O gerenciamento dos cadastros deixa seu conteúdo inativo. A execução explícita concede ao script acesso aos recursos disponíveis para seu usuário. Evite que versões antigas escrevam na mesma biblioteca, pois podem criar um nome que já existe em `shell/`. Consulte as [orientações para conflitos](docs/development/contracts.md#quarta-entrega-aprovada).

## Documentação

- [Instalação, atualização, recuperação e desinstalação](docs/instalacao.md)
- [Detalhes dos comandos e limites do armazenamento](docs/development/contracts.md)
- [Jornadas de terminal](docs/development/interfaces.md)

## Desenvolvimento e contribuição

### Preparar o ambiente

Na raiz do checkout, crie uma venv de desenvolvimento separada e instale o projeto em modo editável.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[test]'
.venv/bin/python -m pytest
```

O [mapa de trabalho](DOCS-AGENTS.md) reúne as instruções do projeto e as verificações de cobertura, distribuição e instalador. Consulte o [roteiro](docs/development/roadmap.md) antes de propor mudanças.

## Licença

Rices é distribuído sob a [licença MIT](LICENSE), copyright 2026 bruno-gabriel-muniz. O coletor de métricas e seu adaptador mantêm a [licença de origem](docs/development/metrics-LICENSE.txt).
