# Rices

O Rices guarda cópias privadas de scripts no Linux. Você pode cadastrar um arquivo, listar os nomes, recuperar o conteúdo e executar cópias convencionais pelo nome de qualquer diretório. A cópia continua disponível se você editar, mover ou apagar o original. Só o arquivo indicado é copiado.

**Integração Bash v1 disponível.** Você pode gerenciar cópias convencionais (`exec`) e persistentes (`shell`) e atualizar ambas. A remoção exige confirmação explícita. Carregue a integração opcional com `source <(rices --init bash)` em um Bash limpo com o executável confiável no PATH.

## Preparar o ambiente

Na raiz do checkout, use Python 3.11 ou superior com venv e pip. A instalação editável abaixo é local ao ambiente virtual. O Rices usa apenas a biblioteca padrão em execução.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[test]'
source .venv/bin/activate
rices --help
```

## Bazzite e Distrobox

Use uma venv diferente em cada ambiente. Com o checkout compartilhado, escolha nomes distintos no lugar de `.venv` nos comandos acima, como `.venv-bazzite` e `.venv-ubuntu`, de preferência fora do checkout. Confirme o Python com `python3 --version` e o comando com `type -a rices` antes de carregar a integração. Ao trocar de venv ou versão no ASDF, confira também `command -v python3`. A caixa precisa das próprias ferramentas para criar e instalar na venv.

Com HOME compartilhado e sem XDG_DATA_HOME, as duas instalações podem ver os mesmos cadastros. Atualizar ou remover em uma afeta a outra. Para separar as bibliotecas, defina um XDG_DATA_HOME absoluto diferente em cada ambiente, sem links simbólicos. Confira o proprietário e use um volume Linux sensível à caixa com permissões Unix, O_TMPFILE, flock, links físicos e acesso a `/proc/self/fd`.

Verifique `rices read NOME` e as dependências no ambiente da chamada. Um caminho do host pode faltar na caixa. Um script com `#!/usr/bin/env python3` usa o Python do PATH atual. No Bash 5.2.21 do Ubuntu, uma falha sob `set -e` durante a carga persistente pode gerar avisos adicionais do próprio Bash. Veja a [matriz e o ensaio entre ambientes](docs/development/portability.md).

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

Use `--shell` apenas para conteúdo confiável que pretende carregar no próprio Bash. A função usa `source` e concede ao script os privilégios da sua sessão. O script pode mudar o ambiente ou encerrar o Bash. Sem shebang você declara que o conteúdo serve para Bash. Com shebang, use `#!/bin/bash`, `#!/usr/bin/bash` ou `#!/usr/bin/env bash` sem opções. Qualquer byte NUL invalida a cópia persistente. A validação não verifica sintaxe nem segurança.

`update` preserva o modo. Uma cópia persistente inválida deixa a anterior intacta. Para mudar de modo, guarde a origem, confirme a remoção e cadastre novamente. Nesse intervalo outro processo pode ocupar o nome.

## Entrar em um projeto no Bash atual

Confira `command -v rices` e use um executável de confiança. Para ativar só nesta sessão, rode `source <(rices --init bash)` e confira se `type -t rices` imprime `function`. A substituição de processos pode esconder uma falha do gerador. Em caso de conflito com funções ou alias, use um Bash limpo. Você pode repetir o carregamento. O Rices não edita arquivos de inicialização.

Para experimentar, abra `bash --noprofile --norc` com o executável instalado no PATH. Execute o bloco nessa mesma sessão. Ele cria uma biblioteca e um projeto temporários com uma venv real.

```bash
pasta=$(mktemp -d) || exit 1
export XDG_DATA_HOME="$pasta/data"
cd "$pasta" || exit 1
mkdir JokerTask
python3 -m venv --without-pip JokerTask/env
export JOKER_DIR="$pasta/JokerTask"
cat > jokertask.sh <<'SCRIPT'
cd "$JOKER_DIR" || return 1
source env/bin/activate || return 1
export JOKER_ATIVO=sim
onde() { printf '%s\n' "$PWD"; }
SCRIPT
source <(rices --init bash)
type -t rices
rices add --shell jokertask ./jokertask.sh
rices jokertask
onde
printf '%s\n' "$VIRTUAL_ENV" "$JOKER_ATIVO"
command -v python
```

Confira, em ordem, `function`, o caminho de JokerTask, o de JokerTask/env, `sim` e o de JokerTask/env/bin/python. O script depende de JOKER_DIR e do arquivo de ativação, que ficam fora da cópia. Para um projeto permanente, adapte o caminho e revise o conteúdo antes do cadastro.

Use `deactivate` para sair da venv. Para desativar a integração, execute `unset -f rices __rices_v1_run __rices_v1_kind __rices_v1_temp` ou encerre esse Bash. Desativar a integração mantém os cadastros e os efeitos do script, inclusive o diretório atual. Confira o caminho em `$pasta` antes de excluir a pasta de demonstração.

### Limites da integração

- Um cadastro `exec` roda em outro processo. Com a função, um cadastro `shell` roda no Bash da chamada. Chame diretamente para manter os efeitos. Pipelines, subshells, substituições e segundo plano podem isolá-los. Use `return` para devolver um estado. `exit` pode fechar sua sessão.
- O script pode mudar opções, funções, traps e PATH, inclusive qual executável será usado depois. Valem as regras de escopo de funções do Bash para `local`, `declare` e posicionais. As opções `set -e` e `set -u` podem encerrar a sessão. Uma falha após o início do script pode deixar mudanças parciais.
- Testado em Bash 5.3.15 no Linux. Cada chamada integrada por nome precisa de /proc, /tmp confiável com sticky bit, espaço para o transporte, /usr/bin/mktemp e /usr/bin/unlink. TMPDIR não muda esse destino. Se faltar apenas um requisito do transporte, use `command rices NAME` para um cadastro convencional. Ele também precisa de procfs. Gerenciamento e ajuda dispensam o transporte.
- Os descritores 8 e 9 do chamador são restaurados no retorno normal ou com erro. O filho convencional perde acesso aos números originais. Durante o `source`, 9 expõe a cópia temporária já desvinculada e pode ser herdado por descendentes, adiando sua liberação. Um comentário inicial desloca a numeração de linhas em uma. Interrupção antes da desvinculação pode deixar um arquivo privado vazio. Consulte a [arquitetura](docs/development/bash.md) para os limites da validação.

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
