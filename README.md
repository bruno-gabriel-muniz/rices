# Rices

O Rices guarda cópias privadas de scripts no Linux. Você pode cadastrar um arquivo, listar os nomes e recuperar o conteúdo de qualquer diretório. A cópia continua disponível se você editar, mover ou apagar o original. Só o arquivo indicado é copiado.

**Primeira entrega de desenvolvimento.** Os comandos não executam scripts. Execução, atualização, remoção e integração com o Bash ficam para etapas futuras.

## Preparar o ambiente

Na raiz do checkout, use Python 3.11 ou superior com venv e pip. A instalação editável abaixo é local ao ambiente virtual. O Rices usa apenas a biblioteca padrão em execução.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[test]'
source .venv/bin/activate
rices --help
```

## Guardar e consultar

Este exemplo usa uma biblioteca temporária e cria dois arquivos de exemplo. Execute em Bash com o ambiente ativo.

```bash
(
    set -e
    pasta=$(mktemp -d)
    cd "$pasta"
    export HOME="$pasta" XDG_DATA_HOME="$pasta/dados"
    printf '%s' 'echo exemplo' > exemplo.sh
    rices add "meu projeto" exemplo.sh
    rices list
    rices read "meu projeto" > copia.sh
    cmp exemplo.sh copia.sh
    printf 'Exemplo salvo em %s\n' "$pasta"
)
```

A lista mostra `meu projeto`. O cadastro e a comparação bem-sucedidos ficam em silêncio. A leitura preserva até bytes binários e a ausência de quebra de linha final. Redirecione conteúdo desconhecido para um arquivo novo. O shell trunca um destino existente antes de chamar o Rices.

Sem as variáveis do exemplo, os arquivos ficam em `$XDG_DATA_HOME/rices/scripts/` quando XDG_DATA_HOME é absoluto. Se estiver ausente, vazio ou relativo, vale `$HOME/.local/share/rices/scripts/`. Use caminhos físicos sem links. Se `/home` for um link e você usar o local padrão, pode definir `export XDG_DATA_HOME="$(realpath "$HOME")/.local/share"` na sessão. Essa variável também afeta outros programas da sessão.

Nomes distinguem maiúsculas e minúsculas e aceitam espaços internos e acentos. Formas equivalentes em Unicode NFC colidem. Se o nome já existir, consulte `rices list` e escolha outro. Para erros de acesso, confira a origem, o proprietário e os modos da biblioteca. Consulte os [limites de nomes e armazenamento](docs/development/contracts.md). Use `--help` também em cada comando. O código de saída é 0 em sucesso, 1 para falha operacional e 2 para uso inválido.

## Desenvolvimento

Com o ambiente ativo, rode `python -m pytest`. O [mapa](DOCS-AGENTS.md) explica a cobertura e os testes isolados. Consulte também o [plano de entregas](docs/development/roadmap.md) e o [histórico de pedidos](docs/prompts/README.md).
