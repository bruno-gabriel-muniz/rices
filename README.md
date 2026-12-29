# Rices

O Rices guarda cópias privadas de scripts no Linux. Você pode cadastrar um arquivo, listar os nomes, recuperar o conteúdo e executar cópias convencionais pelo nome de qualquer diretório. A cópia continua disponível se você editar, mover ou apagar o original. Só o arquivo indicado é copiado.

**Quarta entrega em desenvolvimento.** Você pode gerenciar cópias convencionais (`exec`) e persistentes (`shell`) e atualizar ambas. A remoção exige confirmação explícita. Carregue a integração opcional com `source <(rices --init bash)` em um Bash limpo com o executável confiável no PATH.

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

Sem as variáveis do exemplo, os arquivos convencionais ficam em `$XDG_DATA_HOME/rices/scripts/` quando XDG_DATA_HOME é absoluto. Se estiver ausente, vazio ou relativo, vale `$HOME/.local/share/rices/scripts/`. No local padrão, o caminho de `HOME` pode conter links simbólicos. A partir de `.local`, use diretórios sem links. Se definir `XDG_DATA_HOME` absoluto, use um caminho sem links em toda a hierarquia.

Nomes distinguem maiúsculas e minúsculas e aceitam espaços internos e acentos. Formas equivalentes em Unicode NFC colidem. Se o nome já existir, consulte `rices list` e escolha outro. Para erros de acesso, confira a origem, o proprietário e os modos da biblioteca. Consulte os [limites de nomes e armazenamento](docs/development/contracts.md). Consulte a ajuda de gerenciamento com `rices --help`, `rices add --help`, `rices list --help` ou `rices read --help`. O código de saída é 0 em sucesso, 1 para falha operacional e 2 para uso inválido.

A pasta irmã `shell/` é reservada a scripts persistentes. Inspecione-a antes de adotar esta versão, pois a localização determina o modo. Os cadastros existentes em `scripts/` ficam intactos. Evite misturar versões na mesma biblioteca, inclusive com HOME compartilhado. Clientes antigos ignoram `shell/` e podem criar um homônimo. Em caso de conflito, pare os escritores, preserve cópias privadas separadas, confira conteúdo, dono e permissões e retire as entradas conflitantes antes de recadastrar cada uma com nome distinto.

## Guardar scripts para Bash

Com a venv ativa, use esta biblioteca descartável para comparar os modos.

```bash
(
    pasta=$(mktemp -d) || exit 1
    export XDG_DATA_HOME="$pasta/data"
    cd "$pasta" || exit 1
    printf '%s\n' 'echo pronto' > comum
    printf '%s\n' 'export PROJETO=demo' > ambiente
    rices add init comum
    rices add --shell projeto ambiente
    rices list --long
    rices read projeto
)
```

Os cadastros ficam em silêncio. A lista imprime `exec` e `init` na primeira linha, `shell` e `projeto` na segunda, com uma tabulação entre os campos. A ordem é a mesma de `rices list`, que mostra só os nomes. A leitura imprime `export PROJETO=demo` sem alterar o ambiente. Sem carregar a função, uma chamada como `rices projeto` nesse exemplo retorna 1 e avisa em stderr que falta integração. Nenhum arquivo de inicialização é alterado.

Use `--shell` apenas para conteúdo confiável que pretende carregar no próprio Bash. A função usa `source` e concede ao script os privilégios da sua sessão. O script pode mudar o ambiente ou encerrar o Bash. Para desativar a integração use `unset -f rices __rices_v1_run __rices_v1_kind __rices_v1_temp`. Sem shebang você declara que o conteúdo serve para Bash. Com shebang, use `#!/bin/bash`, `#!/usr/bin/bash` ou `#!/usr/bin/env bash` sem opções. Qualquer byte NUL invalida a cópia persistente. A validação não verifica sintaxe nem segurança.

`update` preserva o modo. Uma cópia persistente inválida deixa a anterior intacta. Para mudar de modo, guarde a origem, confirme a remoção e cadastre novamente. Nesse intervalo outro processo pode ocupar o nome.

## Executar um cadastro

Em Bash, com o ambiente virtual ativo, crie e execute dois exemplos convencionais em uma biblioteca temporária.

```bash
(
    set -e
    pasta=$(mktemp -d)
    cd "$pasta"
    export HOME="$pasta" XDG_DATA_HOME="$pasta/dados"

    cat > ola.sh <<'SCRIPT'
#!/bin/bash
printf 'Olá, %s!\n' "$1"
SCRIPT

    cat > argumentos.py <<'SCRIPT'
#!/usr/bin/env python3
import sys
print(sys.argv[1:])
SCRIPT

    rices add "olá em Bash" ola.sh
    rices add argumentos argumentos.py
    rices "olá em Bash" Bruno
    rices argumentos "pasta com espaços" "" --help --option=value
)
```

A chamada em Bash imprime `Olá, Bruno!`. A chamada em Python imprime `['pasta com espaços', '', '--help', '--option=value']`. Cada argumento depois do nome chega ao script na ordem original. Use as aspas do seu shell para preservar espaços e caracteres especiais. `rices --help` abre a ajuda do Rices e `rices argumentos --help` encaminha a opção para o script.

O interpretador vem do shebang. Para texto sem shebang o Rices usa `/bin/bash`. A chamada ocorre no seu diretório atual, com seu ambiente e os mesmos canais de entrada, saída e erro. O Rices devolve o estado de saída do programa iniciado, inclusive se o script retornar 1 ou 2. Antes de iniciar o interpretador, usa 1 para falhas operacionais, como cadastro ausente ou interpretador inacessível, e 2 para nome ou sintaxe inválidos. Quando o shebang delega a seleção ao `env`, este costuma retornar 127 para um programa ausente e 126 quando o encontra mas não consegue iniciá-lo. Veja os [detalhes e limites de execução](docs/development/contracts.md#segunda-entrega-aprovada).

Scripts rodam com seus privilégios e podem modificar arquivos e acessar recursos disponíveis no ambiente. Inspecione a cópia com `rices read NOME` quando precisar verificar seu conteúdo. Alterações de diretório e de variáveis dentro do script ficam no processo executado e em seus descendentes. Esse comportamento vale para o modo `exec`.

## Atualizar um cadastro

Para substituir a cópia convencional de `meu projeto`, use `rices update "meu projeto" ./novo.sh`. O comando aceita as mesmas origens de `add`, mantém o nome e o modo privado 0600 e retorna em silêncio. Ele só publica a cópia após preparar todos os bytes. Use `rices read "meu projeto"` para conferir o conteúdo e `rices "meu projeto"` para executá-lo explicitamente.

Chamadas que já abriram a versão antiga podem terminá-la. Novas chamadas abrem a cópia publicada. Se outro processo do Rices mudar o cadastro durante a preparação, a atualização falha. Consulte as [garantias e limites do armazenamento](docs/development/contracts.md#terceira-entrega-aprovada).

## Remover um cadastro

Execute `rices remove "meu projeto"`. O aviso identifica o cadastro e informa que a remoção é irreversível. Digite `y` ou `yes` e pressione Enter para confirmar. O comando ignora maiúsculas e espaços nas pontas. Pressione Enter em branco ou responda `n` ou `no` para cancelar. A confirmação vem de stdin e o aviso e os diagnósticos vão para stderr.

A remoção bem-sucedida e o cancelamento voluntário retornam 0. O cancelamento voluntário emite uma mensagem. Resposta desconhecida, fim de entrada antes da linha completa, cadastro ausente ou alterado e erros de armazenamento retornam 1. Nome ou sintaxe inválidos retornam 2. Ctrl+C durante a confirmação retorna 130. Se outra chamada atualizar ou remover o cadastro enquanto o aviso está aberto, a aprovação perde a validade.

A remoção apaga somente a cópia interna. O original, os outros cadastros e o diretório da biblioteca permanecem. Uma execução que já abriu a cópia pode continuar. Para ajuda de gerenciamento, use `rices update --help` ou `rices remove --help`.

## Desenvolvimento

Com o ambiente ativo, rode `python -m pytest`. O [mapa](DOCS-AGENTS.md) explica a cobertura e os testes isolados. Consulte também o [plano de entregas](docs/development/roadmap.md) e o [histórico de pedidos](docs/prompts/README.md).
