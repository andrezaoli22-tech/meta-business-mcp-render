#!/usr/bin/env node
// Desmonta um design HTML em camadas editáveis para virar PPTX (Canva, Google Slides, PowerPoint, Keynote).
//
// Para cada <section class="peca"> (ou "slide"), na ordem de pintura:
//   - fundo da peça (cor sólida; gradiente/imagem viram figura)
//   - BLOCOS: elementos e ::before/::after com cor sólida ou contorno → retângulos editáveis (com raio e opacidade)
//   - FIGURAS: fotos, SVGs, gradientes, texturas, efeitos → PNG/JPEG recortados no lugar exato (trocáveis)
//   - TEXTOS: cada bloco de texto vira uma caixa editável, com trechos (cor, peso, tamanho, itálico,
//             sublinhado, caixa-alta, espaçamento) preservados
// Grupos rasterizados com o texto junto (não editável): [data-raster], elementos girados (transform),
// texto com preenchimento em gradiente (background-clip:text) ou só contorno.
//
// Saída: <pasta>/export/layout.json + <pasta>/export/fig-PP-N.(png|jpg)
// Uso: node extract_layout.mjs caminho/design.html
import { createRequire } from "node:module";
import path from "node:path";
import fs from "node:fs";
import { pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require("playwright")); } catch { ({ chromium } = await import("playwright")); }

const abs = path.resolve(process.argv[2] || "");
if (!fs.existsSync(abs)) { console.error("Uso: node extract_layout.mjs <design.html>"); process.exit(1); }
const out = path.join(path.dirname(abs), "export");
fs.rmSync(out, { recursive: true, force: true });
fs.mkdirSync(out, { recursive: true });

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 2000, height: 2000 } });
await page.goto(pathToFileURL(abs).href, { waitUntil: "networkidle" });
await page.evaluate(() => document.fonts.ready);
const bodySize = (await page.getAttribute("body", "data-size")) || "1080x1350";
await page.$$eval("section.peca, section.slide", (els, def) => els.forEach((s) => {
  const [w, h] = (s.dataset.size || def).split("x").map(Number);
  s.style.width = w + "px"; s.style.height = h + "px"; s.style.margin = "0 0 60px 0";
}), bodySize);

const result = await page.evaluate(() => {
  const avisos = [];
  const transparent = (c) => !c || c === "transparent" || /rgba\([^)]*,\s*0\)$/.test(c);
  const MEDIA = ".media,.full,[data-media],figure,img,svg,canvas,video,picture";
  const INLINE = new Set(["inline", "contents"]);
  const rotated = (st) => st.transform && st.transform !== "none" && !/^matrix\(1, 0, 0, 1,/.test(st.transform);
  const fancyText = (st) => st.webkitBackgroundClip === "text" || st.backgroundClip === "text" || (transparent(st.color) && parseFloat(st.webkitTextStrokeWidth) > 0);
  let seq = 0;
  const pecas = [...document.querySelectorAll("section.peca, section.slide")];
  const dados = pecas.map((s, si) => {
    const R = s.getBoundingClientRect();
    const box = (r) => ({ x: r.left - R.left, y: r.top - R.top, w: r.width, h: r.height });
    const items = [];
    const zOf = (el) => { let z = 0; for (let p = el; p && p !== s; p = p.parentElement) { const v = parseInt(getComputedStyle(p).zIndex); if (!isNaN(v)) z = Math.max(z, v); } return z; };
    const opOf = (el) => { let o = 1; for (let p = el; p && p !== s.parentElement; p = p.parentElement) o *= parseFloat(getComputedStyle(p).opacity); return o; };
    // grupos rasterizados inteiros (com descendentes)
    const grupos = new Set();
    s.querySelectorAll("*").forEach((el) => {
      const st = getComputedStyle(el);
      if (st.display === "none" || st.visibility === "hidden") return;
      if ([...grupos].some((g) => g.contains(el))) return;
      const keep = el.hasAttribute("data-raster") || rotated(st) || fancyText(st);
      if (keep || el.matches(MEDIA)) {
        if (el.matches(MEDIA) && !keep && el.parentElement?.closest(MEDIA) && s.contains(el.parentElement.closest(MEDIA))) return;
        grupos.add(el);
        el.dataset.xGrupo = keep ? "texto" : "midia";
        if (rotated(st) && /[^\s]/.test(el.textContent)) avisos.push(`peça ${si + 1}: "${el.textContent.trim().slice(0, 25)}" está girado → vai como imagem (não editável)`);
        if (fancyText(st)) avisos.push(`peça ${si + 1}: "${el.textContent.trim().slice(0, 25)}" tem gradiente/contorno no texto → vai como imagem`);
      }
    });
    const inGrupo = (el) => [...grupos].find((g) => g === el || g.contains(el));

    // fundo da peça
    const cs = getComputedStyle(s);
    let bg = cs.backgroundColor;
    if (cs.backgroundImage !== "none") { s.dataset.xFig = "self"; items.push({ tipo: "fig", modo: "self", sel: `[data-x-id="${si}-bg"]`, ...box(R), z: -1, ord: seq++ }); s.dataset.xId = `${si}-bg`; }

    s.querySelectorAll("*").forEach((el) => {
      const st = getComputedStyle(el);
      if (st.display === "none" || st.visibility === "hidden") return;
      const g = inGrupo(el);
      const ord = seq++;
      const z = zOf(el);
      if (g === el) {
        el.dataset.xId = `${si}-${ord}`;
        items.push({ tipo: "fig", modo: el.dataset.xGrupo, sel: `[data-x-id="${si}-${ord}"]`, ...box(el.getBoundingClientRect()), z, ord, radius: parseFloat(st.borderTopLeftRadius) || 0 });
      }
      if (g) { if (g.dataset.xGrupo === "texto") return; }
      const r = el.getBoundingClientRect();
      if (!g) {
        // bloco de cor / contorno
        const sides = ["Top", "Right", "Bottom", "Left"].map((k) => parseFloat(st["border" + k + "Width"]) || 0);
        const full = sides.every((v) => v > 0 && v === sides[0]) && st.borderTopStyle !== "none" && !transparent(st.borderTopColor);
        if (st.backgroundImage !== "none") {
          el.dataset.xId = `${si}-${ord}`;
          items.push({ tipo: "fig", modo: "self", sel: `[data-x-id="${si}-${ord}"]`, ...box(r), z, ord, radius: parseFloat(st.borderTopLeftRadius) || 0 });
        } else if ((!transparent(st.backgroundColor) || full) && !INLINE.has(st.display)) { // inline com fundo = marca-texto (vai no texto)
          items.push({ tipo: "bloco", ...box(r), z, ord, cor: st.backgroundColor, radius: parseFloat(st.borderTopLeftRadius) || 0, opacidade: opOf(el), borda: full ? { w: sides[0], cor: st.borderTopColor } : null });
        }
        // bordas parciais (ex.: só border-bottom) → linhas
        ["Top", "Bottom", "Left", "Right"].forEach((k, i) => {
          if (full) return;
          const w = parseFloat(st["border" + k + "Width"]) || 0;
          if (!w || st["border" + k + "Style"] === "none" || transparent(st["border" + k + "Color"])) return;
          const b = box(r);
          const L = k === "Top" ? { ...b, h: w } : k === "Bottom" ? { ...b, y: b.y + b.h - w, h: w } : k === "Left" ? { ...b, w } : { ...b, x: b.x + b.w - w, w };
          items.push({ tipo: "bloco", ...L, z, ord, cor: st["border" + k + "Color"], radius: 0, opacidade: opOf(el) });
        });
        // ::before / ::after com fundo (linhas, faixas, marca-texto, overlays chapados)
        for (const ps of ["::before", "::after"]) {
          const p = getComputedStyle(el, ps);
          if (!p.content || p.content === "none" || p.display === "none") continue;
          const txt = p.content.replace(/^["']|["']$/g, "");
          if (txt && !/^counter/.test(p.content) && p.content !== '""' && p.content !== "''") avisos.push(`peça ${si + 1}: texto em ${ps} ("${txt.slice(0, 20)}") não vira caixa editável — prefira elemento real`);
          if (p.position !== "absolute") continue;
          const W = parseFloat(p.width), H = parseFloat(p.height);
          if (!(W > 0 && H > 0)) continue;
          const left = p.left !== "auto" ? parseFloat(p.left) : p.right !== "auto" ? r.width - parseFloat(p.right) - W : 0;
          const top = p.top !== "auto" ? parseFloat(p.top) : p.bottom !== "auto" ? r.height - parseFloat(p.bottom) - H : 0;
          const bx = { x: r.left - R.left + left, y: r.top - R.top + top, w: W, h: H };
          if (p.backgroundImage !== "none") { avisos.push(`peça ${si + 1}: gradiente em ${ps} de <${el.tagName.toLowerCase()} class="${el.className}"> não exporta — coloque-o num <div> real ou dentro de .media`); continue; }
          if (!transparent(p.backgroundColor)) items.push({ tipo: "bloco", ...bx, z: z + (parseInt(p.zIndex) || 0), ord: ps === "::before" ? ord - 0.1 : ord + 0.9, cor: p.backgroundColor, radius: parseFloat(p.borderTopLeftRadius) || 0, opacidade: opOf(el) * parseFloat(p.opacity) });
        }
      }
      // bloco de texto: elemento não-inline com nó de texto direto
      if (INLINE.has(st.display)) return;
      const temTexto = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()) ||
        [...el.children].some((c) => INLINE.has(getComputedStyle(c).display) && c.textContent.trim() && !c.matches(MEDIA));
      if (!temTexto) return;
      const runs = []; const range = document.createRange(); const rects = [];
      const walk = (node, top) => {
        if (node.nodeType === 3) {
          const t = node.textContent.replace(/\s+/g, " ");
          if (!t.trim() && !(t === " " && runs.length)) return;
          const ps = getComputedStyle(node.parentElement);
          range.selectNodeContents(node); [...range.getClientRects()].forEach((q) => q.width && rects.push(q));
          runs.push({ text: t, color: ps.color, weight: +ps.fontWeight, size: parseFloat(ps.fontSize), font: ps.fontFamily.split(",")[0].replace(/["']/g, "").trim(),
            spacing: parseFloat(ps.letterSpacing) || 0, upper: ps.textTransform === "uppercase", italic: ps.fontStyle === "italic", underline: /underline/.test(ps.textDecorationLine),
            hl: !top && !transparent(ps.backgroundColor) ? ps.backgroundColor : null });
        } else if (node.nodeName === "BR") runs.push({ br: true });
        else if (node.nodeType === 1) {
          const ps = getComputedStyle(node);
          if (ps.display === "none" || !INLINE.has(ps.display) || node.matches(MEDIA)) return;
          node.childNodes.forEach((c) => walk(c, false));
        }
      };
      el.childNodes.forEach((c) => walk(c, true));
      if (!runs.some((x) => x.text && x.text.trim()) || !rects.length) return;
      const tr = { left: Math.min(...rects.map((q) => q.left)), right: Math.max(...rects.map((q) => q.right)), top: Math.min(...rects.map((q) => q.top)), bottom: Math.max(...rects.map((q) => q.bottom)) };
      const pl = parseFloat(st.paddingLeft) + parseFloat(st.borderLeftWidth), pr = parseFloat(st.paddingRight) + parseFloat(st.borderRightWidth);
      const cl = r.left + pl, cr = r.right - pr;
      const linhas = new Set(rects.map((q) => Math.round(q.top))).size;
      let align = st.textAlign === "start" ? "left" : st.textAlign === "end" ? "right" : st.textAlign;
      if (align === "justify") align = "left";
      const gl = tr.left - cl, gr = cr - tr.right;
      if (linhas === 1 && align === "left" && gl > 4) align = Math.abs(gl - gr) < 6 ? "center" : gr < 4 ? "right" : "left";
      const fs = parseFloat(st.fontSize);
      const lh = st.lineHeight === "normal" ? 1.2 : parseFloat(st.lineHeight) / fs;
      const x = align === "left" && linhas === 1 ? tr.left : cl;
      items.push({ tipo: "texto", x: x - R.left, y: tr.top - R.top, w: (align === "left" && linhas === 1 ? cr - tr.left : cr - cl), h: tr.bottom - tr.top,
        linhas, align, lineHeight: lh, areaLinha: rects[0].height, runs, z: zOf(el), ord: ord + 0.5, opacidade: opOf(el), nome: (el.className || el.tagName).toString().slice(0, 30) });
    });
    items.sort((a, b) => a.z - b.z || a.ord - b.ord);
    const [w, h] = (s.dataset.size || document.body.dataset.size || "1080x1350").split("x").map(Number);
    return { w, h, bg, items };
  });
  return { pecas: dados, avisos };
});

// fotografa cada figura isolada (fundo transparente), recortada ao limite da peça
await page.addStyleTag({ content: `
  body.x-iso{background:transparent!important}
  body.x-iso section:not(.x-alvo){background:transparent!important}
  body.x-iso section *{visibility:hidden!important}
  body.x-iso section::before, body.x-iso section::after{visibility:hidden!important}
  body.x-iso .x-alvo{visibility:visible!important}
  body.x-iso .x-alvo.x-tudo *{visibility:visible!important}
  body.x-iso .x-alvo.x-semtexto, body.x-iso .x-alvo.x-semtexto *{color:transparent!important;-webkit-text-stroke-color:transparent!important;text-shadow:none!important}
  body.x-iso.x-bg section.x-alvo{visibility:visible!important}` });
const secs = await page.$$("section.peca, section.slide");
for (let si = 0; si < result.pecas.length; si++) {
  const p = result.pecas[si];
  const R = await secs[si].boundingBox();
  let n = 0;
  for (const it of p.items.filter((i) => i.tipo === "fig")) {
    n++;
    const x0 = Math.max(0, it.x), y0 = Math.max(0, it.y), x1 = Math.min(p.w, it.x + it.w), y1 = Math.min(p.h, it.y + it.h);
    if (x1 - x0 < 1 || y1 - y0 < 1) { it.skip = true; continue; }
    Object.assign(it, { x: x0, y: y0, w: x1 - x0, h: y1 - y0 });
    await page.evaluate(({ sel, modo, isBg }) => {
      document.body.classList.add("x-iso"); document.body.classList.toggle("x-bg", isBg);
      const el = document.querySelector(sel);
      el.classList.add("x-alvo");
      if (modo === "midia") el.classList.add("x-tudo", "x-semtexto");
      if (modo === "texto") el.classList.add("x-tudo");
      if (modo === "self") el.classList.add("x-semtexto");
      if (isBg) el.style.setProperty("background-color", "transparent", "important");
    }, { sel: it.sel, modo: it.modo, isBg: it.z === -1 });
    const opaco = it.modo === "midia" && !it.radius && it.z !== -1;
    const file = `fig-${String(si + 1).padStart(2, "0")}-${n}.${opaco ? "jpg" : "png"}`;
    await page.screenshot({ fullPage: true, path: path.join(out, file), clip: { x: R.x + x0, y: R.y + y0, width: x1 - x0, height: y1 - y0 }, omitBackground: !opaco, ...(opaco ? { type: "jpeg", quality: 90 } : {}) });
    await page.evaluate(({ sel }) => { const el = document.querySelector(sel); el.classList.remove("x-alvo", "x-tudo", "x-semtexto"); el.style.removeProperty("background-color"); document.body.classList.remove("x-iso", "x-bg"); }, { sel: it.sel });
    it.arquivo = file; it.nome = it.modo === "midia" ? "Foto / imagem (substituir)" : it.modo === "texto" ? "Arte com texto (imagem)" : "Fundo / efeito";
  }
  p.items = p.items.filter((i) => !i.skip);
}
fs.writeFileSync(path.join(out, "layout.json"), JSON.stringify({ origem: path.basename(abs), pecas: result.pecas }, null, 1));
await browser.close();
[...new Set(result.avisos)].forEach((a) => console.warn("Aviso:", a));
const cont = (t) => result.pecas.reduce((a, p) => a + p.items.filter((i) => i.tipo === t).length, 0);
console.log(`${result.pecas.length} peça(s) → ${cont("texto")} textos editáveis, ${cont("bloco")} blocos de cor, ${cont("fig")} figuras. Salvo em ${out}`);
