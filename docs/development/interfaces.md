# Jornadas de terminal

O [exemplo do README](../../README.md#guardar-e-consultar) percorre os comandos de gerenciamento, em diretório temporário e sem entrada interativa. Os testes em [test_cli.py](../../tests/test_cli.py) verificam canais, códigos, cópia, erros e consultas a partir de outra pasta. Use o [plano de entregas](roadmap.md) para os casos de aceite e confira os [contratos](contracts.md) antes de alterar uma chamada.

Para cada comando implementado, registre sintaxe, exemplo reproduzível, diretório, entradas, stdout, stderr, estado de saída e efeitos persistentes. Cubra argumentos ausentes, nomes com espaços, biblioteca vazia e execução sem terminal interativo.

O [exemplo de execução](../../README.md#executar-um-cadastro) mostra Bash, Python e passagem de argumentos. A [jornada automatizada](../../tests/test_execution_cli.py) usa cópias sintéticas e verifica stdin, stdout, stderr, diretório, ambiente, retorno 7 e interrupção no terminal.

Os [exemplos de atualização e remoção](../../README.md#atualizar-um-cadastro) mostram substituição silenciosa e confirmação por teclado. A [jornada instalada](../../tests/test_remove_cli.py) valida a remoção após cancelamento, os canais da confirmação, os retornos e a versão em execução durante mudanças no cadastro.

A [jornada de modos](../../tests/test_modes_cli.py) usa a CLI instalada. O [exemplo de Bash](../../README.md#guardar-scripts-para-bash) mostra a ordem e a saída. O aviso de remoção persistente identifica `shell script`. Diante de conflito, confira as duas pastas antes de tentar novamente. Uma recusa de execução persistente preserva a cópia para consulta.

## Entrar no projeto

O [exemplo temporário](../../README.md#entrar-em-um-projeto-no-bash-atual) e a [jornada instalada](../../tests/test_project.py) conferem o Bash chamador antes e depois de cada execução. Em qualquer diretório, sem entrada adicional, `rices --init bash` emite definições em stdout e retorna 0. A ativação por `source <(rices --init bash)` é silenciosa em caso de sucesso. Confira `type -t rices` e a origem do executável. Sem integração, a tentativa persistente retorna 1 com orientação em stderr.

Na chamada direta, o cadastro recebe stdin, stdout, stderr e os argumentos após o nome. O estado volta do programa ou do corpo carregado. A [suíte de Bash](../../tests/test_bash.py) verifica inclusive Ctrl+C em pseudoterminal. Se faltar a venv, o exemplo pode já ter feito cd antes da falha de ativação. Confira PWD, repare o caminho e repita a chamada. Use `deactivate` e desative a função conforme o README.
