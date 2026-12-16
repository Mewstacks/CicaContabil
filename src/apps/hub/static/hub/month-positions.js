// D-530: a posição de títulos vem sozinha; a página mostra a situação e acompanha a chegada.
// “Atualizar” pede outra sem recarregar a página, e os anexos ficam onde estão (D-498).
(() => {
  const forms = [...document.querySelectorAll(".month-files-positions-form")];
  if (!forms.length) return;
  const POLL_MS = 20000;
  const LIMIT_MS = 20 * 60 * 1000;
  const BUSY = new Set(["waiting", "updating"]);

  const show = (form, state, text, label = "") => {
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
    if (!button) return;
    button.disabled = false;
    button.removeAttribute("aria-busy");
    if (label) button.textContent = label;
    button.hidden = !label;
  };

  const post = async (form, action) => {
    const body = new FormData(form);
    body.set("action", action);
    // form.action seria o botão de name="action", não o endereço
    const response = await fetch(form.getAttribute("action"), {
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
        const box = form.querySelector(".month-files-positions");
        if (box && box.dataset.state === "updating") return; // a última recebida continua valendo
        show(form, "waiting", "A posição ainda não chegou. Volte a esta página mais tarde.");
        return;
      }
      if (document.hidden) {
        window.setTimeout(tick, POLL_MS);
        return;
      }
      try {
        const answer = await post(form, "position_status");
        if (!BUSY.has(answer.state)) {
          show(form, answer.state, answer.text, answer.button);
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
    if (box && BUSY.has(box.dataset.state)) follow(form);
    form.addEventListener("submit", async (event) => {
      if (!(event.submitter instanceof HTMLButtonElement) || event.submitter.value !== "request_positions") return;
      if (!window.fetch) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      const button = event.submitter;
      const label = button.textContent;
      const before = form.querySelector(".month-files-positions");
      const state = before ? before.dataset.state : "missing";
      button.disabled = true;
      button.setAttribute("aria-busy", "true");
      button.textContent = button.dataset.busyLabel || "Pedindo…";
      try {
        const answer = await post(form, "request_positions");
        show(form, answer.state, answer.text, answer.button);
        if (BUSY.has(answer.state)) follow(form);
      } catch (error) {
        show(form, state, `Não deu para pedir a posição (${error.message}). Tente de novo.`, label);
      }
    }, true);
  });
})();
