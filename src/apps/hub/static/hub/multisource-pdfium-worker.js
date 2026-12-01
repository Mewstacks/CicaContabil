// Fechamento do mês (D-436): desenha as páginas dos escaneados com o PDFium, dentro deste worker.
// O WebAssembly só compila aqui; a página mantém a CSP sem exceção. A chamada repete a do comando
// (pypdfium2): bitmap BGR, fundo branco, anotações, escala 3 com tamanho arredondado para cima, e o
// cinza usa a fórmula do Pillow (convert("L")). Devolve a página em RGBA cinza; nada sai do navegador.
let pdfium = null;
const documents = new Map();

const start = async (moduleUrl, wasmUrl) => {
  if (pdfium) return pdfium;
  const { init } = await import(moduleUrl);
  const response = await fetch(wasmUrl, { credentials: "same-origin" });
  if (!response.ok) throw new Error("PDFium indisponível");
  pdfium = await init({ wasmBinary: await response.arrayBuffer() });
  pdfium.PDFiumExt_Init();
  return pdfium;
};

const open = (key, buffer) => {
  const bytes = new Uint8Array(buffer);
  const pointer = pdfium.pdfium.wasmExports.malloc(bytes.length);
  pdfium.pdfium.HEAPU8.set(bytes, pointer);
  const document = pdfium.FPDF_LoadMemDocument(pointer, bytes.length, "");
  if (!document) {
    pdfium.pdfium.wasmExports.free(pointer);
    throw new Error("PDF ilegível");
  }
  documents.set(key, { document, pointer });
  return pdfium.FPDF_GetPageCount(document);
};

const render = (key, number, scale) => {
  const { document } = documents.get(key);
  const page = pdfium.FPDF_LoadPage(document, number - 1);
  if (!page) throw new Error(`página ${number} ilegível`);
  const width = Math.ceil(pdfium.FPDF_GetPageWidthF(page) * scale);
  const height = Math.ceil(pdfium.FPDF_GetPageHeightF(page) * scale);
  const bitmap = pdfium.FPDFBitmap_CreateEx(width, height, 2, 0, 0); // FPDFBitmap_BGR
  try {
    pdfium.FPDFBitmap_FillRect(bitmap, 0, 0, width, height, 0xffffffff);
    pdfium.FPDF_RenderPageBitmap(bitmap, page, 0, 0, width, height, 0, 1); // FPDF_ANNOT
    const buffer = pdfium.FPDFBitmap_GetBuffer(bitmap);
    const stride = pdfium.FPDFBitmap_GetStride(bitmap);
    const heap = pdfium.pdfium.HEAPU8;
    const pixels = new Uint8ClampedArray(width * height * 4);
    for (let y = 0; y < height; y += 1) {
      let source = buffer + y * stride;
      let target = y * width * 4;
      for (let x = 0; x < width; x += 1, source += 3, target += 4) {
        const gray = (heap[source + 2] * 19595 + heap[source + 1] * 38470 + heap[source] * 7471 + 0x8000) >> 16;
        pixels[target] = gray;
        pixels[target + 1] = gray;
        pixels[target + 2] = gray;
        pixels[target + 3] = 255;
      }
    }
    return { width, height, pixels };
  } finally {
    pdfium.FPDFBitmap_Destroy(bitmap);
    pdfium.FPDF_ClosePage(page);
  }
};

const close = () => {
  for (const { document, pointer } of documents.values()) {
    pdfium.FPDF_CloseDocument(document);
    pdfium.pdfium.wasmExports.free(pointer);
  }
  documents.clear();
};

self.onmessage = async (event) => {
  const { id, type } = event.data;
  try {
    if (type === "start") {
      await start(event.data.moduleUrl, event.data.wasmUrl);
      self.postMessage({ id });
    } else if (type === "open") {
      self.postMessage({ id, pages: open(event.data.key, event.data.buffer) });
    } else if (type === "render") {
      const { width, height, pixels } = render(event.data.key, event.data.page, event.data.scale);
      self.postMessage({ id, width, height, pixels: pixels.buffer }, [pixels.buffer]);
    } else if (type === "close") {
      if (pdfium) close();
      self.postMessage({ id });
    }
  } catch (error) {
    self.postMessage({ id, error: error && error.message ? error.message : "erro do PDFium" });
  }
};
