# Contratos de arquitetura
## Primeira entrega aprovada

O [pedido](../prompts/2026-12-29-primeira-entrega.md) define a interface para Linux e Python 3.11+, com argparse e biblioteca padrão em execução. O [esquema de métricas](metrics.schema.json) pertence ao desenvolvimento.

| Chamada | stdout em caso de sucesso | Efeito |
|---|---|---|
| `rices add NAME FILE` | vazio | Copia um arquivo regular legível sem alterar a origem nem substituir cadastro. |
| `rices list` | nomes em ordem determinística, um por linha | Biblioteca ausente ou vazia produz saída vazia. |
| `rices read NAME` | bytes exatos da cópia, inclusive ao redirecionar | Falha se ausente. |

Consultas não criam a biblioteca. Nenhum comando executa conteúdo ou interpreta nomes no shell. Ajuda com `--help`. Sucesso retorna 0, falha operacional 1 e sintaxe ou nome inválido 2. Diagnósticos em inglês vão para stderr.

Cada nome em NFC identifica um arquivo independente, sem extensão imposta. A caixa importa. Espaços internos e acentos são válidos. Recusam-se nomes vazios, espaços nas pontas, controles, barras, ponto e ponto duplo, hífen inicial e os verbos `add`, `list`, `read`, `update` e `remove`.

A raiz de dados é `$XDG_DATA_HOME` absoluto ou, se ausente, vazio ou relativo, `$HOME/.local/share`. Sob ela, `rices/` e `rices/scripts/` usam 0700. Cada cadastro em `scripts/` usa 0600. Preservar permissões externas, impedir desvios por links, publicar apenas cópias completas e recusar colisões inclusive entre processos.

## Revisão

Ao revisar mensagens do terminal, confira se algum consumidor depende do texto, do canal de saída ou do código de retorno. Para mudar um contrato aprovado, siga esta sequência.

1. Descreva o problema com um exemplo mínimo e o comportamento atual.
2. Proponha o menor diff possível. Mostre consumidores afetados, compatibilidade, migração e recuperação.
3. Guarde a proposta separada do contrato vigente. Aguarde aprovação explícita do diff público.
4. Depois da aprovação, integre em etapas, atualize a referência e teste versões anteriores.
5. Quando houver representação canônica, compare-a com a referência aprovada de forma automatizada.

Mantenha regras de negócio fora da apresentação. Use as fronteiras existentes.
Evite criar módulos, serviços ou camadas sem uma necessidade concreta.

## Implementação da biblioteca

A ordem é a comparação de strings Unicode do Python após NFC. Rejeitam-se ambas as barras, controles Cc, substitutos Cs e separadores de linha e parágrafo. Entradas ocultas válidas contam como nomes. A biblioteca é dedicada ao Rices. Um arquivo regular do proprietário com modo 0600, um único link e nome canônico válido é um cadastro, mesmo se colocado ali manualmente.

Use caminhos absolutos sem `..`. No caminho padrão, a implementação segue links simbólicos nos componentes de `HOME`, inclusive no último. A abertura por descritor aplica O_NOFOLLOW a partir de `.local`. Com `XDG_DATA_HOME` absoluto, aplica O_NOFOLLOW desde a raiz. Recusa diretórios privados preexistentes de outro dono ou com modo diferente de 0700. A origem pode ter caminho relativo ao diretório de chamada. Seu componente final precisa ser arquivo regular direto.

Exige sistema de arquivos Linux sensível à caixa, com permissões Unix, O_TMPFILE, links físicos e acesso a `/proc/self/fd`. O limite por nome é o do volume em bytes após NFC (frequentemente 255). A cópia anônima recebe os bytes e passa por flush e fsync antes de ganhar o nome por link sem substituição. Falha anterior à publicação descarta a cópia ao fechar. Não há garantia de instantâneo se outra aplicação editar a origem durante a cópia, nem de persistência da entrada de diretório após queda de energia.
