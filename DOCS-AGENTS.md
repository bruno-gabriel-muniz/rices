# Mapa de trabalho

Leia apenas a linha da tarefa e o AGENTS.md mais próximo dos arquivos afetados.

| Tarefa | Referência | Validação |
|---|---|---|
| Coordenar e retomar | [AGENTS.md](AGENTS.md) | Estado do Git, checkpoint e próxima ação |
| Alterar uma fronteira pública | [Contratos](docs/development/contracts.md) | Compatibilidade, regressão e aprovação |
| Mudar uma interação | [Interfaces](docs/development/interfaces.md) | Jornada, falhas e cancelamento |
| Validar integração Bash | [Arquitetura Bash aprovada](docs/development/bash.md) | [Ensaios isolados](docs/development/bash-experiments.md) e [limites implementados](docs/development/contracts.md#quarta-entrega-aprovada) |
| Construir a wheel | [Metadados](pyproject.toml) e [construção](scripts/build-wheel.py) | Na venv com pip, setuptools 77.0.3+ e wheel, execute `python scripts/build-wheel.py DIRETORIO_NOVO`. Confira os arquivos e os bytes antes da instalação |
| Validar distribuição | [Guia](docs/instalacao.md) e [jornada](scripts/test_distribution.py) | Na mesma venv com o extra test, rode `.venv/bin/python -m pytest -q scripts/test_distribution.py` separadamente. Para isolamento sem rede, veja o [ensaio](docs/development/portability.md#distribuição-local) |
| Validar instalador | [Bash](install.sh), [auxiliar](scripts/installer.py) e [contrato](docs/development/contracts.md#instalador-local-aprovado) | `bash -n install.sh`, ShellCheck quando disponível e `.venv/bin/python -m pytest -q scripts/test_installer.py` na venv de distribuição |
| Validar portabilidade | [Matriz Linux](docs/development/portability.md) | Wheel fora do checkout, suíte em primeiro plano e [ensaio compartilhado](docs/development/portability.md#repetir-o-compartilhamento) |
| Avaliar consumo | [Métricas](docs/development/metrics.md) | python3 scripts/test-metrics.py |
| Revisar a preparação para 0.1.0 | [Auditoria independente](docs/development/audit-0.1.0.md) | Parecer sobre `a15fa27` e critérios para a candidata |
| Localizar um pedido | [Histórico](docs/prompts/README.md) | Conferir o pedido no commit |
| Escrever para pessoas | [Documentação](docs/development/writing.md) | Comandos, links e rótulos |

## CLI e testes

Prepare a [instalação editável](README.md#preparar-o-ambiente). A entrada `rices` e `python -m rices` usam [argparse](rices/__main__.py) para gerenciamento e ajuda. A chamada por nome encaminha os argumentos ao [módulo de execução](rices/execution.py). Consulte o [contrato](docs/development/contracts.md) e o [empacotamento](pyproject.toml). Com a venv ativa, use `python -m pytest tests/test_cli.py` para cadastro, listagem e leitura, `python -m pytest tests/test_update_cli.py tests/test_remove_cli.py` para alterações e a jornada que usa a entrada instalada, `python -m pytest tests/test_execution_cli.py` para execução, `python -m pytest tests/test_modes_cli.py` para a jornada instalada nos dois modos ou `python -m pytest` para a suíte inteira.

Para medir linhas e ramificações incluindo os processos da CLI, execute da raiz em uma venv com o extra test. A combinação reúne os arquivos da execução paralela. A configuração de cobertura salva a observação da CLI antes de `execv`. Use um checkout sem fragmentos de medições anteriores.

```bash
python -m coverage run -m pytest -q
python -m coverage combine
python -m coverage report -m --precision=2
```

O [despacho](rices/bash.py) entrega a seleção à [função](rices/integration.bash) incluída no pacote. Use `.venv/bin/python -m pytest tests/test_dispatch.py tests/test_bash.py tests/test_project.py`, `bash -n rices/integration.bash` e ShellCheck quando disponível. A cobertura Python mede o produtor. Os testes com Bash verificam o consumidor por comportamento.

## Escopo atual

A [jornada com projeto](tests/test_project.py) usa a entrada instalada ao lado do Python da suíte. Veja [reprodução e desempenho](docs/development/bash-experiments.md#verificação-da-entrega).

O [plano](docs/development/roadmap.md) separa requisitos das opções técnicas. O armazenamento em [rices/storage.py](rices/storage.py) implementa a biblioteca privada e fornece a seleção única em `select`. [content.py](rices/content.py) compartilha a interpretação do shebang e valida a cópia persistente. Consulte o [contrato de concorrência](docs/development/contracts.md#terceira-entrega-aprovada) antes de alterar publicação ou remoção. Teste com `.venv/bin/python -m pytest tests/test_storage.py`.

- Em Linux, confira `git --version` e `python3 --version` (3.11+). Em `scripts/`, o coletor e seu adaptador usam a biblioteca padrão. Valide com `python3 scripts/test-metrics.py`. O [esquema](docs/development/metrics.schema.json) e a [licença MIT de origem](docs/development/metrics-LICENSE.txt) acompanham essas ferramentas.
- Para documentação em `docs/`, confira os destinos dos links e use `git diff --check` e `git diff --cached --check`. Ao registrar pedidos, confira o arquivo com `git show HEAD:caminho`, substituindo caminho pelo nome relativo.
- O [perfil misto](.codex/config.toml) propõe Astra Médio na coordenação. Em delegações autorizadas, [gui](.codex/agents/gui.toml) cuida do terminal e [backend](.codex/agents/backend.toml) do armazenamento e execução, ambos com Sol Médio. O coordenador integra, revisa e faz commits.
- Use uma nova sessão em projeto confiável para carregar os perfis. Valide os TOML com `tomllib` e confira `codex app-server --strict-config --print-startup-config` e os papéis em `codex debug prompt-input` localmente. Preserve os limites e a precedência do cliente. Não publique a saída bruta.

O fluxo vem do Método Codex 1.0, baseado no [InstallApps em revisão fixa](https://github.com/bruno-gabriel-muniz/InstallApps/tree/5e264f45ba6bbe8ba510d8926460dc9e2b6330d7).

## Conferir a distribuição MIT

Use o [contrato da wheel](docs/development/contracts.md#wheel-mit-e-compatibilidade), o [conjunto para instalação fora do clone](docs/instalacao.md#instalar-fora-do-clone) e a [matriz](docs/development/portability.md#preparação-para-auditoria). Construa em dois destinos novos com as mesmas ferramentas e use `cmp` e `sha256sum`. Confira o hash de LICENSE no auxiliar, execute `shellcheck -s bash install.sh rices/integration.bash` e valide a recuperação do legado antes de trocar os arquivos de distribuição.
