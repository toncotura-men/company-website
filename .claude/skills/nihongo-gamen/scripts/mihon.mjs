// 書体の見本を作る。12個全部の見本ページ、または「その画面の実際の文」で候補だけを並べた見本画像。
//
// 使い方（作業場所はどこでもよい）
//   node mihon.mjs --out <フォルダ>                         … 12個全部（見本の文）。index.html と mihon.png
//   node mihon.mjs --out <フォルダ> --letters G,B,A,L \
//        --text '{"midashi":"今日の／ミッション","setsumei":"…","label":"今週","suji":"3","tani":"日","button":"やった！"}' \
//        --title "PUMPS アプリ"                            … その画面の文で候補だけ
//   見出しは「／」で意味のまとまりに区切る（その途中では折れない）。suji を空にすると数字の行は出ない。
//   --accent '#e8532a' で、画面の文の見本のボタンの色をその画面の色にする。
//   --no-png で画像を作らない（HTML だけ）。
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { createRequire } from 'node:module'

const here = path.dirname(fileURLToPath(import.meta.url))
const data = JSON.parse(fs.readFileSync(path.join(here, '../references/shotai.json'), 'utf8'))
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : (process.argv[i + 1] ?? true) }
const out = path.resolve(arg('out', 'mihon-out'))
const letters = String(arg('letters', data.map(d => d.id).join(','))).toUpperCase().split(',').map(s => s.trim()).filter(Boolean)
const custom = arg('text', null) ? JSON.parse(arg('text')) : null
const title = arg('title', '')
const accent = arg('accent', '#1b1d21')
const picks = letters.map(l => data.find(d => d.id === l)).filter(Boolean)
if (!picks.length) { console.error('記号が見つかりません: ' + letters.join(',')); process.exit(1) }

const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]))
const fam = f => `'${f}'`
// 使う書体と太さだけ読み込む
const need = new Map()
for (const d of picks) for (const [f, w] of [d.head, d.body, d.num]) { if (!need.has(f)) need.set(f, new Set()); need.get(f).add(w) }
need.get('Noto Sans JP')?.add(400) ?? need.set('Noto Sans JP', new Set([400, 700]))
need.get('Noto Sans JP').add(700)
const gf = 'https://fonts.googleapis.com/css2?' + [...need].map(([f, ws]) => `family=${f.replace(/ /g, '+')}:wght@${[...ws].sort((a, b) => a - b).join(';')}`).join('&') + '&display=swap'

const card = d => {
  const t = custom ? { ...custom } : d
  const sub = custom ? '#5b5f66' : (d.sub || 'color-mix(in srgb, ' + d.ink + ' 68%, transparent)')
  const bg = custom ? '#ffffff' : d.bg, ink = custom ? '#1b1d21' : d.ink
  const btn = custom ? accent : d.btn, btnInk = custom ? '#ffffff' : d.btnInk
  const heads = String(t.midashi || '').split('／').map(s => `<span>${esc(s)}</span>`).join('')
  const isPhone = !custom && d.phone
  const suji = t.suji ? `<p class="kin">${t.label ? `<span class="lab">${esc(t.label)}</span>` : ''}${
    isPhone ? `<a class="suji tel" href="tel:${esc(String(t.suji).replace(/-/g, ''))}">${esc(t.suji)}</a>` : `<span class="suji">${esc(t.suji)}</span>`
  }${t.tani ? `<span class="tani">${esc(t.tani)}</span>` : ''}</p>` : ''
  return `<section class="kumi" id="${d.id.toLowerCase()}">
  <h2><b>${d.id}</b>${esc(d.kibun)}</h2>
  <div class="ban" style="--bg:${bg};--ink:${ink};--sub:${sub};--btn:${btn};--bink:${btnInk};--r:${d.radius}px;--hf:${fam(d.head[0])};--hw:${d.head[1]};--bf:${fam(d.body[0])};--bw:${d.body[1]};--nf:${fam(d.num[0])},${fam(d.body[0])};--nw:${d.num[1]};--hls:${d.hls};--bls:${d.bls};--blh:${d.blh};--hlh:${d.hlh || 1.4};--ns:${d.numScale || 1};--bs:${d.bsize || 16}px">
    <h3 class="mi">${heads}</h3>
    ${t.setsumei ? `<p class="se">${esc(t.setsumei)}</p>` : ''}
    ${suji}
    ${t.button ? `<span class="bt">${esc(t.button)}</span>` : ''}
  </div>
  ${custom ? `<p class="mei">見出し ${esc(d.head[0])} ${d.head[1]}／本文 ${esc(d.body[0])} ${d.body[1]}／英数字 ${esc(d.num[0])}</p>` : `<table>
    <tr><th>見出し</th><td>${esc(d.head[0])}　${d.head[1]}</td></tr>
    <tr><th>本文</th><td>${esc(d.body[0])}　${d.body[1]}</td></tr>
    <tr><th>英数字</th><td>${esc(d.num[0])}　${d.num[1]}</td></tr>
    <tr><th>合う所</th><td>${esc(d.au)}</td></tr>
    <tr><th>合わない所</th><td>${esc(d.awanai)}</td></tr>
  </table>
  <p class="nt">${esc(d.note)}</p>`}
</section>`
}

const head = custom
  ? `<h1>${title ? `<span>${esc(title)}の</span>` : ''}<span>書体の候補</span></h1><p class="lead">いまの画面の文で、候補の書体を並べました。いちばん読みやすく、この画面らしく見える物を、記号で選んでください。</p>`
  : `<h1><span>書体の</span><span>組み合わせ見本</span></h1>
<p class="lead">12個の組み合わせを、同じ形（見出し・説明・数字・ボタン）で並べました。書体は全部、無料で読み込める物（Google Fonts）です。気に入った組み合わせの記号（A〜L）を、そのまま Claude に伝えてください。</p>
<ul class="rule">
<li><b>役割は3つに分ける。</b>見出し・本文・英数字。日本語の書体は2つまで、欧文は1つ。</li>
<li><b>英数字は、欧文の書体を先に指定する。</b>料金・電話番号・日付が、急に整って見えます。</li>
<li><b>強さは、太さより、大きさの差と余白で作る。</b>極太を使うのは「強い・売る」の型の、見出し1つだけ。</li>
</ul>`

const html = `<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${custom ? '書体の候補' : '書体の組み合わせ見本'}</title>
<meta name="claude:search" content="日本語の画面に使う書体の組み合わせを、見出し・説明・数字・ボタンの同じ形で並べた見本帳。記号A〜Lの組み合わせごとに、見出し・本文・英数字の書体名と、合う業種・合わない業種、使い方の一言が付いている。フォント見本、書体見本帳。">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="${gf}">
<style>
/* VOICE 静かな見本帳。主役は書体の見本で、まわりは灰色と細い線だけ
   IDEA 印刷所の書体見本帳：同じ文を書体ごとに刷って並べる
   PICTURE 各組み合わせの見本（見出し・説明・数字・ボタン）
   COLOUR and TYPE 地は温かい白、文字は濃い墨。説明は Noto Sans JP
   LAYOUT 1列。上に記号の目次（横に動く）、見本→書体名の表→一言 */
:root{color-scheme:light;--paper:#f8f7f4;--ink:#1b1d21;--mute:#6b6e74;--line:#dedcd7}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--paper);color:var(--ink);font:400 16px/1.8 'Noto Sans JP','Hiragino Sans',sans-serif;letter-spacing:.04em;line-break:strict;overflow-wrap:anywhere;overflow-x:clip}
main{max-width:720px;margin:0 auto;padding:40px 20px 80px}
h1{font-size:clamp(26px,6vw,36px);line-height:1.35;font-weight:700;letter-spacing:.02em;margin:0 0 16px;font-feature-settings:"palt"}
h1 span,.mi span{display:inline-block}
.lead{color:var(--mute);margin:0 0 24px;text-wrap:pretty}
.rule{list-style:none;padding:0;margin:0 0 8px}
.rule li{border-left:3px solid #c4643b;padding:4px 0 4px 16px;margin:0 0 14px}
nav{position:sticky;top:0;z-index:2;background:var(--paper);border-bottom:1px solid var(--line);margin:24px -20px 0;padding:10px 20px;display:flex;gap:6px;overflow-x:auto}
nav a{flex:none;min-width:44px;height:44px;display:grid;place-items:center;border:1px solid var(--line);border-radius:6px;color:var(--ink);text-decoration:none;font-weight:700;background:#fff}
nav a:focus-visible{outline:2px solid #c4643b;outline-offset:2px}
html{scroll-padding-top:80px}
.kumi{padding-top:56px}
.kumi h2{display:flex;align-items:center;gap:14px;font-size:24px;line-height:1.4;margin:0 0 18px;letter-spacing:.04em}
.kumi h2 b{width:34px;height:34px;display:grid;place-items:center;background:#1b1d21;color:#fff;border-radius:6px;font-size:16px}
.ban{background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:10px;padding:clamp(28px,7vw,52px) clamp(22px,7vw,52px)}
.mi{font-family:var(--hf);font-weight:var(--hw);font-size:clamp(28px,7.4vw,40px);line-height:var(--hlh);letter-spacing:var(--hls);margin:0 0 20px;text-wrap:balance;font-feature-settings:"palt"}
.se{font-family:var(--bf);font-weight:var(--bw);font-size:var(--bs);line-height:var(--blh);letter-spacing:var(--bls);color:var(--sub);margin:0 0 28px;text-wrap:pretty}
.kin{display:flex;flex-wrap:wrap;align-items:baseline;column-gap:.6em;margin:0 0 28px;font-family:var(--bf)}
.lab{font-size:14px;color:var(--sub);letter-spacing:.06em;flex:0 0 100%}
.suji{font-family:var(--nf);font-weight:var(--nw);font-size:calc(clamp(40px,12vw,64px) * var(--ns));line-height:1.1;letter-spacing:-.01em;font-variant-numeric:tabular-nums;white-space:nowrap}
.tel{color:inherit;text-decoration-thickness:1px;text-underline-offset:.15em;font-size:clamp(30px,9vw,44px)}
.tani{font-size:15px;letter-spacing:.04em;white-space:nowrap}
.bt{display:inline-flex;align-items:center;min-height:52px;padding:0 32px;background:var(--btn);color:var(--bink);border-radius:var(--r);font-family:var(--bf);font-weight:700;font-size:16px;letter-spacing:.08em}
table{width:100%;border-collapse:collapse;margin:22px 0 14px;font-size:15px}
th,td{text-align:left;border-bottom:1px solid var(--line);padding:12px 0;vertical-align:top}
th{width:7.5em;font-weight:400;color:var(--mute)}
.nt{color:var(--mute);margin:0;text-wrap:pretty}
.mei{margin:12px 0 0;font-size:13px;color:var(--mute);line-height:1.7}
.kumi:has(.mei){padding-top:36px}
footer{margin-top:64px;color:var(--mute);font-size:13px;line-height:1.7}
</style></head><body><main>
${head}
${picks.length > 1 ? `<nav aria-label="記号へ移る">${picks.map(d => `<a href="#${d.id.toLowerCase()}">${d.id}</a>`).join('')}</nav>` : ''}
${picks.map(card).join('\n')}
<footer>${custom ? '見本の文は、いまの画面の文です。' : '見本の店・料金・数字は、すべて架空です。'}</footer>
</main></body></html>`

fs.mkdirSync(out, { recursive: true })
fs.writeFileSync(path.join(out, 'index.html'), html)
console.log('HTML: ' + path.join(out, 'index.html'))

if (!process.argv.includes('--no-png')) {
  const require = createRequire(import.meta.url)
  let pw
  try { pw = require('playwright') } catch { pw = require(require.resolve('playwright', { paths: [process.cwd(), '/usr/lib/node_modules', '/usr/local/lib/node_modules'] })) }
  // クラウドの作業環境はブラウザの置き場所が決まっている。手元のパソコンでは playwright の既定の場所を使う
  const exe = ['/opt/pw-browsers/chromium'].find(p => fs.existsSync(p) && fs.statSync(p).isFile())
  let browser
  try { browser = await pw.chromium.launch() } catch (e) { if (!exe) throw e; browser = await pw.chromium.launch({ executablePath: exe }) }
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 })
  await page.goto('file://' + path.join(out, 'index.html'), { waitUntil: 'networkidle' })
  await page.evaluate(() => document.fonts.ready)
  // 本当にその書体で描けているか（読み込めなかった書体を知らせる）
  const miss = await page.evaluate(fams => { const ok = new Set([...document.fonts].filter(f => f.status === 'loaded').map(f => f.family.replace(/["']/g, ''))); return fams.filter(f => !ok.has(f)) }, [...need.keys()])
  if (miss.length) console.error('読み込めなかった書体: ' + miss.join(', '))
  await page.screenshot({ path: path.join(out, 'mihon.png'), fullPage: true })
  await browser.close()
  console.log('画像: ' + path.join(out, 'mihon.png'))
}
