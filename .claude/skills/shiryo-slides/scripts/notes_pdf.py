"""発表者メモの PDF を作る（スライドの PDF とは別のファイル。2026-11-17 安部さん指示「資料は資料で分けろ」）。
使い方: python3 notes_pdf.py notes.json deck.pdf 出力.pdf "題名"
notes.json はスライド順のメモの配列（build で使ったもの）。各ページの左上にスライドの縮小画像、下にメモ。
行の見た目: 「▶」で始まる行＝朱色（ここで1回押す）／「★」を含む行＝薄い朱の帯（安部さんが自分の言葉で話す所）／「【」で始まる行＝太字。
書体は Noto Sans JP（~/.fonts に 400/700/900 を入れておく）。"""
import json, base64, glob, html, os, subprocess, sys, tempfile
notes_json, deck_pdf, out_pdf, title = sys.argv[1:5]
tmp = tempfile.mkdtemp()
subprocess.run(["pdftoppm", "-r", "60", "-png", deck_pdf, f"{tmp}/s"], check=True)
imgs = sorted(glob.glob(f"{tmp}/s-*.png")); notes = json.load(open(notes_json))
assert len(imgs) == len(notes), (len(imgs), len(notes))
CSS = """@page{size:A4;margin:14mm}body{font-family:'Noto Sans JP',sans-serif;color:#2B2320;font-size:10.5pt;line-height:1.65}
h1{font-size:15pt;font-weight:900;margin:0 0 3mm}section{page-break-after:always}section:last-child{page-break-after:auto}
.top{display:flex;gap:6mm;align-items:flex-start;margin-bottom:3mm}.no{font-size:26pt;font-weight:900;color:#C24631}img{width:110mm}
.c{color:#C24631;font-weight:700}.me{background:#FBE3DC;font-weight:700}div{margin:1px 0}"""
def line(t):
    e = html.escape(t)
    if t.startswith("▶"): return f"<div><span class=c>{e}</span></div>"
    if "★" in t: return f"<div><span class=me>{e}</span></div>"
    if t.startswith("【"): return f"<div><b>{e}</b></div>"
    return f"<div>{e}</div>"
out = f"<!doctype html><meta charset=utf-8><style>{CSS}</style><h1>発表者メモ　{html.escape(title)}</h1><div>★の行＝安部さんがご自身の言葉で話す所／赤い行＝ここで1回押す</div>"
for i, (t, p) in enumerate(zip(notes, imgs), 1):
    b = base64.b64encode(open(p, "rb").read()).decode()
    out += f"<section><div class=top><span class=no>{i}</span><img src='data:image/png;base64,{b}'></div>" + "".join(line(x) for x in t.split("\n")) + "</section>"
hp = f"{tmp}/notes.html"; open(hp, "w").write(out)
js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{hp}');await p.waitForTimeout(800);await p.pdf({{path:'{os.path.abspath(out_pdf)}',format:'A4',printBackground:true}});await b.close()}})()"
subprocess.run(["node", "-e", js], check=True)
print("ok", out_pdf)
