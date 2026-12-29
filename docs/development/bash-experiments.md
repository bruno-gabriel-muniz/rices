# Ensaios da quarta entrega

Investigação de 2026-12-29, base funcional `2edc2e2`, checkout em `ab77433`. Linux, Bash 5.3.15, Python 3.15.3, usuário sem privilégios. Resultados de protótipos descartáveis para o [pedido](../prompts/2026-12-29-bash.md). Na data do ensaio, o executável instalado e os [contratos](contracts.md) estavam como na terceira entrega.

## Como repetir

Criar diretório temporário privado, entrar nele e iniciar `env -i HOME="$PWD" XDG_DATA_HOME="$PWD/data" XDG_CONFIG_HOME="$PWD/config" XDG_CACHE_HOME="$PWD/cache" PATH=/usr/bin:/bin /bin/bash --noprofile --norc`. Usar apenas arquivos sintéticos ali. Recriar a árvore para cada repetição da troca. Descartar a árvore ao final. O exemplo abaixo demonstra o problema de transporte em um Bash novo.

```bash
source <(printf 'echo executed\n'; exit 42)
echo "source=$?"
wait "$!"
echo "wait=$?"
```

Observado `executed`, `source=0`, `wait=42`. O fim do fluxo permitiu interpretar um prefixo válido apesar da falha do produtor. Mesmo uma implementação de Bash que leia até EOF antes de executar pode fazer isso. Esperar depois de carregar já é tarde. O ensaio não mede em que instante o Bash começa a interpretar.

## Transporte ensaiado

O trecho mostra o caminho crítico reduzido do ensaio, para reprodução em laboratório. O primeiro argumento de `run` é o caminho recém-criado por `/usr/bin/mktemp "$HOME/rices.XXXXXXXXXX"`, seguido de nome e argumentos. A função anterior chama `run "$@" 9<"$1"`. O corpo de `kind` lê uma linha com `local tag` e `IFS= read -r -u 9 tag`, devolve 0 para `C`, 3 para `#rices-v1` e 1 nos demais casos. A variável deixa de existir antes de carregar o script.

```bash
run() {
    /usr/bin/unlink "$1" || return 1
    shift
    /usr/bin/python3 "$HOME/dispatch.py" "$@" 8>>/proc/self/fd/9 9<&- || return "$?"
    kind || case $? in
        3) shift; builtin source /proc/self/fd/9 ;;
        *) return 1 ;;
    esac
}
```

Para reconstruir o produtor de teste, escolher o único arquivo com o nome em `scripts/` ou `shell/`, abri-lo em binário e manter essa abertura. Para o comum, escrever `C\n` em 8, fechar 8, marcar o descritor selecionado herdável e usar `os.execv` com Bash sem perfis, o caminho em procfs e os argumentos. Para o persistente, escrever `#rices-v1\n` e os bytes da abertura em `os.fdopen(8, "wb")`, descarregar o buffer e fechar antes de retornar 0. Capturar `OSError` e `KeyboardInterrupt` com estados 1 e 130. O leitor 9 e o escritor aberto em procfs têm posições independentes. Ao reabrir 9, o Bash recebe também o comentário inicial.

O protótipo usa caminhos relativos para as duas pastas, nomes controlados, Bash fixo e um produtor mínimo. Não implementa validação de biblioteca, parser de shebang, ativação, trava no despacho ou proteção contra argumentos hostis. As injeções abaixo ocorrem dentro do produtor sintético.

| Caso | Estímulo e observação |
|---|---|
| Projeto | Criar `JokerTask/env` com `python3 -m venv --without-pip` indicando esse destino. No script, entrar em JokerTask, carregar `env/bin/activate`, exportar `DEMO=ok`, definir função e usar `return 7`. No mesmo Bash com `set -u`, PWD coincidiu com o projeto, VIRTUAL_ENV com o diretório env e `command -v python` com seu `bin/python`. `printenv DEMO` imprimiu `ok`, a função imprimiu `hello` e o estado foi 7. |
| Canais e posições | Passar `"x y" "" "--help"`, alimentar stdin com `hello world` e redirecionar stderr para arquivo. stdout mostrou três argumentos distintos, inclusive o vazio, e a linha lida. O arquivo continha `err`. Após `set -- changed` no script, o chamador reteve `parent` e um argumento vazio. |
| Aninhamento | O externo chamou o interno sem argumentos antes do cd. O interno verificou zero argumentos, exportou INNER e trocou os posicionais. O externo ainda viu `x y` e `INNER=done`. Um descritor 9 anterior também voltou legível após chamada comum. |
| Convencional | Bash filho fez cd para a raiz, exportou CHILD, imprimiu `child` e saiu com 7. O pai manteve PWD e CHILD ausente. Outro imprimiu `#rices-v1` em stdout e saiu com 0 sem acionar o carregamento. |
| Erro tardio | Após gravar e descarregar um corpo que criaria um marcador, ler o FD fechado 99. EBADF, retorno 1 e marcador ausente. Simula erro após copiar bytes, sem reproduzir defeito físico no disco. |
| Interrupção | No mesmo ponto, enviar SIGINT ao produtor. Retorno 130, sem marcador. Também usar `pty.fork()`, Bash interativo sem perfis, produtor que anuncia prontidão e espera em `signal.pause()`. Enviar byte 03 pelo terminal após o anúncio. Observados Ctrl+C, retorno 130 e marcador ausente. Nenhum nome temporário do transporte restou nesses testes. |
| Troca | Depois de abrir a entrada persistente, removê-la e criar um comum homônimo antes de ler. Primeira chamada imprimiu OLD e a seguinte NEW. Intercalação determinística, sem disputar o escalonador. |
| Estado do Bash | Atribuição a `tag` persistiu após sair do leitor de controle. Em processos descartáveis, `exit 18` encerrou o Bash com 18 e `false` seguido de impressão sob `-e` encerrou com 1 sem imprimir. Em subshell a atribuição ficou restrita a ele. |

Na primeira rodada, a injeção de troca tentou remover a entrada antiga de novo e o teste buscou stderr por caminho relativo depois do cd. Ambas as consultas falharam por arquivo ausente. Restringir a injeção ao modo original e conferir stderr pelo caminho absoluto corrigiu o ensaio. A repetição produziu os resultados acima.

## Representação

Em árvore temporária, criar duas pastas privadas. Para cada um de 32 nomes, iniciar via `fork` dois escritores, um por pasta. Cada filho abre separadamente `scripts/`, adquire `flock(LOCK_EX)`, verifica ausência nas duas pastas e cria exclusivamente no seu destino se livre. Esperar ambos e contar entradas por nome. Em 32 de 32 pares ambos terminaram normalmente e sobrou um registro por nome. O teste cobre exclusão cooperativa nessa sequência, sem simular publicação por link, versões antigas ou queda de energia.

No mesmo ambiente, `os.setxattr` e `os.getxattr` em descritor de `TemporaryFile` devolveram o valor `shell` para `user.rices.mode`. Isso confirma viabilidade local. Preservação em backups, outros volumes e falhas de metadados continuam questões de projeto.

## Verificação da entrega

Em 2026-12-29, Linux, Bash 5.3.15 e Python 3.15.3, produção em `a4c58c6`. A referência anterior em `5d579e1` registrava 160 testes, 99,54% de cobertura combinada Python e 393 linhas funcionais. Com os testes finais da jornada, 215 testes passaram e a cobertura Python foi 395/396 instruções e 115/116 ramos, 99,61% combinados. A [função](../../rices/integration.bash) foi validada com bash -n e por comportamento, inclusive Ctrl+C em pseudoterminal durante preparação, execução convencional e source. ShellCheck não estava disponível. A contagem de linhas não vazias sem comentários de linha passou a 459 em Python e 66 em Bash.

A [jornada](../../tests/test_project.py) foi exercitada com a CLI editável e com uma instalação local descartável fora do checkout. Para repetir a segunda, copie pyproject.toml e rices/ para uma pasta isolada, crie uma venv vazia com `python3 -m venv --without-pip` e use o Python da venv de desenvolvimento com setuptools e wheel para gerar um wheel com `-m pip wheel --no-build-isolation --no-deps --no-index` sobre a cópia. Instale esse wheel com o mesmo pip e `--python` apontando ao Python da venv descartável, usando `install --no-index --no-deps`. Passe dois objetos Path absolutos a `project_journey`, uma pasta vazia e o bin/rices instalado. Tentar construir diretamente na venv mínima sem isolamento falhou por ausência de setuptools. Construir no ambiente preparado separa essa dependência da execução.

Nos testes de falha tardia, simule o erro de fechamento depois de liberar o descritor real. Substituir o fechamento por uma exceção sem liberar o recurso gerou aviso de descritor inválido na finalização. O ensaio corrigido passou com avisos tratados como erros. Para simular falta de espaço sem afetar as medições, restaure o limite de tamanho dos arquivos antes da saída do Python.

### Desempenho local

Em um Bash limpo na pasta temporária, use HOME e XDG descartáveis e PATH começando em bin da instalação pelo wheel, seguido por /usr/bin e /bin. Sem cobertura, sem outra suíte em paralelo, arquivo mínimo com dois bytes (`:` e LF). Para cada grupo rode 32 vezes na ordem abaixo, descartando a primeira medida. Capture EPOCHREALTIME antes da seleção pelo case e logo depois da chamada. Calcule a mediana de 31 diferenças em milissegundos com statistics.median. A ativação mede recargas, incluindo o gerador. A medição é descritiva e inclui variação de escalonamento e resolução do relógio.

```bash
set -eu
echo : >minimal
rices add child minimal
rices add --shell here minimal
for kind in direct plain init integrated persistent; do
    for ((i=0; i<32; i++)); do
        start=$EPOCHREALTIME
        case $kind in
            direct) /bin/bash minimal ;;
            plain) rices child ;;
            init) source <(rices --init bash) ;;
            integrated) rices child ;;
            persistent) rices here ;;
        esac
        echo "$kind $start $EPOCHREALTIME"
    done
    if [ "$kind" = init ]; then [ "$(type -t rices)" = function ]; fi
done
```

| Grupo | Mediana (ms) |
|---|---:|
| Direto | 0,987 |
| Convencional sem função | 36,645 |
| Recarga da integração | 38,740 |
| Convencional integrado | 39,684 |
| Persistente integrado | 42,696 |

A diferença entre medianas convencionais foi 3,039 ms por chamada nessa máquina. A ativação é separada. Não extrapolar para scripts grandes, outros volumes ou Distrobox.

### Reproduzir interrupções

Execute Pytest em primeiro plano. Um job assíncrono de Bash sem controle de tarefas pode herdar SIGINT ignorado e invalidar as verificações. No pseudoterminal, o eco de Ctrl+C pode chegar antes de o Bash aceitar o próximo comando. O teste aguarda o prompt após a interrupção e exige tanto o eco quanto o estado 130.
