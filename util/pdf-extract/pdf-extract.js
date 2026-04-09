import fs from 'fs';
import path from 'path';
import * as pdfjsLib from 'pdfjs-dist/legacy/build/pdf.mjs'; 

async function extractText(pdfPath) {
  const data = new Uint8Array(fs.readFileSync(pdfPath));
  
  const doc = await pdfjsLib.getDocument({ 
    data: data,
    standardFontDataUrl: 'node_modules/pdfjs-dist/standard_fonts/'
  }).promise;

  let fullText = '';
  for (let i = 1; i <= doc.numPages; i++) {
    const page = await doc.getPage(i);
    const content = await page.getTextContent();
    const text = content.items.map(item => item.str).join(' ');
    fullText += `\n\n--- Page ${i} ---\n${text}`;
  }
  return fullText;
}

const pdfPath = process.argv[2];
if (!pdfPath) {
  console.error('Usage: node pdf-extract.js <pdf-path>');
  process.exit(1);
}

extractText(pdfPath).then(text => {
  console.log(text);
}).catch(err => {
  console.error('Error:', err);
  process.exit(1);
});
