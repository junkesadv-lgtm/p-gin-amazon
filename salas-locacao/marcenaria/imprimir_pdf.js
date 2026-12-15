const { chromium } = require('playwright');
(async () => {
  const [, , src, out] = process.argv;
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + src, { waitUntil: 'networkidle' });
  await p.pdf({ path: out, format: 'A4', printBackground: true, preferCSSPageSize: true,
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: `<div style="font-size:7px;font-family:Inter,sans-serif;color:#777;width:100%;padding:0 14mm;display:flex;justify-content:space-between"><span>${process.argv[4] || "Caderno de marcenaria — Sala 01 · R0 · 15/12/2026"}</span><span><span class="pageNumber"></span>/<span class="totalPages"></span></span></div>` });
  await b.close();
})();
