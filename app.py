"""HELLAS-Q — busca de palavras gregas e comparação entre autores.

Para rodar:  py -m flask --app app run --debug
"""

from pathlib import Path

from flask import Flask, Response, render_template, request

from hellas import config
from hellas.comparacao import Comparacao, Consulta, comparar
from hellas.corpus import Corpus
from hellas.exportacao import PLANILHAS


def ler_consulta(args, autores_do_corpus: list[str]) -> Consulta:
    """Converte os parâmetros da URL em uma Consulta, corrigindo valores inválidos."""
    primeira_visita = "q" not in args
    busca = args.get("q", config.BUSCA_PADRAO).strip()[: config.BUSCA_MAX_CARACTERES]
    pedidos = args.getlist("autor")
    autores = [a for a in dict.fromkeys(pedidos) if a in autores_do_corpus]
    if primeira_visita:
        autores = list(autores_do_corpus)
    modo = args.get("modo", config.MODO_PADRAO)
    if modo not in config.MODOS:
        modo = config.MODO_PADRAO
    try:
        janela = int(args.get("janela", config.JANELA_PADRAO))
    except ValueError:
        janela = config.JANELA_PADRAO
    janela = min(config.JANELA_MAX, max(config.JANELA_MIN, janela))
    return Consulta(busca, autores, modo, janela, funcionais=args.get("funcionais") == "1")


def criar_app(pasta_corpus: Path = config.PASTA_CORPUS) -> Flask:
    app = Flask(__name__)
    corpus = Corpus(pasta_corpus)

    def consulta_atual() -> Consulta:
        return ler_consulta(request.args, list(corpus.autores))

    def comparacao_de(consulta: Consulta) -> Comparacao | None:
        return comparar(corpus, consulta) if consulta.busca and consulta.autores else None

    @app.route("/")
    def index():
        consulta = consulta_atual()
        dados = comparacao_de(consulta)
        mostra_graficos = dados is not None and not dados.sem_corpus and not dados.sem_termos
        return render_template(
            "index.html",
            busca=consulta.busca,
            autores=list(corpus.autores),
            escolhidos=consulta.autores,
            modo=consulta.modo,
            janela=consulta.janela,
            atalhos=config.ATALHOS,
            dados=dados,
            para_grafico=dados.dados_para_grafico() if mostra_graficos else None,
            sem_corpus=bool(dados) and dados.sem_corpus,
            sem_termos=bool(dados) and dados.sem_termos,
            amostra_minima=config.AMOSTRA_MINIMA,
            limite=config.LIMITE_CONCORDANCIAS,
            corpus=corpus.resumo(),
            funcionais=consulta.funcionais,
            parametros=request.args.to_dict(flat=False),
        )

    @app.route("/csv/<qual>")
    def baixar_csv(qual: str):
        construir = PLANILHAS.get(qual)
        if construir is None:
            return Response("Arquivo não encontrado.", status=404)
        consulta = consulta_atual()
        dados = comparar(corpus, consulta)
        planilha = construir(dados, corpus)
        return Response(
            planilha.em_csv(),
            mimetype="text/csv",
            headers={"Content-Disposition": f"attachment; filename={planilha.arquivo}"},
        )

    return app


app = criar_app()

if __name__ == "__main__":
    app.run(debug=True)
