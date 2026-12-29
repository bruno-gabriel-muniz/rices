# Jornadas de terminal

O [exemplo do README](../../README.md#guardar-e-consultar) percorre os três comandos implementados, em diretório temporário e sem entrada interativa. Os testes em [test_cli.py](../../tests/test_cli.py) verificam canais, códigos, cópia, erros e consultas a partir de outra pasta. Use o [plano de entregas](roadmap.md) para os casos de aceite e confira os [contratos](contracts.md) antes de alterar uma chamada.

Para cada comando implementado, registre sintaxe, exemplo reproduzível, diretório, entradas, stdout, stderr, estado de saída e efeitos persistentes. Cubra argumentos ausentes, nomes com espaços, biblioteca vazia e execução sem terminal interativo.

## Jornadas futuras

- **Instalar dependências** envolve cadastrar, inspecionar e executar em processo filho. Teste o encaminhamento de entrada, saída e erro com uma simulação sem instalação real.
- **Entrar no projeto** exige verificar o ambiente no próprio shell após o retorno. Teste a recuperação quando a integração opcional faltar.
- **Manter a biblioteca** inclui atualizar e excluir. Verifique se a versão anterior sobrevive a uma falha e se o aviso de remoção identifica o alvo. Confirme o cancelamento por teclado e por fim da entrada.
