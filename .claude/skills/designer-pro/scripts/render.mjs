#!/usr/bin/env node
// Renderiza cada peça de um HTML em PNG (alta qualidade) + preview.png com todas lado a lado.
// Uma peça = <section class="peca"> (ou "slide"). Tamanho: data-size="LxA" na própria
// section ou no <body> (padrão 1080x1350). Cada peça pode ter um tamanho diferente.
// Uso: node render.mjs caminho/design.html [--scale 1] [--jpg]
//  --scale 2  exporta em 2x (impressão, telas retina)   --jpg  salva também JPEG (mais leve)
import { createRequire } from "node:module";
import path from "node:path";
import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require("playwright")); } catch { ({ chromium } = await import("playwright")); }

const file = process.argv[2];
if (!file) { console.error("Uso: node render.mjs <design.html> [--scale 1] [--jpg]"); process.exit(1); }
const arg = (k) => { const i = process.argv.indexOf(k); return i > -1 ? process.argv[i + 1] : null; };
const scale = Number(arg("--scale") || 1);
const jpg = process.argv.includes("--jpg");
const abs = path.resolve(file);
const outDir = path.dirname(abs);

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 2000, height: 2000 }, deviceScaleFactor: scale });
await page.goto(pathToFileURL(abs).href, { waitUntil: "networkidle" });
await page.evaluate(() => document.fonts.ready);

const bodySize = (await page.getAttribute("body", "data-size")) || "1080x1350";
// fixa largura/altura de cada peça pelo data-size (dela ou do body)
const sizes = await page.$$eval("section.peca, section.slide", (els, def) => els.map((s) => {
  const [w, h] = (s.dataset.size || def).split("x").map(Number);
  s.style.width = w + "px"; s.style.height = h + "px"; s.style.margin = "0 0 40px 0";
  return [w, h];
}), bodySize);
if (!sizes.length) { console.error("Nenhuma <section class=\"peca\"> encontrada."); process.exit(1); }

// fontes realmente usadas x carregadas (fonte faltando = design diferente do planejado)
const fontes = await page.evaluate(async () => {
  const usadas = new Set();
  document.querySelectorAll("section *").forEach((e) => usadas.add(getComputedStyle(e).fontFamily.split(",")[0].replace(/["']/g, "").trim()));
  const faltando = [];
  for (const f of usadas) if (!document.fonts.check(`16px "${f}"`) || ![...document.fonts].some((ff) => ff.family.replace(/["']/g, "") === f && ff.status === "loaded")) faltando.push(f);
  return { usadas: [...usadas], faltando: faltando.filter((f) => !/^(serif|sans-serif|monospace|system-ui)$/.test(f)) };
});
if (fontes.faltando.length) console.warn("Aviso: fonte(s) sem carregar (o navegador usou substituta):", fontes.faltando.join(", "));

// texto vazando da peça ou colado na borda
const avisos = await page.$$eval("section.peca, section.slide", (els) => els.map((s, i) => {
  const r = s.getBoundingClientRect(); const msgs = [];
  s.querySelectorAll("h1,h2,h3,h4,p,li,blockquote,span,.btn").forEach((e) => {
    if (!e.textContent.trim() || e.closest("[data-sangra]")) return;
    const b = e.getBoundingClientRect(); if (!b.width) return;
    if (b.right > r.right + 1 || b.bottom > r.bottom + 1 || b.left < r.left - 1 || b.top < r.top - 1) msgs.push(`"${e.textContent.trim().slice(0, 30)}" sai da peça`);
    if (e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).overflow !== "visible") msgs.push(`"${e.textContent.trim().slice(0, 30)}" cortado`);
  });
  s.querySelectorAll("img").forEach((im) => { if (!im.complete || !im.naturalWidth) msgs.push(`imagem não carregou: ${im.getAttribute("src")}`);
    else { const b = im.getBoundingClientRect(); if (im.naturalWidth < b.width * 0.9 && getComputedStyle(im).objectFit !== "contain") msgs.push(`imagem com baixa resolução (${im.naturalWidth}px para ${Math.round(b.width)}px): ${im.getAttribute("src")}`); } });
  return msgs.length ? `peça ${i + 1}: ${[...new Set(msgs)].join("; ")}` : null;
}).filter(Boolean));
avisos.forEach((m) => console.warn("Aviso:", m));

const els = await page.$$("section.peca, section.slide");
const files = [];
for (let i = 0; i < els.length; i++) {
  const nome = path.join(outDir, `peca-${String(i + 1).padStart(2, "0")}.png`);
  await els[i].screenshot({ path: nome });
  if (jpg) await els[i].screenshot({ path: nome.replace(/\.png$/, ".jpg"), type: "jpeg", quality: 92 });
  files.push(nome);
}

const tH = 480, gap = 16;
const thumbs = files.map((f, i) => ({ f, w: Math.round(tH * sizes[i][0] / sizes[i][1]) }));
const totalW = thumbs.reduce((a, t) => a + t.w + gap, gap);
const html = `<body style="margin:0;background:#111;display:flex;gap:${gap}px;padding:${gap}px">${thumbs.map((t) => `<img src="data:image/png;base64,${readFileSync(t.f).toString("base64")}" style="width:${t.w}px;height:${tH}px;border-radius:6px">`).join("")}</body>`;
const prev = await browser.newPage({ viewport: { width: Math.min(totalW, 16000), height: tH + gap * 2 } });
await prev.setContent(html, { waitUntil: "load" });
await prev.screenshot({ path: path.join(outDir, "preview.png") });
await browser.close();
console.log(`${files.length} peça(s) salvas em ${outDir} (escala ${scale}x)`);
files.forEach((f, i) => console.log(` - ${path.basename(f)}  ${sizes[i][0]}x${sizes[i][1]}`));
console.log(" - preview.png");
console.log("fontes usadas:", fontes.usadas.join(", "));
