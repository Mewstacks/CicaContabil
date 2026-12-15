// Fechamento do mês (D-458): todos os arquivos do mês de uma vez.
// O PDFium lê aqui o texto das primeiras páginas de cada PDF; ao servidor vão só esse texto e os .xls,
// para dizer o que é cada arquivo. O PDF sem texto (escaneado) não sai deste computador: vai para a
// leitura dos escaneados (D-434). A pessoa confere a lista e pode trocar o destino antes de simular.
(() => {
  const box = document.querySelector("[data-bulk]");
  if (!box) return;
  const form = box.closest("form");
  const input = box.querySelector("[data-bulk-input]");
  const status = box.querySelector("[data-bulk-status]");
  const list = box.querySelector("[data-bulk-list]");
  const scans = form.querySelector("[data-scans]");
  const scansInput = form.querySelector("[data-scans-input]");
  const actions = form.querySelectorAll('button[type="submit"]');
  const manual = form.querySelector("[data-manual]");
  const openManual = () => { if (manual) manual.open = true; };
  const SCANS = "scans";
  const ON_PAGE = {
    statement: "O extrato já está nesta página",
    ledger: "O Razão já vem do Domínio; não precisa enviar",
  };
  const PAGES = 2;
  const LIMIT = 16 * 1024;
  const targets = new Map();
  form.querySelectorAll('input[type="file"][name]').forEach((element) => targets.set(element.name, element));
  let items = [];
  let owned = new Set();
  let lastScans = [];
  let run = 0;

  const extension = (file) => ((file.name.match(/\.([^.]+)$/) || ["", ""])[1] || "").toLowerCase();
  const labelOf = (field) => {
    if (field === SCANS) return "Documentos escaneados (lidos neste computador)";
    const label = form.querySelector(`label[for="${targets.get(field).id}"]`);
    return label ? label.textContent.trim() : field;
  };
  const fits = (field, file) => {
    if (field === SCANS) return extension(file) === "pdf" && Boolean(scansInput);
    if (!targets.has(field)) return false;
    const accept = (targets.get(field).getAttribute("accept") || "").split(",");
    return accept.includes(`.${extension(file)}`);
  };
  const say = (text) => {
    status.hidden = !text;
    status.textContent = text;
  };
  const lock = (locked) => actions.forEach((button) => {
    button.disabled = locked;
    if (locked) button.setAttribute("aria-disabled", "true");
    else button.removeAttribute("aria-disabled");
  });
  const plural = (count, one, many) => `${count} ${count === 1 ? one : many}`;

  // D-498: a lista fica guardada neste navegador (IndexedDB) e volta ao recarregar a página.
  // Nada vai ao servidor antes de “Ler os documentos e gerar o arquivo” (D-462); o escaneado continua sem
  // sair deste computador (D-434). A lista expira em 3 dias.
  const KEEP_MS = 3 * 24 * 3600 * 1000;
  const monthInput = form.querySelector('[name="month"]');
  const storeKey = `${location.pathname}|${monthInput ? monthInput.value : ""}`;
  const openDb = () => new Promise((resolve, reject) => {
    if (!window.indexedDB) { reject(new Error("sem IndexedDB")); return; }
    const request = indexedDB.open("cica-month-files", 1);
    request.onupgradeneeded = () => request.result.createObjectStore("lists");
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
  const withStore = async (mode, work) => {
    const db = await openDb();
    try {
      return await new Promise((resolve, reject) => {
        const transaction = db.transaction("lists", mode);
        const request = work(transaction.objectStore("lists"));
        transaction.oncomplete = () => resolve(request ? request.result : undefined);
        transaction.onerror = () => reject(transaction.error);
        transaction.onabort = () => reject(transaction.error);
      });
    } finally {
      db.close();
    }
  };
  const save = () => {
    const kept = items.map(({ file, field, note }) => ({ file, field, note }));
    const work = kept.length
      ? (store) => store.put({ savedAt: Date.now(), items: kept }, storeKey)
      : (store) => store.delete(storeKey);
    withStore("readwrite", work).catch(() => {});
  };
  const load = async () => {
    try {
      const saved = await withStore("readonly", (store) => store.get(storeKey));
      if (!saved || !Array.isArray(saved.items) || Date.now() - saved.savedAt > KEEP_MS) return [];
      return saved.items.filter((item) => item && item.file instanceof Blob);
    } catch (error) {
      return [];
    }
  };

  // PDFium no worker (o mesmo dos escaneados), com pedidos numerados.
  const startPdfium = () => {
    const thread = new Worker(scans.dataset.pdfiumWorkerUrl, { type: "module" });
    const pending = new Map();
    let next = 0;
    thread.onmessage = (event) => {
      const waiting = pending.get(event.data.id);
      if (!waiting) return;
      pending.delete(event.data.id);
      if (event.data.error) waiting.reject(new Error(event.data.error));
      else waiting.resolve(event.data);
    };
    thread.onerror = (event) => {
      event.preventDefault();
      pending.forEach(({ reject }) => reject(new Error("o PDFium não abriu neste navegador")));
      pending.clear();
    };
    const call = (message, transfer = []) => new Promise((resolve, reject) => {
      next += 1;
      pending.set(next, { resolve, reject });
      thread.postMessage({ id: next, ...message }, transfer);
    });
    return { call, terminate: () => thread.terminate() };
  };

  const pdfTexts = async (files) => {
    const texts = new Map();
    if (!files.length) return texts;
    const pdfium = startPdfium();
    try {
      await pdfium.call({ type: "start", moduleUrl: scans.dataset.pdfiumModuleUrl, wasmUrl: scans.dataset.pdfiumWasmUrl });
      for (const [index, file] of files) {
        const key = `bulk-${index}`;
        try {
          const buffer = await file.arrayBuffer();
          await pdfium.call({ type: "open", key, buffer }, [buffer]);
          const { text } = await pdfium.call({ type: "text", key, pages: PAGES, limit: LIMIT });
          texts.set(index, text || "");
        } catch (error) {
          texts.set(index, null);
        }
        await pdfium.call({ type: "close" });
      }
    } finally {
      pdfium.terminate();
    }
    return texts;
  };

  const setFiles = (element, files) => {
    const transfer = new DataTransfer();
    files.forEach((file) => transfer.items.add(file));
    element.files = transfer.files;
  };

  // Cada destino recebe os arquivos escolhidos; um campo que só a seleção preencheu é limpo.
  const apply = () => {
    const chosen = new Map();
    items.forEach((item) => {
      if (!item.field) return;
      if (!chosen.has(item.field)) chosen.set(item.field, []);
      chosen.get(item.field).push(item.file);
    });
    targets.forEach((element, field) => {
      if (chosen.has(field)) setFiles(element, chosen.get(field));
      else if (owned.has(field)) setFiles(element, []);
    });
    owned = new Set([...chosen.keys()].filter((field) => field !== SCANS));
    const scanFiles = chosen.get(SCANS) || [];
    const same = scanFiles.length === lastScans.length && scanFiles.every((file, i) => file === lastScans[i]);
    if (scansInput && !same) {
      lastScans = scanFiles;
      setFiles(scansInput, scanFiles);
      scansInput.dispatchEvent(new Event("change"));
    }
  };

  const summary = () => {
    const placed = items.filter((item) => item.field).length;
    const left = items.length - placed;
    const parts = [`${plural(placed, "arquivo reconhecido", "arquivos reconhecidos")}`];
    if (left) parts.push(`${plural(left, "ficou", "ficaram")} de fora`);
    say(`${parts.join("; ")}. Confira a lista e troque o destino se precisar. A lista fica guardada neste navegador se a página recarregar.`);
  };

  const choose = (item, field) => {
    if (field && field !== SCANS) {
      items.forEach((other) => {
        if (other !== item && other.field === field) {
          other.field = "";
          other.note = `${other.note}; substituído por ${item.file.name}`;
        }
      });
    }
    item.field = field;
    render();
    apply();
    summary();
  };

  const render = () => {
    list.replaceChildren();
    items.forEach((item, position) => {
      const row = document.createElement("li");
      const name = document.createElement("strong");
      name.textContent = item.file.name;
      const note = document.createElement("small");
      note.textContent = item.field ? item.note : `${item.note || "Não reconhecido"} · não usado`;
      const select = document.createElement("select");
      select.id = `multisource-bulk-${position}`;
      select.setAttribute("aria-label", `Destino de ${item.file.name}`);
      const none = new Option("Não usar", "");
      select.add(none);
      [...targets.keys(), SCANS].forEach((field) => {
        if (fits(field, item.file)) select.add(new Option(labelOf(field), field));
      });
      select.value = item.field;
      select.addEventListener("change", () => choose(item, select.value));
      const drop = document.createElement("button");
      drop.type = "button";
      drop.className = "button button-quiet button-small";
      drop.textContent = "Tirar";
      drop.setAttribute("aria-label", `Tirar ${item.file.name} da lista`);
      drop.addEventListener("click", () => {
        items = items.filter((other) => other !== item);
        render();
        apply();
        if (items.length) summary();
        else say("");
      });
      row.className = item.field ? "" : "is-unplaced";
      row.append(name, note, select, drop);
      list.append(row);
    });
    if (items.length) {
      const last = document.createElement("li");
      last.className = "multisource-bulk-clear";
      const clear = document.createElement("button");
      clear.type = "button";
      clear.className = "button button-quiet button-small";
      clear.textContent = "Limpar a lista";
      clear.addEventListener("click", () => {
        items = [];
        render();
        apply();
        say("");
      });
      last.append(clear);
      list.append(last);
    }
    list.hidden = !items.length;
    save();
  };

  // D-493: uma nova seleção (ou outro arraste) soma à lista; o mesmo arquivo não entra duas vezes.
  const key = (file) => `${file.name}|${file.size}|${file.lastModified}`;
  const classify = async (picked) => {
    const mine = ++run;
    const known = new Set(items.map((item) => key(item.file)));
    const kept = items;
    const files = picked.filter((file) => !known.has(key(file)));
    if (!files.length) {
      if (!kept.length) say("");
      return;
    }
    try {
      new DataTransfer();
    } catch (error) {
      openManual();
      say("Este navegador não distribui os arquivos sozinho. Use “Anexar um por um”, logo abaixo.");
      return;
    }
    lock(true);
    say(`Lendo ${plural(files.length, "arquivo", "arquivos")}…`);
    try {
      const pdfs = files.map((file, index) => [index, file]).filter(([, file]) => extension(file) === "pdf");
      const texts = await pdfTexts(pdfs);
      if (mine !== run) return;
      const body = new FormData();
      const month = form.querySelector('[name="month"]');
      body.append("month", month ? month.value : "");
      const sent = [];
      const local = new Map();
      files.forEach((file, index) => {
        const ext = extension(file);
        if (ext === "pdf" && texts.get(index) === null) {
          local.set(index, { field: "", note: "PDF ilegível neste navegador" });
          return;
        }
        const slot = sent.length;
        sent.push(index);
        body.append(`ext_${slot}`, ext);
        if (ext === "pdf") body.append(`text_${slot}`, texts.get(index));
        if (ext === "xls") body.append(`file_${slot}`, file, file.name);
      });
      let found = [];
      if (sent.length) {
        body.append("count", String(sent.length));
        const response = await fetch(box.dataset.classifyUrl, {
          method: "POST",
          credentials: "same-origin",
          headers: { "X-CSRFToken": form.querySelector('[name="csrfmiddlewaretoken"]').value },
          body,
        });
        const answer = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(answer.detail || "o reconhecimento não respondeu");
        found = answer.files || [];
      }
      if (mine !== run) return;
      found.forEach((entry) => local.set(sent[entry.index], { field: entry.field, note: entry.note }));
      const added = files.map((file, index) => ({ file, ...(local.get(index) || { field: "", note: "" }) }));
      added.forEach((item) => {
        if (item.field && !fits(item.field, item.file)) {
          // D-462: no resultado da empresa, o extrato e o Razão já estão na página.
          if (ON_PAGE[item.field]) item.note = ON_PAGE[item.field];
          item.field = "";
        }
        // Um campo de arquivo único já ocupado na lista: o novo fica para a pessoa escolher.
        if (item.field && item.field !== SCANS && kept.some((other) => other.field === item.field)) {
          item.note = `${item.note}; ${labelOf(item.field)} já escolhido acima`;
          item.field = "";
        }
      });
      items = [...kept, ...added];
      // Destrava antes de distribuir: a leitura dos escaneados trava os botões de novo enquanto lê.
      lock(false);
      render();
      apply();
      summary();
    } catch (error) {
      if (mine === run) {
        lock(false);
        openManual();
        say(`Não deu para reconhecer os arquivos (${error.message}). Use “Anexar um por um”, logo abaixo.`);
      }
    }
  };

  input.addEventListener("change", () => {
    classify(Array.from(input.files || []));
    input.value = "";  // a lista guarda os arquivos; escolher de novo soma
  });
  box.addEventListener("dragover", (event) => {
    event.preventDefault();
    box.classList.add("is-dragging");
  });
  box.addEventListener("dragleave", () => box.classList.remove("is-dragging"));
  box.addEventListener("drop", (event) => {
    event.preventDefault();
    box.classList.remove("is-dragging");
    classify(Array.from((event.dataTransfer && event.dataTransfer.files) || []));
  });
  // D-498: ao abrir a página, a lista guardada volta (os escaneados são lidos de novo aqui).
  load().then((saved) => {
    if (!saved.length || items.length) return;
    items = saved.map((item) => {
      const field = item.field && fits(item.field, item.file) ? item.field : "";
      return { file: item.file, field, note: item.note || "" };
    });
    render();
    apply();
    summary();
    say(`A lista guardada neste navegador voltou: ${plural(items.length, "arquivo", "arquivos")}. Confira a lista e troque o destino se precisar.`);
  });
})();
