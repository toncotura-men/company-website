"""全スライドに動きを入れる
- ページを開くと、押す前から見えている部品が上から順に自動で出る（ふわっと上がる）
- 押すと出る部品（PLAN）。帯は左から、クイズの選択肢と勘違いのカードは拡大、ほかはふわっと上がる
- ページの切り替えはフェード
台本の「▶クリック」の数と PLAN の押す回数が合っているか確かめる
"""
import sys
from lxml import etree
from pptx import Presentation
from pptx.oxml.ns import qn

SRC, OUT = sys.argv[1], sys.argv[2]
prs = Presentation(SRC)
px = lambda v: round(v / 9525)
MIS = [[(0, 170, 1280, 500)]]
ROW = lambda y0, y1: (530, y0, 1280, y1)

PLAN = {
    2: [[ROW(190, 260)], [ROW(290, 364)], [ROW(394, 468)], [ROW(498, 572)], [ROW(602, 660)]],
    3: [[(0, 190, 720, 290)], [(0, 290, 720, 440)], [(0, 440, 720, 600)], [(740, 180, 1280, 620)]],
    4: [[(80, 350, 900, 400)], [(0, 450, 900, 600)]],
    5: [[(0, 500, 1280, 660)]],
    6: [[(80 + (k % 2) * 570 - 5, 170 + (k // 2) * 150 - 5, 80 + (k % 2) * 570 + 560, 170 + (k // 2) * 150 + 140)] for k in range(6)],
    7: MIS,
    8: [[(250, 320, 700, 430), (100, 475, 440, 600), (580, 345, 1100, 360)], [(670, 180, 900, 256)],
        [(850, 385, 880, 400), (740, 475, 1000, 600)], [(980, 180, 1110, 256), (1040, 440, 1100, 460)], [(1040, 385, 1200, 600)]],
    9: [[(600, 340, 700, 410), (0, 400, 1280, 560)], [(0, 570, 1280, 640)]],
    10: [[(70, 170, 440, 470)], [(460, 170, 830, 470)], [(850, 170, 1280, 470)], [(0, 500, 1280, 660)]],
    11: [[(600, 170, 1280, 520)], [(0, 540, 1280, 660)]],
    12: MIS,
    13: [[(600, 170, 1280, 520)], [(0, 530, 1280, 660)]],
    14: [[(0, 240, 440, 600)], [(440, 240, 820, 600)], [(820, 240, 1280, 600)]],
    16: [[(300, 390, 650, 600)], [(300, 170, 650, 390)], [(650, 390, 1000, 600)], [(650, 170, 1000, 390)], [(1020, 270, 1280, 500)]],
    17: [[(0, 310, 1280, 370)]] + [[(x - 5, 380, x + 280, 625)] for x in (80, 365, 650, 935)],
    18: [[(0, 180, 440, 540)], [(440, 180, 820, 540)], [(820, 180, 1280, 540)], [(0, 550, 1280, 660)]],
    20: MIS,
    21: [[(380, 320, 900, 480)], [(0, 540, 1280, 620)]],
    22: [[(610, 160, 1280, 310)], [(610, 310, 1280, 410)], [(610, 410, 1280, 520)], [(610, 520, 1280, 620)]],
    23: MIS,
    24: [[(0, 185, 900, 330)], [(0, 335, 900, 480)], [(0, 485, 900, 640)]],
    25: [[(0, 420, 1280, 520)], [(0, 170, 440, 410)], [(440, 170, 830, 410)], [(830, 170, 1280, 410)], [(0, 540, 1280, 660)]],
    26: MIS,
    27: [[(0, 370, 1280, 640)]],
    28: [[(560, 190, 1280, 330)], [(560, 340, 1280, 490)], [(560, 500, 1280, 650)]],
    29: MIS,
    30: [[(640, 170, 1280, 590)], [(0, 595, 1090, 660)]],
    31: [[(60, 170, 640, 490)], [(640, 170, 1280, 490)], [(0, 500, 1280, 640)]],
    32: [[(130, 215, 500, 365)], [(790, 215, 1280, 365)], [(130, 475, 500, 635)], [(790, 475, 1280, 635)], [(0, 635, 1090, 666)]],
    33: [[(500, 186 + i * 60 - 4, 1280, 186 + i * 60 + 40)] for i in range(6)] + [[(0, 560, 1280, 660)]],
    34: [[(x - 5, 170, x + 280, 600)] for x in (80, 365, 650, 935)],
    35: [[(70, 220, 350, 560)], [(355, 220, 640, 560)], [(640, 220, 925, 560)], [(925, 220, 1220, 560)], [(0, 570, 1090, 640)]],
}
ZOOM_SLIDES = {3: [3], 14: [0, 1, 2]}  # スライド: 拡大で出すクリックの番号
for k, v in PLAN.items():
    if v is MIS: ZOOM_SLIDES[k] = [0]


class Ids:
    def __init__(self): self.n = 0
    def __call__(self): self.n += 1; return self.n


def el(parent, tag, **attrs):
    e = etree.SubElement(parent, qn(tag))
    for k, v in attrs.items(): e.set(k, str(v))
    return e


def cond(parent, delay):
    el(el(parent, "p:stCondLst"), "p:cond", delay=delay)


def bhvr(parent, nid, spid, dur, attr=None, additive=None):
    b = el(parent, "p:cBhvr", **({"additive": additive} if additive else {}))
    el(b, "p:cTn", id=nid(), dur=dur, fill="hold")
    el(el(b, "p:tgtEl"), "p:spTgt", spid=spid)
    if attr:
        names = el(b, "p:attrNameLst")
        for a in attr: el(names, "p:attrName").text = a
    return b


def tween(parent, nid, spid, attr, frm, to, dur):
    a = el(parent, "p:anim", calcmode="lin", valueType="num")
    bhvr(a, nid, spid, dur, [attr], "base")
    tl = el(a, "p:tavLst")
    for tm, v in (("0", frm), ("100000", to)):
        el(el(el(tl, "p:tav", tm=tm), "p:val"), "p:strVal", val=v)


def effect(lst, nid, spid, kind, node, delay):
    preset = {"rise": ("42", "0"), "wipe": ("22", "8"), "zoom": ("53", "16"), "fade": ("10", "0")}[kind]
    c = el(el(lst, "p:par"), "p:cTn", id=nid(), presetID=preset[0], presetClass="entr", presetSubtype=preset[1],
           fill="hold", grpId="0", nodeType=node)
    cond(c, delay)
    cl = el(c, "p:childTnLst")
    st = el(cl, "p:set")
    b = el(st, "p:cBhvr")
    t = el(b, "p:cTn", id=nid(), dur="1", fill="hold"); cond(t, "0")
    el(el(b, "p:tgtEl"), "p:spTgt", spid=spid)
    el(el(b, "p:attrNameLst"), "p:attrName").text = "style.visibility"
    el(el(st, "p:to"), "p:strVal", val="visible")
    if kind == "wipe":
        ae = el(cl, "p:animEffect", transition="in", filter="wipe(left)")
        b = el(ae, "p:cBhvr"); el(b, "p:cTn", id=nid(), dur="600"); el(el(b, "p:tgtEl"), "p:spTgt", spid=spid)
        return
    ae = el(cl, "p:animEffect", transition="in", filter="fade")
    b = el(ae, "p:cBhvr"); el(b, "p:cTn", id=nid(), dur="500"); el(el(b, "p:tgtEl"), "p:spTgt", spid=spid)
    if kind == "rise":
        tween(cl, nid, spid, "ppt_y", "#ppt_y+0.04", "#ppt_y", "500")
    if kind == "zoom":
        tween(cl, nid, spid, "ppt_w", "#ppt_w*0.3", "#ppt_w", "450")
        tween(cl, nid, spid, "ppt_h", "#ppt_h*0.3", "#ppt_h", "450")


def step(mlst, nid, main_id, items, auto):
    """items: [(spid, kind, delay_ms)]"""
    c1 = el(el(mlst, "p:par"), "p:cTn", id=nid(), fill="hold")
    sc = el(c1, "p:stCondLst")
    el(sc, "p:cond", delay="indefinite")
    if auto:
        cc = el(sc, "p:cond", evt="onBegin", delay="0"); el(cc, "p:tn", val=main_id)
    c2 = el(el(el(c1, "p:childTnLst"), "p:par"), "p:cTn", id=nid(), fill="hold"); cond(c2, "0")
    lst = el(c2, "p:childTnLst")
    for k, (spid, kind, delay) in enumerate(items):
        node = ("afterEffect" if auto else "clickEffect") if k == 0 else "withEffect"
        effect(lst, nid, spid, kind, node, str(delay))


def kind_of(sh, default):
    w, h = px(sh.width), px(sh.height)
    if w >= 900 and h <= 130: return "wipe"
    return default


total = 0
for no, s in enumerate(prs.slides, 1):
    shapes = [sh for sh in s.shapes
              if not (px(sh.top) < 45 and px(sh.left) > 1090) and not (px(sh.left) == 1100 and px(sh.top) == 668)]
    clicks, used = [], set()
    for regions in PLAN.get(no, []):
        g = [sh for sh in shapes if sh.shape_id not in used and px(sh.top) >= 150 and
             any(x0 <= px(sh.left) < x1 and y0 <= px(sh.top) < y1 for x0, y0, x1, y1 in regions)]
        assert g, (no, regions)
        used.update(sh.shape_id for sh in g)
        clicks.append(g)
    base = sorted([sh for sh in shapes if sh.shape_id not in used], key=lambda sh: (px(sh.top), px(sh.left)))

    nid = Ids()
    timing = etree.Element(qn("p:timing"))
    root = el(el(el(timing, "p:tnLst"), "p:par"), "p:cTn", id=nid(), dur="indefinite", restart="never", nodeType="tmRoot")
    seq = el(el(root, "p:childTnLst"), "p:seq", concurrent="1", nextAc="seek")
    main_id = nid()
    main = el(seq, "p:cTn", id=main_id, dur="indefinite", nodeType="mainSeq")
    mlst = el(main, "p:childTnLst")
    # 自動：上から順に（同じ高さの行はまとめて）0.12 秒ずつずらす
    if base:
        items, row_top, rank = [], None, -1
        for sh in base:
            if row_top is None or px(sh.top) - row_top > 24: rank += 1; row_top = px(sh.top)
            items.append((sh.shape_id, kind_of(sh, "rise"), min(rank, 10) * 120))
        step(mlst, nid, main_id, items, auto=True)
    for i, g in enumerate(clicks):
        kind = "zoom" if i in ZOOM_SLIDES.get(no, []) else None
        step(mlst, nid, main_id, [(sh.shape_id, kind or kind_of(sh, "rise"), 0) for sh in g], auto=False)
    for evt, tag in (("onPrev", "p:prevCondLst"), ("onNext", "p:nextCondLst")):
        c = el(el(seq, tag), "p:cond", evt=evt, delay="0"); el(el(c, "p:tgtEl"), "p:sldTgt")
    bld = el(timing, "p:bldLst")
    sp_ids = {int(e.get("id")) for e in s._element.iter(qn("p:cNvPr")) if e.getparent().getparent().tag == qn("p:sp")}
    for sh in base + [x for g in clicks for x in g]:
        if sh.shape_id in sp_ids: el(bld, "p:bldP", spid=sh.shape_id, grpId="0", animBg="1")

    sld = s._element
    for tag in ("p:timing", "p:transition"):
        for old in sld.findall(qn(tag)): sld.remove(old)
    tr = etree.Element(qn("p:transition"), spd="med"); etree.SubElement(tr, qn("p:fade"))
    anchor = sld.find(qn("p:extLst"))
    for e in (tr, timing):
        (anchor.addprevious(e) if anchor is not None else sld.append(e))

    n = sum(1 for l in s.notes_slide.notes_text_frame.text.split("\n") if l.startswith("▶クリック"))
    assert n == len(clicks), (no, n, len(clicks))
    total += len(clicks)

tf = prs.slides[0].notes_slide.notes_text_frame
tf.text = tf.text.replace("【このページで伝えること】", "【動きの使い方】ページを開くと部品が上から順に自動で出る。台本の「▶クリック」の所で1回押すと次の部品が出る。出し切ったら、次の1回で次のスライドへ。\n【このページで伝えること】", 1)
prs.save(OUT)
print("slides:", len(prs.slides), "clicks:", total)
