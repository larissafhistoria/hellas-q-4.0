/* Tabelas ordenáveis: clique (ou Enter/Espaço) no cabeçalho. Linhas com a classe "fixa" ficam no fim. */
(() => {
  "use strict";

  /** Número, se a célula parece numérica; senão o texto em minúsculas. */
  function valorDaCelula(celula) {
    const bruto = String(celula.hasAttribute("data-v") ? celula.getAttribute("data-v") : celula.textContent.trim());
    const numero = parseFloat(bruto.replace(",", "."));
    return Number.isNaN(numero) || !/^[\d.,\-\s]+$/.test(bruto) ? bruto.toLowerCase() : numero;
  }

  function comparar(x, y, crescente) {
    if (typeof x === "number" && typeof y === "number") return crescente ? x - y : y - x;
    return (crescente ? 1 : -1) * String(x).localeCompare(String(y), "pt");
  }

  function tornarOrdenavel(tabela) {
    const cabecalhos = [...tabela.querySelectorAll("thead th")];

    cabecalhos.forEach((th, indice) => {
      th.tabIndex = 0;

      const ordenar = () => {
        const crescente = th.getAttribute("data-ordem") !== "asc";
        for (const outro of cabecalhos) outro.removeAttribute("data-ordem");
        th.setAttribute("data-ordem", crescente ? "asc" : "desc");

        const corpo = tabela.tBodies[0];
        const linhas = [...corpo.rows];
        const moveis = linhas.filter((r) => !r.classList.contains("fixa"));
        const fixas = linhas.filter((r) => r.classList.contains("fixa"));
        moveis.sort((a, b) => comparar(valorDaCelula(a.cells[indice]), valorDaCelula(b.cells[indice]), crescente));
        for (const linha of [...moveis, ...fixas]) corpo.appendChild(linha);
      };

      th.addEventListener("click", ordenar);
      th.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          ordenar();
        }
      });
    });
  }

  document.querySelectorAll("table.ordenavel").forEach(tornarOrdenavel);
})();
