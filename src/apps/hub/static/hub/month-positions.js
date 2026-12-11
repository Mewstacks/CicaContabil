// D-498: “Buscar posição de títulos do Domínio” em segundo plano. O pedido vai ao agente sem
// recarregar a página (os anexos do passo 3 ficam onde estão) e a página acompanha a chegada.
(() => {
  const forms = [...document.querySelectorAll(".month-files-positions-form")];
  if (!forms.length) return;
  const POLL_MS = 20000;
  const LIMIT_MS = 20 * 60 * 1000;
  const READY = "A posição de títulos e as baixas do mês chegaram. Leia os arquivos do mês (de novo, se já leu) para usar a posição.";

  const show = (form, state, text) => {
    const box = form.querySelector(".month-files-positions");
    if (!box) return;
    box.dataset.state = state;
    const line = box.querySelector("p");
    if (line) {
      line.textContent = text;
      line.setAttribute("role", "status");
      line.setAttribute("aria-live", "polite");
    }
    const button = box.querySelector('button[value="request_positions"]');
    if (button) button.hidden = state !== "missing";
  };

  const post = async (form, action) => {
    const body = new FormData(form);
    body.set("action", action);
    const response = await fetch(form.action, {
      method: "POST",
      credentials: "same-origin",
      headers: { "X-CICA-Background": "1", "X-CSRFToken": body.get("csrfmiddlewaretoken") || "" },
      body,
    });
    const answer = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(answer.detail || "o servidor não respondeu");
    return answer;
  };

  const follow = (form) => {
    const started = Date.now();
    const tick = async () => {
      if (Date.now() - started > LIMIT_MS) {
        show(form, "waiting", "O agente ainda não devolveu a posição. Atualize a página mais tarde, ou envie os .xls de contas a receber e a pagar.");
        return;
      }
      if (document.hidden) {
        window.setTimeout(tick, POLL_MS);
        return;
      }
      try {
        const answer = await post(form, "position_status");
        if (answer.state === "ready") {
          show(form, "ready", READY);
          return;
        }
        if (answer.state === "missing") {
          show(form, "missing", answer.text);
          return;
        }
      } catch (error) {
        // rede instável: tenta de novo no próximo ciclo
      }
      window.setTimeout(tick, POLL_MS);
    };
    window.setTimeout(tick, POLL_MS);
  };

  forms.forEach((form) => {
    const box = form.querySelector(".month-files-positions");
    if (box && box.dataset.state === "waiting") follow(form);
    form.addEventListener("submit", async (event) => {
      if (!(event.submitter instanceof HTMLButtonElement) || event.submitter.value !== "request_positions") return;
      if (!window.fetch) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      const button = event.submitter;
      button.disabled = true;
      button.setAttribute("aria-busy", "true");
      button.textContent = button.dataset.busyLabel || "Pedindo ao agente…";
      try {
        const answer = await post(form, "request_positions");
        show(form, answer.state === "ready" ? "ready" : "waiting", answer.state === "ready" ? READY : answer.text);
        if (answer.state !== "ready") follow(form);
      } catch (error) {
        button.disabled = false;
        button.removeAttribute("aria-busy");
        button.textContent = "Buscar posição de títulos do Domínio";
        show(form, "missing", `Não deu para pedir ao agente (${error.message}). Tente de novo.`);
      }
    }, true);
  });
})();
