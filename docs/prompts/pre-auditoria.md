Realize a preparação final da distribuição do Rices
antes da auditoria geral do projeto.

A referência atual é o commit f653c36.

Siga integralmente a metodologia adotada no repositório,
as instruções aplicáveis e os contratos existentes.

Preserve o perfil misto e trabalhe individualmente.

Realize automaticamente as medições, checkpoints,
registro do pedido e commits locais incrementais.

Não execute git push.

## Objetivos

1. Incorporar a licença MIT ao produto e à distribuição.
2. Validar o instalador Bash em uma Distrobox Ubuntu
   existente, quando autorizada e disponível.
3. Concluir a análise estática do instalador.
4. Validar a distribuição completa após as alterações.

Não implemente novas funcionalidades do produto.

## 1. Licença MIT

O autor decidiu licenciar o Rices sob a licença MIT.

Utilize o texto convencional e integral da licença MIT,
sem acrescentar restrições ou cláusulas particulares.

Utilize a referência oficial:

https://opensource.org/license/mit

Ano: 2026.

Identifique o titular utilizando a identificação pública
do autor já estabelecida no projeto, quando inequívoca.

Não invente nomes completos, informações pessoais,
titulares adicionais ou endereços de e-mail.

Caso a identificação do titular permaneça ambígua,
solicite exclusivamente essa informação e prossiga
com os objetivos independentes.

Adicione o arquivo LICENSE na raiz do repositório.

Preserve integralmente:

- Licenças de terceiros.
- Avisos de copyright existentes.
- Licença do coletor de métricas.
- Atribuições herdadas da metodologia.
- Componentes com licenciamento próprio.

Não atribua ao autor do Rices a autoria de componentes
de terceiros.

Não substitua as licenças desses componentes pela
licença do produto.

Documente claramente o licenciamento do Rices no README.

## 2. Metadados de empacotamento

Adote, quando compatível com a distribuição atual,
os mecanismos modernos da PEP 639.

Prefira:

license = "MIT"
license-files = ["LICENSE"]

Verifique os requisitos de construção necessários
para o suporte a essas declarações.

Está autorizado atualizar a versão mínima do setuptools
de construção para uma versão compatível com PEP 639,
incluindo setuptools 77 ou superior quando apropriado.

Preserve:

- Python mínimo 3.11.
- Ausência de dependências Python externas de execução.
- Versão atual de desenvolvimento.
- Entry point.
- Integração Bash.
- Formato de armazenamento.
- Contratos da CLI.

Diferencie dependências de construção e execução.

Não altere a versão do produto para 0.1.0 nesta etapa.

## 3. Construção e validação da wheel

Revise especialmente:

- pyproject.toml
- scripts/build-wheel.py
- scripts/installer.py
- scripts/test_distribution.py
- Testes do instalador.

Atualmente, a construção e o instalador utilizam
listas explícitas dos arquivos permitidos na wheel.

Atualize essas validações para incorporar os arquivos
de licença e os metadados legítimos necessários.

Não substitua as listas restritivas por permissões
genéricas de conteúdo.

Não permita inclusão arbitrária de arquivos ou caminhos.

Verifique que a wheel contém:

- Licença MIT integral do produto.
- Identificador SPDX adequado.
- Referência correta ao arquivo de licença.
- Módulos Python esperados.
- Recurso integration.bash.
- Entry point correto.
- Metadados de distribuição necessários.

Compare os bytes da licença empacotada com o arquivo
LICENSE do repositório.

Preserve a exclusão dos dados privados, configurações
dos agentes, métricas, checkpoints e arquivos alheios
ao produto.

Construa a wheel em um destino novo.

Não sobrescreva artefatos anteriores.

Repita a construção em condições equivalentes e
compare os resultados para verificar a reprodução
byte a byte.

Registre tamanho e SHA-256 do novo artefato.

## 4. Compatibilidade do instalador

Verifique o comportamento do instalador diante das
wheels anteriores à introdução da licença e das novas
wheels licenciadas.

Preserve a possibilidade de recuperar instalações
anteriores íntegras.

Não permita que uma atualização dos validadores
inutilize inadvertidamente o rollback de instalações
gerenciadas anteriores.

Documente diferenças entre o formato legado e o novo.

Não reduza as garantias existentes de integridade
ou validação de arquivos.

Verifique também se o instalador distribuído depende
de arquivos auxiliares que precisam acompanhar
install.sh.

O usuário deve receber instruções completas sobre
quais arquivos são necessários para instalar o Rices
fora de um clone do repositório.

## 5. Validação real em Distrobox

Priorize a Distrobox Ubuntu 24.04 existente utilizada
na etapa anterior de portabilidade.

Está autorizada a utilização da caixa existente
destinada aos testes do Rices para validações isoladas
e não destrutivas.

Confirme a identidade do ambiente antes de executar
as verificações.

Não crie, remova ou reconfigure Distroboxes.

Não instale dependências globais.

Não utilize sudo.

Não altere configurações pessoais ou ambientes de
desenvolvimento do usuário.

Não execute scripts pessoais.

Não instale permanentemente o Rices durante os testes.

Utilize exclusivamente diretórios temporários,
HOME sintético e bibliotecas XDG descartáveis.

Preserve o estado inicial de funcionamento da caixa.

Caso esteja parada antes do teste e seja necessário
iniciá-la, restaure esse estado ao concluir, desde que
não exista utilização externa concorrente.

Na ausência de acesso autorizado ou caso a identificação
do ambiente seja ambígua, conclua os demais objetivos
independentes e informe a limitação.

## 6. Python sem ensurepip

Investigue especificamente o ambiente Ubuntu em que
pip e ensurepip podem estar indisponíveis.

Valide o mecanismo de instalação utilizando pip externo
com suporte ao argumento --python.

Verifique:

- Criação de venv sem pip interno.
- Instalação da wheel por ferramenta externa.
- Importação do pacote.
- Entry point.
- Diagnóstico do instalador.
- Disponibilidade do integration.bash.
- Funcionamento offline após preparação das ferramentas.
- Ausência de alterações no Python do sistema.

Não instale pacotes globais para contornar dificuldades.

Diferencie claramente um interpretador sem ensurepip
de uma venv criada com --without-pip.

## 7. Jornada Bazzite e Distrobox

Valide o instalador real em ambos os ambientes quando
disponíveis.

Utilize identificadores sintéticos independentes e
uma biblioteca compartilhada descartável.

Execute a seguinte jornada:

1. Construir uma wheel licenciada.
2. Instalar no ambiente principal descartável.
3. Instalar na Distrobox descartavelmente.
4. Verificar as duas instalações.
5. Cadastrar um script convencional.
6. Cadastrar um script persistente.
7. Consultar os mesmos cadastros nos dois ambientes.
8. Executar o convencional em ambos.
9. Validar o interpretador selecionado em cada ambiente.
10. Habilitar a integração Bash voluntariamente.
11. Validar um projeto sintético com venv.
12. Atualizar uma das instalações.
13. Confirmar a integridade da outra.
14. Realizar rollback.
15. Desinstalar uma instalação.
16. Confirmar a preservação da outra e da biblioteca.
17. Reinstalar o ambiente removido.
18. Confirmar novamente os cadastros.
19. Verificar arquivos pessoais e inicialização.
20. Remover exclusivamente os recursos temporários
    criados pela própria validação.

Não confunda instalações simuladas com experimentos
realizados efetivamente na Distrobox.

## 8. ShellCheck e análise estática

Execute:

- bash -n install.sh
- bash -n rices/integration.bash
- ShellCheck sobre os componentes Bash relevantes.

Quando ShellCheck não estiver instalado globalmente,
considere reutilizar ferramentas temporárias já
disponíveis ou uma instalação isolada permitida.

Não instale dependências globais.

Analise os avisos individualmente.

Não desative categorias completas de diagnóstico.

Não acrescente supressões genéricas para obter
resultados artificialmente limpos.

Preserve a semântica dos scripts.

Registre avisos reais, correções, justificativas e
eventuais limitações.

## 9. Revisão do ciclo de instalação

Verifique novamente:

- Instalação inicial.
- Repetição da mesma instalação.
- Atualização.
- Recuperação.
- Desinstalação.
- Reinstalação.
- Preservação de arquivos desconhecidos.
- Interrupções recuperáveis.
- Proteção contra sobreposição da biblioteca.
- Independência dos ambientes.
- Integridade dos inventários.
- Seleção por current.

Considere especialmente o comportamento após múltiplas
atualizações sucessivas.

Meça o crescimento das versões preservadas e documente
a estratégia atual de retenção.

Não implemente ainda comandos adicionais de limpeza,
políticas automáticas de retenção ou novos formatos
de instalação.

Caso encontre defeitos concretos, reproduza-os com
testes de regressão antes de corrigi-los.

Evite refatorações extensas nesta etapa.

## 10. Documentação

Atualize os arquivos afetados:

- LICENSE.
- README.
- Guia de instalação.
- Matriz de portabilidade.
- Contratos de distribuição.
- Roadmap.
- Mapa de desenvolvimento.
- Histórico de pedidos.

Diferencie o licenciamento do produto e dos componentes
de terceiros.

Revise referências anteriores que afirmem que o Rices
ainda não possui licença própria.

Preserve o registro histórico dos pedidos originais.

Não altere retroativamente documentos históricos para
simular decisões que ainda não existiam.

Documente os arquivos necessários à futura distribuição
pelo GitHub Releases, sem realizar sua publicação.

## 11. Qualidade e medições

Utilize como referência:

- 217 testes funcionais.
- 4 testes de distribuição.
- 12 testes do instalador.
- 22 testes do coletor.
- 99,61% de cobertura Python do produto.
- 530 linhas funcionais do produto.
- 426 linhas funcionais do instalador.

Execute os testes afetados e a validação consolidada.

Preserve a separação entre:

- Testes do produto.
- Testes da integração Bash.
- Testes do instalador.
- Testes de distribuição.
- Testes da metodologia.

Não repita toda a matriz anterior de versões Python
quando não houver alterações que justifiquem isso.

Verifique a construção com as versões mínimas das
ferramentas de empacotamento quando viável.

Não enfraqueça testes, remova verificações ou introduza
exclusões de cobertura para melhorar indicadores.

Registre medições reais e limitações observadas.

## 12. Limites

Não implementar:

- Novos comandos da CLI.
- Novos modos de execução.
- Alterações no protocolo Bash.
- Limpeza automática de versões anteriores.
- Atualização automática.
- Downloads automáticos pelo instalador.
- Publicação no PyPI.
- GitHub Releases.
- Tags de lançamento.
- Alterações automáticas nos arquivos pessoais.
- Instalações permanentes durante os testes.

Não modificar decisões arquiteturais públicas além
das alterações de licenciamento e empacotamento
autorizadas neste pedido.

## 13. Conclusão

Faça commits locais incrementais utilizando Conventional
Commits em inglês.

Separe licenciamento, empacotamento, testes, correções
e documentação conforme a metodologia.

Apresente o relatório completo previsto pelo projeto.

Inclua:

- Licença incorporada.
- Metadados finais da distribuição.
- Conteúdo e SHA-256 da wheel.
- Compatibilidade com instalações anteriores.
- Resultados reais no Bazzite e na Distrobox.
- Verificação do mecanismo de pip externo.
- Resultados do ShellCheck.
- Jornada completa de instalação.
- Defeitos encontrados e corrigidos.
- Limitações restantes.
- Evolução das linhas funcionais.
- Testes e cobertura.
- Métricas e commits.
- Parecer de preparação para auditoria independente.

Não execute git push.
