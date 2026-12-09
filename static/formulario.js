/* Formulário de busca: botões de palavras, seleção de autores e opção de palavras gramaticais. */
(() => {
  "use strict";

  const SEPARADOR_DE_PALAVRAS = /[\s,;|]+/;
  const campo = document.getElementById("q");
  if (!campo) return;

  /** Ignora colchetes, acentos e maiúsculas (e ς = σ) ao comparar palavras. */
  const semMarcas = (texto) =>
    texto
      .replace(/[[\]]/g, "")
      .normalize("NFD")
      .replace(/[̀-ͯ]/g, "")
      .toLowerCase()
      .replace(/ς/g, "σ");

  const palavrasDoCampo = () => campo.value.split(SEPARADOR_DE_PALAVRAS).filter(Boolean);

  // ---- palavras de atalho: cada botão acrescenta ou tira uma palavra da busca
  const botoes = [...document.querySelectorAll(".atalho")];
  const palavraDoBotao = (botao) => botao.getAttribute("data-palavra");

  function marcarBotoes() {
    const usadas = palavrasDoCampo().map(semMarcas);
    for (const botao of botoes) {
      const ativo = usadas.includes(semMarcas(palavraDoBotao(botao)));
      botao.classList.toggle("ativo", ativo);
      botao.setAttribute("aria-pressed", String(ativo));
    }
  }

  function alternarPalavra(palavra) {
    const chave = semMarcas(palavra);
    const atuais = palavrasDoCampo();
    const resto = atuais.filter((p) => semMarcas(p) !== chave);
    const estavaPresente = resto.length !== atuais.length;
    campo.value = (estavaPresente ? resto : [...atuais, palavra]).join(" ");
    marcarBotoes();
  }

  for (const botao of botoes) {
    botao.addEventListener("click", () => alternarPalavra(palavraDoBotao(botao)));
  }
  document.getElementById("palavras-todas")?.addEventListener("click", () => {
    campo.value = botoes.map(palavraDoBotao).join(" ");
    marcarBotoes();
  });
  document.getElementById("palavras-limpar")?.addEventListener("click", () => {
    campo.value = "";
    marcarBotoes();
    campo.focus();
  });
  campo.addEventListener("input", marcarBotoes);
  marcarBotoes();

  // ---- seleção de autores
  const caixas = [...document.querySelectorAll('input[name="autor"]')];
  const contador = document.getElementById("contador");

  function atualizarContador() {
    if (!contador) return;
    const marcadas = caixas.filter((c) => c.checked).length;
    contador.textContent = `(${marcadas} de ${caixas.length} selecionados)`;
  }

  function marcarTodas(valor) {
    for (const caixa of caixas) caixa.checked = valor;
    atualizarContador();
  }

  for (const caixa of caixas) caixa.addEventListener("change", atualizarContador);
  document.getElementById("todos")?.addEventListener("click", () => marcarTodas(true));
  document.getElementById("nenhum")?.addEventListener("click", () => marcarTodas(false));
  atualizarContador();

  // ---- colocados: incluir palavras gramaticais (recarrega a página)
  const funcionais = document.getElementById("funcionais");
  funcionais?.addEventListener("change", () => {
    const endereco = new URL(window.location.href);
    if (funcionais.checked) endereco.searchParams.set("funcionais", "1");
    else endereco.searchParams.delete("funcionais");
    window.location.href = `${endereco}#colocados`;
  });
})();
