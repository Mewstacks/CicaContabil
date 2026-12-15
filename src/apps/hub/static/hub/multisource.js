// Fechamento do mês (D-413): depois de simular, leva foco e rolagem ao resultado.
document.addEventListener("DOMContentLoaded", () => {
  const result = document.getElementById("multisource-result");
  if (!result) return;
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  result.scrollIntoView({ block: "start", behavior: reduce ? "auto" : "smooth" });
  result.focus({ preventScroll: true });
});

// Movimentos do mês (D-417): filtro por situação, sem recarregar a página.
document.addEventListener("DOMContentLoaded", () => {
  const box = document.querySelector("[data-multisource-movements]");
  if (!box) return;
  const buttons = box.querySelectorAll("[data-filter]");
  const rows = box.querySelectorAll("tr[data-situation]");
  const count = box.querySelector("[data-multisource-count]");
  buttons.forEach((button) => {
    button.addEventListener("click", () => {
      const wanted = button.dataset.filter;
      let shown = 0;
      rows.forEach((row) => {
        const visible = wanted === "all" || row.dataset.situation === wanted;
        row.hidden = !visible;
        shown += visible ? 1 : 0;
      });
      buttons.forEach((other) => other.setAttribute("aria-pressed", String(other === button)));
      if (count) count.textContent = `Mostrando ${shown} movimento${shown === 1 ? "" : "s"}.`;
    });
  });
});

// D-512: o link para um passo abre a parte recolhida que está nele (ou em que ele está).
(() => {
  const reveal = () => {
    const id = decodeURIComponent(window.location.hash.slice(1));
    const target = id && document.getElementById(id);
    if (!target) return;
    const folds = [target.closest("details"), target.querySelector(":scope > [data-open-on-hash]")];
    for (let fold = folds[0]; fold; fold = fold.parentElement?.closest("details")) fold.open = true;
    if (folds[1]) folds[1].open = true;
    target.scrollIntoView({ block: "start" });
  };
  document.addEventListener("DOMContentLoaded", reveal);
  window.addEventListener("hashchange", reveal);
})();

// D-512: enquanto a CICA confere com o Domínio, a página acompanha e mostra o arquivo quando sai.
document.addEventListener("DOMContentLoaded", () => {
  if (!document.querySelector("[data-month-file-waiting]")) return;
  const attaching = () =>
    [...document.querySelectorAll('input[type="file"]')].some((input) => input.files.length);
  let tries = 0;
  const check = async () => {
    tries += 1;
    try {
      if (!document.hidden && !attaching()) {
        const response = await fetch(window.location.href, { credentials: "same-origin", cache: "no-store" });
        const page = response.ok ? await response.text() : "";
        if (page.includes('class="month-timeline"') && !page.includes("data-month-file-waiting")) {
          window.location.reload();
          return;
        }
      }
    } catch (_error) {
      /* a próxima rodada tenta de novo */
    }
    if (tries < 60) window.setTimeout(check, 20000);
  };
  window.setTimeout(check, 20000);
});
