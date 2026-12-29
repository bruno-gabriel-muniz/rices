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
