# Distribuição local no Linux

## Construir a wheel

Na raiz do repositório, use Python 3.11+ com venv e pip. Se a [venv de desenvolvimento](../README.md#preparar-o-ambiente) já contém setuptools 68+ e wheel, use seu Python diretamente no último comando. Para preparar ferramentas separadas, escolha um diretório novo.

```bash
ferramentas=$(mktemp -d) &&
python3 -m venv "$ferramentas/build" &&
"$ferramentas/build/bin/python" -m pip install 'setuptools>=68' wheel &&
"$ferramentas/build/bin/python" scripts/build-wheel.py
```

A preparação pode precisar de rede. Com as ferramentas locais, a construção usa pip sem índice nem isolamento adicional. O [script](../scripts/build-wheel.py) copia apenas entradas explícitas para uma área nova, fixa a data de empacotamento, confere a lista completa e os bytes do pacote e grava `dist/rices-0.1.0.dev0-py3-none-any.whl`. Para repetir sem substituir arquivos, passe outro diretório como argumento. Compare com `cmp` usando as mesmas ferramentas e fontes. A tag any descreve o pacote Python puro. O Rices requer Linux.

Pytest e coverage pertencem ao extra test. Nenhuma dependência Python externa é necessária em execução. A [licença do coletor](development/metrics-LICENSE.txt) acompanha as ferramentas de desenvolvimento. O pacote não declara autoria ou licença própria.
