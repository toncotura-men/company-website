"""PowerPoint の見本（2026-12-04 台湾向け提案 v7。全部太字・1項目に見出し1つ・小見出しや箱なし・線と余白・本物の地図と写真）。文字・中身は差し替えて使う。notes.json は発表者メモ。地図は同じフォルダの east_asia_map.json、写真は stadium2.jpg（Wikimedia Commons から取り込む）"""
import sys, json, math, pickle, contextlib
sys.path.insert(0, "/home/user/pumps-tracker-v2/.claude/skills/shiryo-slides/scripts")
import pptx_helpers as H
from pptx_helpers import *
from pptx.oxml.ns import qn
from lxml import etree

F = "Noto Sans JP"; FB = "Noto Sans JP Black"
H.EA = F; H.LAT = F
DARK = "2B2320"; DARK2 = "4A3A33"; WARM = "D9C7BA"; FAINT = "EFE3D8"; ACCL = "E8664D"
NOTES = json.load(open("notes.json"))
CLICKS, ZOOM = {}, {}
M = 88
TOTAL = 10

@contextlib.contextmanager
def click(s, zoom=False):
    no = H.PAGE[0]; n0 = len(s.shapes)
    yield
    CLICKS.setdefault(no, []).append(list(s.shapes)[n0:])
    if zoom: ZOOM.setdefault(no, []).append(len(CLICKS[no]) - 1)

def T(s, x, y, w, h, t, px, color=INK, weight="b", trk=0, **k):
    face = FB if weight == "k" else F
    H.EA = face
    tb = text(s, x, y, w, h, t, px, color, weight == "b", latin=face, **k)
    H.EA = F
    if trk:
        for r in tb._element.iter(qn("a:rPr")):
            r.set("spc", str(int(round(float(r.get("sz", px * 75)) / 100 * trk))))
    return tb

def K(s, x, y, w, h, t, px, color=INK, **k):
    return T(s, x, y, w, h, t, px, color, "k", trk=-1, **k)

def grad(sh, c1, c2, angle=90):
    sh.fill.gradient(); sh.fill.gradient_angle = angle
    st = sh.fill.gradient_stops
    st[0].color.rgb = rgb(c1); st[0].position = 0
    st[1].color.rgb = rgb(c2); st[1].position = 1.0
    return sh

def alpha(sh, pct, where="line"):
    """pct: 不透明度 0-100"""
    spPr = sh._element.find(qn("p:spPr"))
    base = spPr.find(qn("a:ln")) if where == "line" else spPr
    for c in base.iter(qn("a:srgbClr")):
        a = etree.SubElement(c, qn("a:alpha")); a.set("val", str(pct * 1000))
    return sh

def diamond(s, cx, cy, r, color, w=1.5, op=100, fill=None):
    sh = shape(s, MSO_SHAPE_DIAMOND, cx - r, cy - r, 2 * r, 2 * r, fill, color, w)
    if op < 100: alpha(sh, op, "line")
    return sh

from pptx.enum.shapes import MSO_SHAPE
MSO_SHAPE_DIAMOND = MSO_SHAPE.DIAMOND

def slide(i, dark_footer=False):
    s = new_slide(NOTES[i])
    for sh in list(s.shapes):  # 標準のページ番号は消して、自前のフッターを付ける
        if round(sh.left / 9525) == 1100 and round(sh.top / 9525) == 668:
            sh._element.getparent().remove(sh._element)
    return s

def footer(s, no, on_dark=False, x1=1192, x0=M):
    c = "8E7F76" if on_dark else DIM
    line(s, x0, 672, x1, 672, "5A4C46" if on_dark else LINE, 1)
    T(s, x0, 682, 500, 20, "PUMPS 野球スクール　｜　広島 野球留学", 13, c)
    T(s, x1 - 120, 682, 120, 20, f"{no} / {TOTAL}", 13, c, align="r")

def ghost(s, num, x=900, y=-6):
    """背景に大きな薄い番号を敷く"""
    K(s, x, y, 300, 150, num, 112, FAINT, align="r")

def head(s, no, label, q, x=M, w=1104, dark=False):
    lab = ACC_ON_DARK if dark else ACCD
    n = len(q) if isinstance(q, list) else 1
    rect(s, x - 24, 70, 6, 38 + (n - 1) * 42, ACC_ON_DARK if dark else ACC, r=0)  # 見出しの強調の縦線
    K(s, x, 64, w, 50, q, 30, ONDARK if dark else INK)

# ── 1 表紙
s = slide(0)
rect(s, 760, 0, 520, 720, ACCD, r=0)
# 本物の地図（Natural Earth 1:50m の海岸線。world-atlas 2.0.2）
def clip(P, x0, y0, x1, y1):
    for edge in range(4):
        def inside(p):
            return (p[0] >= x0, p[0] <= x1, p[1] >= y0, p[1] <= y1)[edge]
        def cut(p, q):
            if edge < 2:
                xv = (x0, x1)[edge]; t = (xv - p[0]) / (q[0] - p[0]); return (xv, p[1] + t * (q[1] - p[1]))
            yv = (y0, y1)[edge - 2]; t = (yv - p[1]) / (q[1] - p[1]); return (p[0] + t * (q[0] - p[0]), yv)
        out = []
        for k in range(len(P)):
            cur, prev = P[k], P[k - 1]
            if inside(cur):
                if not inside(prev): out.append(cut(prev, cur))
                out.append(cur)
            elif inside(prev): out.append(cut(prev, cur))
        P = out
        if not P: return P
    return P
def area(P): return abs(sum(P[k - 1][0] * P[k][1] - P[k][0] * P[k - 1][1] for k in range(len(P)))) / 2
MK = 33.4
def proj(lon, lat): return 760 + (lon - 117.5) * MK * math.cos(math.radians(30)), (40.5 - lat) * MK
for f in json.load(open(__import__("os").path.join(__import__("os").path.dirname(__file__), "east_asia_map.json"))):
    P = clip([proj(*c) for c in f["r"]], 760, 0, 1280, 720)
    if len(P) < 3 or area(P) < 6: continue
    sh = poly(s, P, None, fill=SURF, closed=True)
    alpha(sh, 42 if f["n"] in ("Japan", "Taiwan") else 14, "fill")
(x0, y0), (x1, y1) = proj(121.56, 25.03), proj(132.46, 34.39)   # 台北・広島
cx, cy = (x0 + x1) / 2 + 60, (y0 + y1) / 2 + 60
pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1) for t in [k / 40 for k in range(41)]]
pts = [q for q in pts if math.hypot(q[0] - x1, q[1] - y1) > 22 and math.hypot(q[0] - x0, q[1] - y0) > 10]
poly(s, pts, SURF, 2.5, dash="dash", head=True)
circle(s, x0, y0, 8, SURF)
circle(s, x1, y1, 13, "B8402F", SURF, 4); circle(s, x1, y1, 4.5, SURF)
T(s, x0 + 18, y0 - 6, 120, 28, "台湾", 20, SURF)
T(s, x1 - 150, y1 - 50, 140, 28, "広島", 20, SURF, align="r")
K(s, M, 196, 640, 170, ["広島で、", "野球を学ぶ。"], 64, INK, ls=1.18)
T(s, M, 404, 640, 34, "台湾の小学生・中学生の野球留学のご提案", 22, INK)
line(s, M, 560, M + 600, 560, LINE, 1)
T(s, M, 580, 640, 30, "PUMPS 野球スクール　安部 友裕　2026年12月", 18, SUB)

PHOTO_CREDIT = "写真：HKT3012 ／ CC BY-SA 4.0（Wikimedia Commons）"

def rows_line(s, x0, x1, y): line(s, x0, y, x1, y, LINE, 1)

# ── 2 誰が預かるのか
s = slide(1)
rect(s, 0, 0, 480, 720, DARK, r=0)
K(s, M, 226, 360, 70, "安部 友裕", 52, ONDARK)
line(s, M, 314, 480 - M, 314, DARK2, 1)
line(s, M, 440, 480 - M, 440, DARK2, 1)
T(s, M, 332, 380, 32, "元 広島東洋カープ 内野手", 22, ONDARK)
T(s, M, 372, 380, 32, "PUMPS 野球スクール 代表", 22, ONDARK)
T(s, M, 476, 360, 100, ["「広島から、台湾の", "子どもたちの力になりたい。」"], 22, ONDARK, ls=1.6)
rect(s, 536, 70, 6, 38, ACC, r=0)
K(s, 560, 64, 640, 50, "子どもたちは、元プロの安部が預かります。", 30, INK)
rows = [("指導", "安部が直接指導します", "留学生の毎日の練習も、直接見ます"),
        ("スクール", "PUMPS 野球スクール", "広島の小学生・中学生と一緒に練習します"),
        ("大学", "広島工業大学と包括連携協定", "動作解析の仕組みを一緒に開発しています")]
for i, (lab, main, sub) in enumerate(rows):
    y = 160 + i * 156
    with click(s):
        rows_line(s, 560, 1192, y)
        T(s, 560, y, 50, 156, f"{i + 1}", 28, ACCD, anchor="m")
        T(s, 612, y, 580, 156, main, 30, INK, anchor="m")
footer(s, 2, x0=560)

# ── 3 何を持ち帰るのか
s = slide(2)
head(s, "", "広島で得られるもの", "広島で得られるものは、5つあります。")
cols = [("元プロの指導", "安部が直接教える"), ("成長を数字で確認", "動作解析で、来た日と帰る日を比べる"),
        ("日本の野球文化", "礼儀・道具の手入れ・グラウンド整備"), ("日本のチームと交流", "一緒に練習し、試合をする"),
        ("カープの試合観戦", "マツダスタジアムで")]
for i, (h, sub) in enumerate(cols):
    y = 148 + i * 64
    with click(s):
        rows_line(s, M, M + 1104, y)
        T(s, M, y, 40, 64, f"{i + 1}", 22, ACCD, anchor="m")
        T(s, M + 52, y, 900, 64, h, 28, INK, anchor="m")
with click(s):
    rows_line(s, M, M + 1104, 484)
    K(s, M, 516, 1104, 60, [[("その先は、", {}), ("日本の高校への進学まで支えます。", {"color": ACCD})]], 40, INK)
footer(s, 3)

# ── 4 指導
s = slide(3)
head(s, "1", "元プロの指導", "元プロ野球選手が、毎日直接指導します。")
K(s, M, 186, 540, 120, ["プロで学んだ技術と考え方を、", "子どもたちに教えます。"], 36, INK, ls=1.45)
for i, (lab, sub) in enumerate([("打撃", "打つ"), ("投球", "投げる"), ("走塁", "走る"), ("測定", "力と速さを測る")]):
    x = 672 + (i % 2) * 272; y = 176 + (i // 2) * 144
    with click(s):
        line(s, x, y, x + 248, y, LINE, 1)
        T(s, x, y, 248, 144, lab, 40, INK, anchor="m")
with click(s):
    rows_line(s, M, M + 1104, 500)
    K(s, M, 540, 1104, 64, [[("留学生も、日本の子どもたちと", {}), ("同じ練習に参加します。", {"color": ACCD})]], 40, INK)
footer(s, 4)

# ── 5 動作解析
s = slide(4)
head(s, "2", "成長を数字で", "成長を、数字で確認できます。")
T(s, M, 124, 1104, 32, [[("広島工業大学", {"color": ACCD}), ("と包括連携協定を結び、動作解析の仕組みを共同で開発しています", {})]], 21, INK)
steps = [["体の動きを", "読み取る"], ["動きを", "数字にする"], ["来た日と帰る日を", "比べる"]]
for i, t in enumerate(steps):
    x = M + i * 378
    with click(s):
        T(s, x, 214, 40, 28, f"{i + 1}", 20, ACCD)
        line(s, x + 34, 228, x + 348, 228, ACC if i == 2 else LINE, 2 if i == 2 else 1)
        T(s, x, 250, 340, 80, t, 25, ACCD if i == 2 else INK, ls=1.35)
with click(s):
    rows_line(s, M, M + 1104, 364)
    K(s, M, 410, 560, 120, ["成長の結果を、", "保護者の方にお渡しします。"], 36, INK, ls=1.4)
    gx = 680
    for j, (lab, w, c) in enumerate([("来た日", 200, "D9C7BA"), ("帰る日", 420, ACCD)]):
        yy = 420 + j * 84
        T(s, gx, yy, 90, 44, lab, 20, INK, anchor="m")
        rect(s, gx + 96, yy + 4, w, 36, c, r=4)
    T(s, gx + 96 + 420 - 120, 556, 120, 30, "成長", 19, ACCD, align="r")
footer(s, 5)

# ── 6 文化と交流
s = slide(5)
head(s, "3・4", "日本の野球文化と交流", "日本の野球文化は、毎日のグラウンドで身につきます。")
colsd = [("グラウンドの中で", ["あいさつ・礼儀", "道具の手入れ", "グラウンド整備"]),
         ("日本のチームと", ["一緒に練習する", "試合をする", "同じ年代の友だちができる"])]
for i, (h, items) in enumerate(colsd):
    x = M + i * 572
    with click(s):
        T(s, x, 168, 520, 40, h, 26, ACCD)
        for k, it in enumerate(items):
            y = 220 + k * 68
            line(s, x, y, x + 532, y, LINE, 1)
            circle(s, x + 6, y + 34, 4, ACC)
            T(s, x + 26, y, 500, 68, it, 24, INK, anchor="m")
        line(s, x, 424, x + 532, 424, LINE, 1)
with click(s):
    K(s, M, 500, 1104, 64, [[("技術だけでなく、", {}), ("野球に取り組む姿勢", {"color": ACCD}), ("も身につけます。", {})]], 40, INK)
footer(s, 6)

# ── 7 カープ観戦（本物の写真）
s = slide(6)
s.shapes.add_picture("stadium2.jpg", E(660), E(0), E(620), E(620))
T(s, 660, 634, 620, 26, "MAZDA Zoom-Zoom スタジアム広島", 15, INK)
T(s, 660, 662, 620, 20, PHOTO_CREDIT, 11, DIM, "r")
head(s, "5", "カープの試合観戦", ["プロ野球の球場の熱気を、", "肌で感じてもらいます。"], w=540)
rows_line(s, M, M + 540, 196)
K(s, M, 222, 540, 56, "広島東洋カープ", 38, INK)
T(s, M, 282, 540, 32, "マツダスタジアムで公式戦を観戦します", 22, ACCD)
with click(s):
    rows_line(s, M, M + 540, 380)
    K(s, M, 424, 540, 110, ["観戦は、", "プログラムに含めます。"], 32, INK, ls=1.45)
footer(s, 7, x1=600)

# ── 8 高校へつなぐ
s = slide(7)
head(s, "6", "その先の進路", "留学で終わらせず、日本の高校への進学まで支えます。")
T(s, M, 124, 1104, 32, "一人ひとりの実力と希望に合う高校を、安部が紹介します", 21, ACCD)
line(s, M, 236, M + 1104, 236, LINE, 2)
st = [["広島で", "練習する"], ["実力を見極め、", "進路の希望を聞く"], ["高校の練習に", "参加する"], ["日本の高校に", "進学"]]
for i, t in enumerate(st):
    x = M + i * 290
    with click(s):
        circle(s, x + 9, 236, 9, ACCD if i == 3 else SURF, None if i == 3 else INK, 2)
        T(s, x, 266, 270, 90, t, 27, ACCD if i == 3 else INK, ls=1.35)
with click(s):
    rows_line(s, M, M + 1104, 440)
    K(s, M, 480, 1104, 64, [[("高校との窓口は、", {}), ("安部が責任を持って", {"color": ACCD}), ("務めます。", {})]], 38, INK)
footer(s, 8)

# ── 9 段階
s = slide(8)
head(s, "7", "段階の道すじ", "まずは、数人のお試し留学から始めます。")
T(s, M, 124, 1104, 32, "結果を見ていただきながら、段階的に広げます", 21, SUB)
rows_line(s, M, M + 1104, 184)
stp = [("お試し", "数人で、短期"), ("短期留学", "人数を増やし、毎年"), ("中期留学", "数か月、広島で暮らして練習"), ("長期留学", "日本の高校へ進学")]
PTS = [(M + 8 + i * 284, 470 - i * 70) for i in range(4)]
poly(s, PTS + [(1192, 232)], ACC, 2.5, head=True)
for i, (h, sub) in enumerate(stp):
    px, py = PTS[i]
    with click(s):
        circle(s, px, py, 10, ACCD if i == 0 else SURF, None if i == 0 else ACCD, 2.5)
        K(s, px - 8, py + 28, 260, 46, h, 32, ACCD if i == 0 else INK)
        T(s, px - 8, py + 80, 260, 30, sub, 20, SUB)
        if i == 0: T(s, px - 8, py + 116, 260, 30, "ここから始めます", 20, ACCD)
footer(s, 9)

# ── 10 まず数人から
s = slide(9)
rect(s, 740, 0, 540, 720, ACCD, r=0)
head(s, "8", "今日のお願い", "台湾と広島の両方に、利点があります。", w=600)
syn = [("台湾の選手", "進路の選択肢が広がる"),
       ("台湾の野球界", "日本の野球界とのつながりができる"),
       ("広島の子どもたち", "台湾の選手との交流で、視野が広がる")]
for i, (h, b) in enumerate(syn):
    y = 200 + i * 148
    with click(s):
        rows_line(s, M, 680, y)
        T(s, M, y + 26, 560, 42, h, 30, ACCD)
        T(s, M, y + 78, 592, 36, b, 24, INK)
with click(s, zoom=True):
    K(s, 800, 250, 460, 220, ["お試しに来る", "選手を、数人", "ご紹介ください。"], 46, SURF, ls=1.4)
footer(s, 10, x1=680)

for sl in prs.slides:
    for sh in sl.shapes:
        sp = sh._element.find(qn("p:spPr"))
        if sp is not None and sp.find(qn("a:effectLst")) is None:
            sp.append(etree.Element(qn("a:effectLst")))
        for er in sh._element.iter(qn("a:effectRef")): er.set("idx", "0")
check_notes(prs)
prs.save("base.pptx")
pickle.dump({k: [[sh.shape_id for sh in g] for g in v] for k, v in CLICKS.items()}, open("clicks.pkl", "wb"))
pickle.dump(ZOOM, open("zoom.pkl", "wb"))
print("ok", len(prs.slides))
