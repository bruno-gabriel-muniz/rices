# Contratos de arquitetura
Não há contrato público implementado da CLI. O [plano](roadmap.md) registra os comandos solicitados e propostas para nomes, cópias e Bash. Antes de estabilizar a interface, documente argumentos, saídas, códigos de retorno, formato persistente e interação com o shell. O [esquema de métricas](metrics.schema.json) pertence ao desenvolvimento.

Ao revisar mensagens do terminal, confira se algum consumidor depende do texto, do canal de saída ou do código de retorno. Para mudar um contrato aprovado, siga esta sequência.

1. Descreva o problema com um exemplo mínimo e o comportamento atual.
2. Proponha o menor diff possível. Mostre consumidores afetados, compatibilidade, migração e recuperação.
3. Guarde a proposta separada do contrato vigente. Aguarde aprovação explícita do diff público.
4. Depois da aprovação, integre em etapas, atualize a referência e teste versões anteriores.
5. Quando houver representação canônica, compare-a com a referência aprovada de forma automatizada.

Mantenha regras de negócio fora da apresentação. Use as fronteiras existentes.
Evite criar módulos, serviços ou camadas sem uma necessidade concreta.
