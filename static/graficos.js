/* Gráficos (Chart.js): barras por palavra/autor e linha por livro. Só rodam se houver dados na página. */
(() => {
  "use strict";

  const blocoDados = document.getElementById("dados");
  const telaBarras = document.getElementById("grafico");
  if (!blocoDados || !telaBarras || typeof Chart === "undefined") return;

  const D = JSON.parse(blocoDados.textContent);
  const CORES = ["#1D5FD1", "#E3C46B", "#0B2A5B", "#4D8DFF", "#B58A00", "#6E9BE6", "#2E8B8B", "#B04A6A", "#7A7A9D", "#5B8C3E"];
  const cor = (i) => CORES[i % CORES.length];

  Chart.defaults.font.family = "Inter, sans-serif";

  /** Pinta o fundo de branco, para o PNG baixado não sair transparente. */
  const fundoBranco = {
    id: "fundoBranco",
    beforeDraw(grafico) {
      const { ctx, width, height } = grafico;
      ctx.save();
      ctx.fillStyle = "#FFFFFF";
      ctx.fillRect(0, 0, width, height);
      ctx.restore();
    },
  };

  const valorDe = (id) => document.getElementById(id).value;
  const rotuloAutor = (autor) => (autor.pequena ? `${autor.nome} ⚠` : autor.nome);
  const tituloDoEixo = (metrica) => ({
    display: true,
    text: metrica === "freq" ? "Ocorrências por 10 mil palavras" : "Ocorrências",
  });
  const textoDaCelula = (celula) => `${celula.n} ocorr. · ${celula.freq} por 10 mil palavras`;

  /** Mantém um único gráfico por tela: destrói o anterior antes de desenhar de novo. */
  function criarPainel(tela) {
    let atual = null;
    return (configuracao) => {
      atual?.destroy();
      atual = new Chart(tela, { ...configuracao, plugins: [fundoBranco] });
    };
  }

  // ---- barras: palavras x autores
  const desenharBarras = criarPainel(telaBarras);

  function seriesDeBarras(agrupar, metrica) {
    const valor = (termo, autor) => D.celulas[termo][autor][metrica];
    const termos = D.termos.map((t) => t.rotulo);
    if (agrupar === "termo") {
      return {
        rotulos: termos,
        series: D.autores.map((autor, i) => ({
          label: rotuloAutor(autor),
          backgroundColor: cor(i),
          data: termos.map((t) => valor(t, autor.nome)),
        })),
      };
    }
    return {
      rotulos: D.autores.map(rotuloAutor),
      series: termos.map((termo, i) => ({
        label: termo,
        backgroundColor: cor(i),
        data: D.autores.map((autor) => valor(termo, autor.nome)),
      })),
    };
  }

  function montarBarras() {
    const tipo = valorDe("g-tipo");
    const metrica = valorDe("g-metrica");
    const agrupar = valorDe("g-agrupar");
    const { rotulos, series } = seriesDeBarras(agrupar, metrica);
    const horizontal = tipo === "horizontal";
    const empilhado = tipo === "empilhado";

    const eixoValor = { stacked: empilhado, beginAtZero: true, title: tituloDoEixo(metrica) };
    const eixoCategoria = { stacked: empilhado, ticks: { font: { family: "'Gentium Plus', serif", size: 15 } } };

    const celulaDoTooltip = (item) =>
      agrupar === "termo"
        ? D.celulas[item.label][D.autores[item.datasetIndex].nome]
        : D.celulas[item.dataset.label][D.autores[item.dataIndex].nome];

    desenharBarras({
      type: "bar",
      data: { labels: rotulos, datasets: series },
      options: {
        indexAxis: horizontal ? "y" : "x",
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: "bottom" },
          tooltip: { callbacks: { afterLabel: (item) => textoDaCelula(celulaDoTooltip(item)) } },
        },
        scales: horizontal ? { x: eixoValor, y: eixoCategoria } : { x: eixoCategoria, y: eixoValor },
      },
    });
  }

  for (const id of ["g-tipo", "g-metrica", "g-agrupar"]) {
    document.getElementById(id).addEventListener("change", montarBarras);
  }
  document.getElementById("baixar-png").addEventListener("click", () => {
    const link = document.createElement("a");
    link.href = telaBarras.toDataURL("image/png");
    link.download = "hellas_q_grafico.png";
    link.click();
  });
  montarBarras();

  // ---- linhas: distribuição por livro
  const telaLinhas = document.getElementById("grafico-livros");
  if (!telaLinhas || !D.livros) return;
  const desenharLinhas = criarPainel(telaLinhas);

  function montarLinhas() {
    const metrica = valorDe("l-metrica");
    const bloco = D.livros[valorDe("l-autor")];
    const series = D.termos.map((termo, i) => ({
      label: termo.rotulo,
      borderColor: cor(i),
      backgroundColor: cor(i),
      tension: 0.2,
      data: bloco.celulas[termo.rotulo].map((celula) => celula[metrica]),
    }));

    desenharLinhas({
      type: "line",
      data: { labels: bloco.livros.map((livro) => `Livro ${livro}`), datasets: series },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: "bottom" },
          tooltip: {
            callbacks: { afterLabel: (item) => textoDaCelula(bloco.celulas[item.dataset.label][item.dataIndex]) },
          },
        },
        scales: { y: { beginAtZero: true, title: tituloDoEixo(metrica) } },
      },
    });
  }

  document.getElementById("l-autor").addEventListener("change", montarLinhas);
  document.getElementById("l-metrica").addEventListener("change", montarLinhas);
  montarLinhas();
})();
