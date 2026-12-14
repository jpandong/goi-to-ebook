// Render a print HTML file to PDF with Chromium (Playwright).
// outline: true turns the h1/h2 headings into PDF bookmarks;
// internal #links and external links stay clickable.
// Usage: node render_pdf.js input.html output.pdf "Running header text"
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const [input, output, header = ''] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + path.resolve(input), { waitUntil: 'load' });
  await page.emulateMedia({ media: 'print' });
  const small = 'font-family: Inter, Helvetica, sans-serif; font-size: 8px; color: #8a877f; width: 100%; padding: 0 18mm;';
  await page.pdf({
    path: output,
    format: 'A4',
    printBackground: true,
    outline: true,
    tagged: true,
    displayHeaderFooter: true,
    headerTemplate: `<div style="${small} text-align: right;">${header}</div>`,
    footerTemplate: `<div style="${small} text-align: center;"><span class="pageNumber"></span></div>`,
    margin: { top: '20mm', bottom: '20mm', left: '20mm', right: '20mm' },
  });
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
