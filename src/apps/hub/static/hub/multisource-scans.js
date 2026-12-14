// Fechamento do mês (D-434, D-436): lê os documentos escaneados neste navegador.
// O PDF nunca sai do computador: cada página vira imagem pelo PDFium, num worker e com a mesma chamada do
// comando, e é lida pelo tesseract.js com o modelo "por". Só o TSV de cada página vai, num campo oculto,
// junto da simulação.
(() => {
  const box = document.querySelector("[data-scans]");
  if (!box) return;
  const form = box.closest("form");
  const input = box.querySelector("[data-scans-input]");
  const output = box.querySelector("[data-scans-output]");
  const statusBox = box.querySelector("[data-scans-status-box]");
  const status = box.querySelector("[data-scans-status]");
  const progress = box.querySelector("[data-scans-progress]");
  const actions = form.querySelectorAll('button[type="submit"][value="simulate"], button[type="submit"][value="zip"]');
  const MAX_FILES = 5;
  const MAX_BYTES = 100 * 1024 * 1024;
  const MAX_PAGES = 300;
  const MAX_PAGE_TSV = 256 * 1024;
  const MAX_TOTAL_TSV = 8 * 1024 * 1024;
  const MAX_AI_PAGES = 6;
  const SCALE = 3;
  const TSV_HEADER = "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext";
  // Módulo mínimo com uma instrução SIMD (mesmo teste do wasm-feature-detect).
  const SIMD_PROBE = new Uint8Array([0, 97, 115, 109, 1, 0, 0, 0, 1, 5, 1, 96, 0, 1, 123, 3, 2, 1, 0, 10, 10, 1, 8, 0, 65, 0, 253, 15, 253, 98, 11]);
  let run = 0;
  let worker = null;
  let pdfium = null;

  const say = (text, value) => {
    statusBox.hidden = false;
    status.textContent = text;
    if (typeof value === "number") progress.value = value;
  };
  const lock = (locked) => actions.forEach((button) => {
    button.disabled = locked;
    if (locked) button.setAttribute("aria-disabled", "true");
    else button.removeAttribute("aria-disabled");
  });
  const stop = async () => {
    const current = worker;
    worker = null;
    if (pdfium) pdfium.terminate();
    pdfium = null;
    if (current) await current.terminate().catch(() => {});
  };

  // PDFium no worker: cada pedido tem um número e a resposta volta com o mesmo número.
  const startPdfium = () => {
    const thread = new Worker(box.dataset.pdfiumWorkerUrl, { type: "module" });
    const pending = new Map();
    let next = 0;
    const fault = (text) => {
      pending.forEach(({ reject }) => reject(new Error(text)));
      pending.clear();
    };
    thread.onmessage = (event) => {
      const waiting = pending.get(event.data.id);
      if (!waiting) return;
      pending.delete(event.data.id);
      if (event.data.error) waiting.reject(new Error(event.data.error));
      else waiting.resolve(event.data);
    };
    thread.onerror = (event) => { event.preventDefault(); fault("o PDFium não abriu neste navegador"); };
    const call = (message, transfer = []) => new Promise((resolve, reject) => {
      next += 1;
      pending.set(next, { resolve, reject });
      thread.postMessage({ id: next, ...message }, transfer);
    });
    return { call, terminate: () => { fault("leitura interrompida"); thread.terminate(); } };
  };
  const fail = async (text) => {
    output.value = "";
    progress.value = 0;
    say(`${text} A conferência do mês pode seguir sem os escaneados.`);
    await stop();
    lock(false);
  };
  const plural = (count, one, many) => `${count} ${count === 1 ? one : many}`;

  const tsvOf = (tsv) => {
    const text = (tsv || "").replace(/\r\n?/g, "\n");
    return text.startsWith("level\t") ? text : `${TSV_HEADER}\n${text}`;
  };

  const pageImage = async (key, number) => {
    const { width, height, pixels } = await pdfium.call({ type: "render", key, page: number, scale: SCALE });
    const canvas = document.createElement("canvas");
    canvas.width = width;
    canvas.height = height;
    canvas.getContext("2d").putImageData(new ImageData(new Uint8ClampedArray(pixels), width, height), 0, 0);
    return canvas;
  };

  const readPage = async (key, number) => {
    const canvas = await pageImage(key, number);
    try {
      const { data } = await worker.recognize(canvas, {}, { text: false, tsv: true });
      return tsvOf(data.tsv);
    } finally {
      canvas.width = 0;
      canvas.height = 0;
    }
  };

  // D-463 item 8: imagem reduzida (JPEG) da página que o OCR não entendeu, para a IA ler.
  const MAX_IMAGE_SIDE = 1600;
  const MAX_IMAGE_CHARS = 780 * 1024;
  const aiImage = async (key, number) => {
    const source = await pageImage(key, number);
    const ratio = Math.min(1, MAX_IMAGE_SIDE / Math.max(source.width, source.height));
    const canvas = document.createElement("canvas");
    canvas.width = Math.round(source.width * ratio);
    canvas.height = Math.round(source.height * ratio);
    const context = canvas.getContext("2d");
    context.fillStyle = "#fff";
    context.fillRect(0, 0, canvas.width, canvas.height);
    context.drawImage(source, 0, 0, canvas.width, canvas.height);
    source.width = 0;
    source.height = 0;
    try {
      for (const quality of [0.75, 0.55, 0.4]) {
        const url = canvas.toDataURL("image/jpeg", quality);
        if (url.length <= MAX_IMAGE_CHARS) return url;
      }
      return "";
    } finally {
      canvas.width = 0;
      canvas.height = 0;
    }
  };

  const reread = async (pages, stage = "") => {
    const response = await fetch(box.dataset.rereadUrl + (stage ? `?stage=${stage}` : ""), {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": form.querySelector('[name="csrfmiddlewaretoken"]').value,
      },
      body: JSON.stringify({ pages }),
    });
    const body = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(body.detail || "Não foi possível conferir a leitura.");
    return body.pages || [];
  };

  const read = async (files) => {
    const mine = ++run;
    const current = () => mine === run;
    await stop();
    output.value = "";
    if (!files.length) {
      statusBox.hidden = true;
      lock(false);
      return;
    }
    if (files.length > MAX_FILES) return fail(`Escolha até ${MAX_FILES} arquivos.`);
    const tooBig = files.find((file) => file.size > MAX_BYTES);
    if (tooBig) return fail(`${tooBig.name}: arquivo maior que 100 MiB.`);
    if (typeof WebAssembly !== "object" || !WebAssembly.validate(SIMD_PROBE) || typeof window.Tesseract !== "object") {
      return fail("Este navegador não lê documentos escaneados; atualize o Chrome, o Edge ou o Firefox.");
    }
    lock(true);
    const started = performance.now();
    say("Preparando a leitura…", 0);
    try {
      pdfium = startPdfium();
      await pdfium.call({ type: "start", moduleUrl: box.dataset.pdfiumModuleUrl, wasmUrl: box.dataset.pdfiumWasmUrl });
      const documents = [];
      let total = 0;
      for (const [index, file] of files.entries()) {
        const key = String(index);
        const buffer = await file.arrayBuffer();
        const { pages } = await pdfium.call({ type: "open", key, buffer }, [buffer]);
        if (pages > MAX_PAGES) return fail(`${file.name}: mais de ${MAX_PAGES} páginas.`);
        if (!pages) return fail(`${file.name}: PDF sem páginas.`);
        documents.push({ file, key, pages });
        total += pages;
      }
      if (!current()) return;
      worker = await window.Tesseract.createWorker("por", 1, {
        workerPath: box.dataset.ocrWorkerUrl,
        corePath: box.dataset.ocrCoreUrl,
        langPath: box.dataset.ocrLangUrl,
        gzip: false,
        workerBlobURL: false,
      });
      let done = 0;
      let size = 0;
      let aiSent = 0;
      const files_ = [];
      for (const { file, key, pages: count } of documents) {
        await worker.setParameters({ tessedit_pageseg_mode: "4" });
        const pages = [];
        for (let number = 1; number <= count; number += 1) {
          if (!current()) return;
          say(`Lendo ${file.name}: página ${number} de ${count} (${done + 1} de ${total} no total).`, done / total);
          const tsv = await readPage(key, number);
          const bytes = new Blob([tsv]).size;
          size += bytes;
          if (bytes > MAX_PAGE_TSV || size > MAX_TOTAL_TSV) {
            return fail(`${file.name}: a leitura ficou grande demais (página ${number}).`);
          }
          pages.push({ page: number, tsv });
          done += 1;
        }
        // Segunda leitura (psm 6) só nas páginas cujo valor não foi lido, como no comando.
        const again = await reread(pages);
        if (again.length) {
          await worker.setParameters({ tessedit_pageseg_mode: "6" });
          for (const [index, number] of again.entries()) {
            if (!current()) return;
            say(`Relendo ${file.name}: ${index + 1} de ${plural(again.length, "página", "páginas")} sem valor na primeira leitura.`, done / total);
            const tsv = await readPage(key, number);
            const bytes = new Blob([tsv]).size;
            size += bytes;
            if (bytes > MAX_PAGE_TSV || size > MAX_TOTAL_TSV) {
              return fail(`${file.name}: a leitura ficou grande demais (página ${number}).`);
            }
            pages.find((item) => item.page === number).retry_tsv = tsv;
          }
        }
        if (box.dataset.aiPages === "1" && aiSent < MAX_AI_PAGES) {
          const forAi = (await reread(pages, "ai")).slice(0, MAX_AI_PAGES - aiSent);
          for (const [index, number] of forAi.entries()) {
            if (!current()) return;
            say(`Preparando para a IA: ${index + 1} de ${plural(forAi.length, "página", "páginas")} que a leitura não entendeu.`, done / total);
            const image = await aiImage(key, number);
            if (image) {
              pages.find((item) => item.page === number).image = image;
              aiSent += 1;
            }
          }
        }
        files_.push({ name: file.name, pages });
      }
      if (!current()) return;
      output.value = JSON.stringify({ version: 1, files: files_ });
      const seconds = Math.round((performance.now() - started) / 1000);
      const aiText = aiSent ? ` ${plural(aiSent, "página que a leitura não entendeu vai", "páginas que a leitura não entendeu vão")} como imagem para a IA ler.` : "";
      // D-508 item 1: é só a leitura neste computador; o envio ainda falta.
      const next = actions[0] ? actions[0].textContent.trim() : "enviar";
      say(`Escaneados lidos neste computador: ${plural(total, "página", "páginas")} de ${plural(files_.length, "arquivo", "arquivos")} em ${seconds} s. Falta enviar: clique em “${next}”. Só o texto lido vai; o PDF não é enviado.${aiText}`, 1);
      await stop();
      lock(false);
    } catch (error) {
      if (current()) await fail(`Não foi possível ler os escaneados (${error && error.message ? error.message : "erro do navegador"}).`);
    }
  };

  input.addEventListener("change", () => { read(Array.from(input.files || [])); });
  // Voltar à página pelo histórico não deve reaproveitar uma leitura de arquivos que não estão mais escolhidos.
  window.addEventListener("pageshow", () => {
    if (!input.files || !input.files.length) {
      output.value = "";
      statusBox.hidden = true;
      lock(false);
    }
  });
})();
