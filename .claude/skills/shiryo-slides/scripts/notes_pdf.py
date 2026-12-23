"""発表者メモの PDF を作る（スライドの PDF とは別のファイル。2026-11-17 安部さん指示「資料は資料で分けろ」）。
使い方: python3 notes_pdf.py notes.json deck.pdf 出力.pdf "題名"
notes.json はスライド順のメモの配列（build で使ったもの）。1枚に1ページ分。上にスライドの絵を紙の幅いっぱい、下にメモ。
文字の大きさは、紙の下まで使い切るように1ページずつ自動で決める（2026-12-23 安部さん指摘「なんなんこの隙間」。絵と文字が小さく、紙の下半分が空いていた）。
行の見た目: 「▶」で始まる行＝朱色（ここで1回押す）／「★」を含む行＝薄い朱の帯（安部さんが自分の言葉で話す所）／「【」で始まる行＝太字。
書体は Noto Sans JP（~/.fonts に 400/700/900 を入れておく）。"""
import json, base64, glob, html, os, subprocess, sys, tempfile
notes_json, deck_pdf, out_pdf, title = sys.argv[1:5]
tmp = tempfile.mkdtemp()
subprocess.run(["pdftoppm", "-r", "110", "-jpeg", deck_pdf, f"{tmp}/s"], check=True)
imgs = sorted(glob.glob(f"{tmp}/s-*.jpg")); notes = json.load(open(notes_json))
assert len(imgs) == len(notes), (len(imgs), len(notes))
CSS = """@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;font-family:'Noto Sans JP',sans-serif;font-weight:700;color:#2B2320;line-height:1.5}
section{width:210mm;height:296.5mm;padding:11mm 14mm 10mm;display:flex;flex-direction:column;page-break-after:always;overflow:hidden}section:last-child{page-break-after:auto}
h1{font-size:15pt;font-weight:900;margin:0}.how{font-size:11pt;margin:0 0 2mm}.top{display:flex;justify-content:space-between;align-items:baseline;gap:8mm}.no{font-size:24pt;line-height:1.2;font-weight:900;color:#C24631}.t{font-size:13pt;text-align:right}
img{width:182mm;display:block;margin:1mm 0 3mm;flex:none}.memo{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:space-between}
.b{border-top:1px solid #E0D1C5;padding-top:.35em}.b:first-child{border:0;padding-top:0}b{font-weight:900}.c{color:#C24631}.me{background:#FBE3DC}"""
def line(t):
    e = html.escape(t)
    if t.startswith("▶"): return f"<div><span class=c>{e}</span></div>"
    if "★" in t: return f"<div><span class=me>{e}</span></div>"
    if t.startswith("【"): return f"<div><b>{e}</b></div>"
    return f"<div>{e}</div>"
out = f"<!doctype html><meta charset=utf-8><style>{CSS}</style>"
for i, (t, p) in enumerate(zip(notes, imgs), 1):
    b = base64.b64encode(open(p, "rb").read()).decode()
    ls = t.split("\n"); tm = ls.pop(0) if ls[0].startswith("【時間】") else ""
    blocks = []   # 【 】の見出しごとに1かたまり。間に薄い線
    for x in ls:
        if x.startswith("【") or x.startswith("▶ ここで") or not blocks: blocks.append([])
        blocks[-1].append(line(x))
    head = f"<h1>発表者メモ　{html.escape(title)}</h1><div class=how>★の行＝安部さんがご自身の言葉で話す所／赤い行＝ここで1回押す</div>" if i == 1 else ""
    out += f"<section>{head}<div class=top><span class=no>{i}</span><span class=t>{html.escape(tm)}</span></div><img src='data:image/jpeg;base64,{b}'><div class=memo>" + "".join("<div class=b>" + "".join(k) + "</div>" for k in blocks) + "</div></section>"
FIT = "()=>[...document.querySelectorAll('.memo')].map(m=>{let f=17;const h=()=>[...m.children].reduce((a,c)=>a+c.offsetHeight,0);for(;f>9;f-=.25){m.style.fontSize=f+'pt';if(h()<=m.clientHeight-4)break}return [f,Math.round((m.clientHeight-h())/3.78)]})"
hp = f"{tmp}/notes.html"; open(hp, "w").write(out)
js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{hp}');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);console.log('文字の大きさpt・余りmm',JSON.stringify(await p.evaluate({FIT})));await p.pdf({{path:'{os.path.abspath(out_pdf)}',preferCSSPageSize:true,printBackground:true}});await b.close()}})()"
subprocess.run(["node", "-e", js], check=True)
print("ok", out_pdf)
