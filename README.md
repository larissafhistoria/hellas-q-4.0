# HELLAS-Q

Ferramenta quantitativa para estudos helenistas: busca palavras gregas e compara Safo, Anacreonte, Cáriton e Xenofonte de Éfeso (tabelas, gráficos, teste G², colocados e concordâncias).

## Como rodar
1. Python 3.10+ e `pip install -r requirements.txt`
2. Coloque os textos gregos (.txt UTF-8, .xml TEI ou .json) em `corpus/<autor>/`
3. `flask --app app run --debug` (no Windows: `py -m flask --app app run --debug`) e abra http://127.0.0.1:5000

Para hospedar: `gunicorn app:app`.

## Formatos aceitos em `corpus/<autor>/`
- `.txt` (UTF-8): um arquivo = uma obra (o nome do arquivo aparece nas concordâncias)
- `.xml` (TEI/Perseus)
- `.json`: lista de passagens com `obra`, `texto` e, opcionalmente, `genero` e `autor` (veja `exemplos/`)
- `correcoes.txt` (opcional): uma correção por linha, `errado => certo`
- `fonte.txt` (opcional): edição e licença exibidas na tabela "Sobre o corpus"

## Onde fica cada coisa
| Arquivo | Para quê |
|---|---|
| `app.py` | rotas Flask e leitura dos parâmetros da URL |
| `hellas/config.py` | **limites e padrões** (amostra mínima, janela, palavras de atalho…) |
| `hellas/familias.py` | **vocabulário editável**: famílias de variantes (formas, radicais, exatas) |
| `hellas/funcionais.py` | palavras gramaticais excluídas dos colocados |
| `hellas/grego.py` | normalização, limpeza editorial e tokenização do grego |
| `hellas/leitores.py`, `corpus.py` | leitura de TXT/XML/JSON e descoberta dos autores |
| `hellas/busca.py` | transforma o texto digitado em termos (variantes, radical, exata) |
| `hellas/analise.py` | análise de um autor: contagens, concordâncias, distribuição por livro |
| `hellas/estatistica.py` | G², significância e colocados |
| `hellas/comparacao.py` | junta os autores: tabelas, mapa de calor, testes com Bonferroni |
| `hellas/exportacao.py` | CSVs |
| `templates/` e `templates/partes/` | página (uma parte por seção) |
| `static/` | `style.css`, `formulario.js`, `tabelas.js`, `graficos.js`, Chart.js |

Para acrescentar uma família de variantes, edite `hellas/familias.py`. Para acrescentar um CSV, crie uma função em `hellas/exportacao.py` e registre-a em `PLANILHAS`.

## Testes
`pip install -r requirements-dev.txt`, depois `pytest` e `ruff check .`
