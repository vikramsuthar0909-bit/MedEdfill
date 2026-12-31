// Minify + content-hash the site's shared assets and rewrite references.
// Run from run_all.sh after the HTML builders. Sources stay in build/.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { minify as terserMinify } from '/workspace/node_modules/terser/main.js';
import CleanCSS from '/workspace/node_modules/clean-css/lib/clean.js';

const SITE = '/workspace/site';
const hash = (s) => crypto.createHash('sha256').update(s).digest('hex').slice(0, 10);

async function minifyJs(src) {
  const out = await terserMinify(src, {
    compress: { passes: 2 },
    mangle: true,
    format: { comments: false },
  });
  if (out.error) throw out.error;
  return out.code;
}

function minifyCss(src) {
  const out = new CleanCSS({ level: 2 }).minify(src);
  if (out.errors && out.errors.length) throw new Error(out.errors.join('; '));
  return out.styles;
}

// Light HTML tightening: drop comments (keep conditional/JSON-LD), collapse
// whitespace between tags. Text inside elements is left alone.
function minifyHtml(src) {
  return src
    .replace(/<!--(?!\[if)[\s\S]*?-->/g, '')
    .replace(/>\s+</g, '><')
    .replace(/[ \t]{2,}/g, ' ')
    .trim();
}

const map = {};   // original name -> hashed name

function emit(name, contents) {
  const ext = path.extname(name);
  const base = path.basename(name, ext);
  const hashed = `${base}.${hash(contents)}${ext}`;
  fs.writeFileSync(path.join(SITE, hashed), contents);
  map[name] = hashed;
  const old = path.join(SITE, name);
  if (fs.existsSync(old) && hashed !== name) fs.unlinkSync(old);
  return { name: hashed, bytes: Buffer.byteLength(contents) };
}

const report = [];

for (const f of ['style.css', 'college.css', 'liquid.css', 'ds.css']) {
  const src = fs.readFileSync(path.join(SITE, f), 'utf8');
  report.push({ file: f, before: Buffer.byteLength(src), after: emit(f, minifyCss(src)).bytes });
}

for (const f of ['script.js', 'data.js', 'motion.js', 'scroll.js']) {
  const src = fs.readFileSync(path.join(SITE, f), 'utf8');
  report.push({ file: f, before: Buffer.byteLength(src), after: emit(f, await minifyJs(src)).bytes });
}

// rewrite every HTML file (index + 148 college pages)
const htmls = [path.join(SITE, 'index.html')];
const collegeDir = path.join(SITE, 'college');
for (const f of fs.readdirSync(collegeDir)) if (f.endsWith('.html')) htmls.push(path.join(collegeDir, f));

let htmlBefore = 0, htmlAfter = 0;
for (const p of htmls) {
  let h = fs.readFileSync(p, 'utf8');
  htmlBefore += Buffer.byteLength(h);
  for (const [orig, hashed] of Object.entries(map)) {
    h = h.split(orig).join(hashed);
  }
  h = minifyHtml(h);
  htmlAfter += Buffer.byteLength(h);
  fs.writeFileSync(p, h);
}

console.log(JSON.stringify({ assets: report, html: { files: htmls.length, before: htmlBefore, after: htmlAfter } }, null, 1));
