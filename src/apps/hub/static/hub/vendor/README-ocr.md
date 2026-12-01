# OCR no navegador — bibliotecas servidas pelo CICA (D-434)

Usadas só na tela “Fechamento do mês (simulação)” para ler documentos escaneados no navegador (D-434, D-436).
Nada é carregado de CDN.

| Pasta | Pacote npm | Versão | Integridade do pacote | Licença |
|---|---|---|---|---|
| `tesseract/` | `tesseract.js` | 7.0.0 | `sha512-exPBkd+z+wM1BuMkx/Bjv43OeLBxhL5kKWsz/9JY+DXcXdiBjiAch0V49QR3oAJqCaL5qURE0vx9Eo+G5YE7mA==` | Apache-2.0 |
| `tesseract/core/` | `tesseract.js-core` | 7.0.0 | `sha512-WnNH518NzmbSq9zgTPeoF8c+xmilS8rFIl1YKbk/ptuuc7p6cLNELNuPAzcmsYw450ca6bLa8j3t0VAtq435Vw==` | Apache-2.0 |
| `pdfium/` | `@embedpdf/pdfium` | 2.15.1 | `sha512-qDH4gEkGSQT0iM+07Hpm3LyvoB7PEFbW3Qyk6+LPkEYLJYfHagkHM1OzYlDq2EDOhJRguykTkzdMOT3/w27x5Q==` | MIT (PDFium: BSD-3-Clause, `LICENSE.pdfium`) |
| `tesseract/lang/` | modelo `por` (tessdata) | tesseract-lang 4.1.0 | ver `lang/README.md` | Apache-2.0 |

Alterações feitas nos arquivos do pacote:

- Removida a linha `//# sourceMappingURL=` de `tesseract.min.js`, `worker.min.js` e `pdfium/index.browser.js`:
  os mapas não são publicados e o `collectstatic` com manifesto falharia ao procurá-los.
- Do `@embedpdf/pdfium` só `dist/index.browser.js` e `dist/pdfium.wasm`, sem alteração além do item acima.
  O PDFium desenha as páginas no worker `hub/multisource-pdfium-worker.js` (D-436); o pdf.js da D-434 saiu.
- Só os núcleos com SIMD (`relaxedsimd-lstm` e `simd-lstm`): navegadores sem SIMD (anteriores a 2021) recebem
  mensagem para atualizar.

Para trocar a versão: `npm pack <pacote>@<versão> --ignore-scripts`, conferir a integridade com o registro,
repetir as alterações acima e registrar a nova versão aqui e na decisão.
