"""27本目「佐藤輝明の191億円」全編（ニュースの回、約15分）。

台本は script/ep27_narration.txt をそのまま読み込む（文の食い違いが起きないように）。事実と出典は script/ep27_research.md。
編集のきまりは従来の形（箱の字幕、標準の声、左上ラベルなし）。見やすさのきまり（25本目から）：数字カード 120px 以上、図の字 40px 以上。
見た目（収益化を守るきまり 1）：生成りの帳簿の紙に、上の帯の左が黄色（甲子園）・右が紺（シカゴ）。
主な図は、左右2列の帳簿（阪神／カブス）、年ごとの柱、3段の計算式。球団のロゴ・マークは使わない。
"""
import re
from functools import partial as P
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import charts as C
import look as L
import news as N
import ep05
from ep04 import _arrange
from ep05 import W, G, has
from ep06 import check_unique
from film import E, S
import film

film.style(vignette=0.22)  # 明るい紙なので、四すみを暗くしすぎない

ROOT = Path(__file__).resolve().parent.parent
TXT = (ROOT / "script" / "ep27_narration.txt").read_text(encoding="utf-8")

INK = (30, 34, 44)
SUB = (104, 108, 118)
LINE = (210, 214, 222)
PAPERC = (246, 241, 228)
YEL = (238, 182, 0)       # 甲子園の黄（塗り）
YELD = (150, 104, 0)      # 黄の字（紙の上で読める濃さ）
NAVY = (18, 44, 98)       # シカゴの紺
RED = (196, 40, 40)       # 強調の数字
GRN = (34, 120, 70)


def F(size, name="NotoSansJP-Black.ttf"):
    return L.font(name, size)


def FB(size):
    return L.font("NotoSansJP-Bold.ttf", size)


def tw(d, s, f):
    return d.textlength(s, font=f)


def fitf(d, s, size, maxw, bold=False):
    """幅 maxw に収まるまで字を小さくする（下は size の 60% まで）"""
    k = size
    while k > size * 0.6:
        f = FB(k) if bold else F(k)
        if tw(d, s, f) <= maxw:
            return f
        k -= 2
    return FB(k) if bold else F(k)


# ---- 背景：帳簿の紙 ------------------------------------------------------------------------
def board(seed=0):
    pw, ph = round(N.W * 1.18), round(N.H * 1.18)
    rng = np.random.default_rng(seed)
    g = rng.random((9, 16)).astype(np.float32)
    m = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((pw, ph), Image.BICUBIC), np.float32) / 255
    base = np.array(PAPERC, np.float32)
    rgb = np.stack([base[0] - 8 + m * 10, base[1] - 8 + m * 10, base[2] - 8 + m * 10], -1)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for y in range(140, ph, 66):          # 帳簿の青い罫線
        d.line((0, y, pw, y), fill=(206, 218, 234), width=2)
    for x in (190, 200):                  # 左の赤い二重線
        d.line((x, 0, x, ph), fill=(228, 170, 170), width=2)
    band = 34                              # 上の帯：左が黄、右が紺
    d.rectangle((0, 0, pw // 2, band), fill=YEL)
    d.rectangle((pw // 2, 0, pw, band), fill=NAVY)
    return N._grain(im, 4, seed)


_SEED = [2700]


def BG(*items):
    _SEED[0] += 1
    base = P(board, _SEED[0])
    return G(*items, base=base) if items else base


def PH(name, focus=(0.5, 0.4)):
    """写真の背景（取れていなければ紙）"""
    if not has(name):
        return BG()
    _SEED[0] += 1
    return P(N.archive, name, focus, (1.0, 0.98, 0.95), 0.66, _SEED[0], 0.9)


def ink(s, size, color=INK):
    return L.text(s, "ZenKakuGothicNew-Black.ttf", size, color, 0, (0, 0, 0), False)


def T(s, size, i, color=INK, y=440, until="same", **k):
    """紙の上にじかに書く大きな字"""
    return E(P(ink, s, size, color), 960, y, at=i, until=i if until == "same" else until,
             anim=k.pop("anim", "rise"), sfx=k.pop("sfx", None), **k)


def pill(s, color, fg=(255, 255, 255), size=60, padx=40, pady=16):
    f = F(size)
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    w = int(tw(d0, s, f)) + padx * 2
    h = size + pady * 2 + 8
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=color + (255,))
    d.text((w / 2, h / 2), s, font=f, fill=fg, anchor="mm")
    return im


def sheet(w, h, r=26, head=None):
    """白いカード（影つき）。head=(色) なら上に色の帯"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((10, 14, w - 4, h - 2), radius=r, fill=(0, 0, 0, 60))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 14, h - 16), radius=r, fill=(255, 255, 255, 255), outline=LINE, width=2)
    if head:
        d.rounded_rectangle((0, 0, w - 14, 30), radius=r, fill=head)
        d.rectangle((0, 16, w - 14, 30), fill=head)
    return im


# ---- 部品 ----------------------------------------------------------------------------------
def big(top, bottom, col=None, w=1560, h=560, head=None):
    """数字のカード：上に説明（60px）、下に数字（最大 170px）"""
    im = sheet(w, h, head=head)
    d = ImageDraw.Draw(im)
    cx = (w - 14) / 2
    d.text((cx, 140), top, font=fitf(d, top, 66, w - 140, True), fill=SUB, anchor="mm")
    d.text((cx, 350), bottom, font=fitf(d, bottom, 200, w - 120), fill=col or INK, anchor="mm")
    return im


def BIG(top, bottom, col=None, head=None, y=450):
    return BG((P(big, top, bottom, col, 1560, 560, head), 960, y, 1560, 560))


def lst(items, title=None, w=1640, size=68, head=NAVY):
    """箇条書きのカード。items = [(字, 色)]"""
    top = 70 if title else 30
    h = top + 110 + len(items) * (size + 52)
    im = sheet(w, h, head=head)
    d = ImageDraw.Draw(im)
    y = 60
    if title:
        d.text((70, y + 10), title, font=FB(48), fill=SUB, anchor="lm")
        y += 70
    for s, c in items:
        y += (size + 52) / 2 + 6
        d.ellipse((70, y - 14, 98, y + 14), fill=c)
        d.text((130, y), s, font=fitf(d, s, size, w - 220), fill=c if c != SUB else INK, anchor="lm")
        y += (size + 52) / 2 - 6
    return im


def LST(items, title=None, head=NAVY, y=460):
    return BG((P(lst, items, title, 1640, 68, head), 960, y, 1640, 760))


def pillars(rows, upto=None, hi=None, title=None, foot=None, w=1760, h=760, col=YEL):
    """年ごとの柱。rows = [(年, 値, 値の字, 下の小さな字)]"""
    im = sheet(w, h)
    d = ImageDraw.Draw(im)
    if title:
        d.text((60, 70), title, font=FB(50), fill=INK, anchor="lm")
    n = len(rows)
    upto = n - 1 if upto is None else upto
    vmax = max(r[1] for r in rows)
    x0, x1 = 90, w - 100
    base = h - (150 if any(r[3] for r in rows) else 110)
    top = 200
    bw = min(200, (x1 - x0) / n * 0.62)
    for k, (yr, v, vs, sub) in enumerate(rows):
        cx = x0 + (x1 - x0) * (k + 0.5) / n
        d.text((cx, base + 46), yr, font=F(46), fill=INK if k <= upto else (200, 200, 204), anchor="mm")
        if sub and k <= upto:
            d.text((cx, base + 100), sub, font=FB(40), fill=SUB, anchor="mm")
        if k > upto:
            continue
        bh = max(8, (base - top) * v / vmax)
        c = RED if hi is not None and k == hi else col
        d.rounded_rectangle((cx - bw / 2, base - bh, cx + bw / 2, base), radius=10, fill=c)
        d.text((cx, base - bh - 40), vs, font=fitf(d, vs, 52, (x1 - x0) / n - 10), fill=RED if hi == k else INK, anchor="mm")
    d.line((x0 - 20, base, x1 + 20, base), fill=INK, width=4)
    if foot:
        d.text((w - 80, 70), foot, font=F(56), fill=RED, anchor="rm")
    return im


def PIL_(rows, upto=None, hi=None, title=None, foot=None, col=YEL):
    return BG((P(pillars, rows, upto, hi, title, foot, 1760, 760, col), 960, 420, 1760, 760))


def hbars(rows, upto=None, hi=None, title=None, w=1700, h=None):
    """横棒。rows = [(名前, 値, 値の字, 色)]"""
    n = len(rows)
    few = n <= 3
    rh = 150 if few else 118
    fn, fv = (62, 66) if few else (52, 56)
    h = h or (150 if title else 70) + n * rh + 40
    im = sheet(w, h)
    d = ImageDraw.Draw(im)
    y = 50
    if title:
        d.text((60, y + 30), title, font=FB(50), fill=INK, anchor="lm")
        y += 100
    upto = n - 1 if upto is None else upto
    vmax = max(r[1] for r in rows)
    lw = max(tw(d, r[0], F(fn)) for r in rows) + 90
    vw = max(tw(d, r[2], F(fv)) for r in rows)
    bx0, bx1 = lw, w - vw - 80
    for k, (name, v, vs, c) in enumerate(rows):
        cy = y + rh / 2
        on = k <= upto
        d.text((lw - 30, cy), name, font=F(fn), fill=(INK if on else (205, 205, 210)), anchor="rm")
        if on:
            bl = max(10, (bx1 - bx0) * v / vmax)
            col = RED if hi is not None and k == hi else c
            d.rounded_rectangle((bx0, cy - (44 if few else 34), bx0 + bl, cy + (44 if few else 34)), radius=10, fill=col)
            d.text((bx0 + bl + 24, cy), vs, font=F(fv), fill=RED if hi == k else INK, anchor="lm")
        y += rh
    return im


def HB(rows, upto=None, hi=None, title=None, y=460):
    return BG((P(hbars, rows, upto, hi, title), 960, y, 1700, 780))


def ledger(left, right, lfoot=None, rfoot=None, ltitle="阪神の帳簿", rtitle="カブスの帳簿", w=1780, h=840, note=None):
    """左右2列の帳簿。left/right = [(項目, 額, 色)]"""
    im = sheet(w, h)
    d = ImageDraw.Draw(im)
    cw = (w - 14 - 60) / 2
    for side, (title, rows, foot, hc) in enumerate(((ltitle, left, lfoot, YEL), (rtitle, right, rfoot, NAVY))):
        x0 = 30 + side * (cw + 0)
        if title is None:
            continue
        d.rounded_rectangle((x0 + 10, 24, x0 + cw - 10, 124), radius=16, fill=hc)
        d.text((x0 + cw / 2, 74), title, font=F(58), fill=(30, 30, 30) if hc == YEL else (255, 255, 255), anchor="mm")
        y = 190
        for s, amt, c in rows:
            # 2段：上に項目、下に額（右寄せ・大きく）
            d.text((x0 + 36, y), s, font=fitf(d, s, 54, cw - 80, True), fill=SUB, anchor="lm")
            if amt:
                d.text((x0 + cw - 36, y + 74), amt, font=fitf(d, amt, 72, cw - 80), fill=c or INK, anchor="rm")
            d.line((x0 + 20, y + 124, x0 + cw - 20, y + 124), fill=(214, 224, 238), width=2)
            y += 162
        if foot:
            d.line((x0 + 20, h - 150, x0 + cw - 20, h - 150), fill=INK, width=4)
            d.text((x0 + 30, h - 92), foot[0], font=FB(52), fill=INK, anchor="lm")
            d.text((x0 + cw - 30, h - 92), foot[1], font=fitf(d, foot[1], 72, cw * 0.62), fill=foot[2] if len(foot) > 2 else RED, anchor="rm")
    if left is not None and right is not None and ltitle and rtitle:
        d.line((w / 2 - 7, 40, w / 2 - 7, h - 60), fill=LINE, width=3)
    return im


def LED(left, right, lfoot=None, rfoot=None, ltitle="阪神の帳簿", rtitle="カブスの帳簿"):
    return BG((P(ledger, left, right, lfoot, rfoot, ltitle, rtitle), 960, 450, 1780, 840))


def calc(lines, result=None, title="譲渡金の計算", w=1700):
    rows = len(lines)
    h = 140 + rows * 110 + (190 if result else 30)
    im = sheet(w, h, head=YEL)
    d = ImageDraw.Draw(im)
    d.text((60, 90), title, font=FB(48), fill=SUB, anchor="lm")
    y = 190
    for a, b, c in lines:
        d.text((70, y), a, font=fitf(d, a, 56, w * 0.62, True), fill=INK, anchor="lm")
        if b:
            d.text((w - 80, y), b, font=F(60), fill=c or INK, anchor="rm")
        y += 110
    if result:
        d.line((60, y - 40, w - 70, y - 40), fill=INK, width=4)
        d.text((w - 80, y + 50), result, font=fitf(d, result, 120, w - 160), fill=RED, anchor="rm")
    return im


def CALC(lines, result=None, title="譲渡金の計算"):
    return BG((P(calc, lines, result, title), 960, 420, 1700, 800))


def quote(src, s, w=1640, h=560):
    im = sheet(w, h, head=NAVY)
    d = ImageDraw.Draw(im)
    d.text((70, 100), src, font=FB(46), fill=SUB, anchor="lm")
    f = F(64)
    lines, cur = [], ""
    for ch in s:
        if tw(d, cur + ch, f) > w - 200:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    lines.append(cur)
    y = 220
    for ln in lines:
        d.text((90, y), ln, font=f, fill=INK, anchor="lm")
        y += 96
    return im


def QUOTE(src, s):
    return BG((P(quote, src, s), 960, 420, 1640, 560))


def table(header, rows, colw, hi=None, w=None, size=64):
    w = w or sum(colw) + 60
    rh = 130
    h = 60 + rh * (len(rows) + 1) + 30
    im = sheet(w, h)
    d = ImageDraw.Draw(im)
    y = 40
    x = 30
    for k, s in enumerate(header):
        d.text((x + colw[k] / 2, y + rh / 2), s, font=FB(50), fill=SUB, anchor="mm")
        x += colw[k]
    y += rh
    for r, row in enumerate(rows):
        if hi is not None and r == hi:
            d.rounded_rectangle((20, y + 6, w - 34, y + rh - 6), radius=14, fill=(255, 240, 200))
        x = 30
        for k, s in enumerate(row):
            col = RED if (hi == r and k > 0) else INK
            d.text((x + colw[k] / 2, y + rh / 2), s, font=fitf(d, s, size, colw[k] - 20), fill=col, anchor="mm")
            x += colw[k]
        d.line((30, y + rh, w - 44, y + rh), fill=LINE, width=2)
        y += rh
    return im


def TAB(header, rows, colw, hi=None):
    w = sum(colw) + 60
    return BG((P(table, header, rows, colw, hi), 960, 460, w, 780))


def two(lt, lb, rt, rb, w=1760, h=520):
    """左右2つの答え（鈴木のように→安い／吉田のように→重い）"""
    im = sheet(w, h)
    d = ImageDraw.Draw(im)
    cw = (w - 14) / 2
    for k, (t, b, c) in enumerate(((lt, lb, GRN), (rt, rb, RED))):
        cx = cw * (k + 0.5)
        d.text((cx, 150), t, font=fitf(d, t, 64, cw - 80, True), fill=INK, anchor="mm")
        d.text((cx, 330), b, font=fitf(d, b, 160, cw - 80), fill=c, anchor="mm")
    d.line((cw, 60, cw, h - 70), fill=LINE, width=3)
    return im


def TWO(lt, lb, rt, rb):
    return BG((P(two, lt, lb, rt, rb), 960, 420, 1760, 520))


# ---- 数字（年俸は推定。ドルは1ドル約159円） ------------------------------------------------------
HANSHIN = [("2021", 1600, "1600万", "24本"), ("2022", 4200, "4200万", "20本"), ("2023", 8500, "8500万", "24本"),
           ("2024", 15000, "1億5000万", "16本"), ("2025", 15000, "1億5000万", "40本"), ("2026", 45000, "4億5000万", "39本")]
CUBS = [("2027", 800, "800万", "約13億円"), ("2028", 1800, "1800万", "約29億円"), ("2029", 2300, "2300万", "約37億円"),
        ("2030", 2300, "2300万", "約37億円"), ("2031", 2400, "2400万", "約38億円"), ("2032", 2400, "2400万", "約38億円")]
PAYROLL = [("ソフトバンク", 49.6, "49億6000万円", (120, 124, 134)), ("阪神", 47.5, "47億5000万円", YEL),
           ("巨人", 38.5, "38億5000万円", (120, 124, 134)), ("オリックス", 31.4, "31億4000万円", (120, 124, 134)),
           ("佐藤 ひとり", 31.9, "約31億9000万円", NAVY)]
SUZUKI = [("2022", 14, "14本", ""), ("2023", 20, "20本", ""), ("2024", 21, "21本", ""), ("2025", 32, "32本", ""), ("2026", 26, "26本", "")]
YOSHIDA = [("2023", 15, "15本", "140試合"), ("2024", 10, "10本", "108試合"), ("2025", 4, "4本", "55試合"), ("2026", 5, "5本", "87試合")]
FEES = [("ダルビッシュ 2011", 5170, "約5170万ドル", (120, 124, 134)), ("田中 2013", 2000, "2000万ドル", (120, 124, 134)),
        ("大谷 2017", 2000, "2000万ドル", (120, 124, 134)), ("吉田 2022", 1537.5, "1537万5000ドル", (120, 124, 134)),
        ("佐藤 2026", 1987.5, "1987万5000ドル", YEL)]
FA = [("中川（オリックス）", "4年 10億円", INK), ("小島（ロッテ）", "4年 10億円規模", INK), ("上林（中日）", "3年 4億円前後", INK)]

# ---- 台本を読む --------------------------------------------------------------------------------
def parse():
    secs, cur = {}, None
    for raw in TXT.split("\n"):
        s = raw.strip()
        m = re.match(r"^【(.+)】$", s)
        if m:
            cur = m.group(1)
            secs[cur] = []
            continue
        if cur is None or not s or s.startswith("（"):
            continue
        secs[cur].append(s)
    return secs


SEC = parse()


def scene(lines, plan, els=(), notes=(), hold=0.4, move="in"):
    """plan = {文の頭の言葉: 背景}。words = [(文の頭の言葉, E を作る関数)]"""
    bgs = []
    for k, bg in plan:
        i = next(j for j, s in enumerate(lines) if s.startswith(k))
        bgs.append((i, bg))
    bgs.sort(key=lambda x: x[0])
    assert bgs[0][0] == 0, (lines[0], plan[0][0])
    sc = S(lines, bgs[0][1], move=move, els=[], hold=hold)
    sc["bgs"] = bgs[1:]
    for k, mk in els:
        i = next(j for j, s in enumerate(lines) if s.startswith(k))
        sc["els"].extend(mk(i) if isinstance(mk(i), list) else [mk(i)])
    sc["notes"] = [(next(j for j, s in enumerate(lines) if s.startswith(k)), n) for k, n in notes]
    return sc


def chap(no, title):
    return dict(S([], BG(), move="in", hold=2.4, els=[
        E(P(ink, f"第{no}章", 76, YELD), 960, 340, anim="rise"),
        E(P(ink, title, 120 if len(title) <= 12 else 96, NAVY), 960, 520, delay=0.3, anim="zoom", sfx="boom"),
    ]), chapter=f"第{no}章 {title}")


def WT(s, size=140, color=L.WHITE):
    """写真の上の要の言葉（字幕にかからない高さ）"""
    return lambda i: W(s, i, color, size, 700)


def TT(s, size=140, color=INK, y=440):
    return lambda i: T(s, size, i, color, y=y)


def build():
    out = []
    # ---- オープニング ----
    o = SEC["オープニング"]
    out.append(scene(o, [
        ("2020年の秋", BIG("2020年ドラフト　4球団が1位指名", "年俸 1600万円", head=YEL)),
        ("それから6年", BIG("2026年11月　カブスと6年", "約191億円", RED, head=NAVY)),
        ("佐藤輝明。", PH("face_Teruaki-Sato-20240310-Koshien.jpg", (0.5, 0.3))),
        ("191億円は", BG()),
        ("そして、主砲", PH("Hanshin_Koshien_Stadium_2009.jpg", (0.5, 0.5))),
        ("カブスの帳簿と", LED([], [])),
    ], els=[
        ("佐藤輝明。", WT("2026年 三冠王", 150, L.GOLD)),
        ("191億円は", TT("191億円は 高い？ 安い？", 140, RED)),
        ("そして、主砲", WT("阪神は 得をしたのか", 130)),
    ], notes=[("佐藤輝明。", "※2024年3月　阪神の佐藤輝明（甲子園）"), ("そして、主砲", "※阪神甲子園球場")]))
    out.append(S([], BG(), move="in", hold=3.0, els=[
        E(P(ink, "佐藤輝明の", 120, INK), 960, 360, anim="zoom", sfx="boom"),
        E(P(ink, "191億円", 220, RED), 960, 580, delay=0.6, anim="rise"),
    ]))

    # ---- 第1章 ----
    c = SEC["第1章 191億円の中身"]
    out.append(chap(1, "191億円の中身"))
    hy = "阪神での年俸（推定・円）　下は本塁打"
    cy = "カブスでの年俸（ドル）"
    out.append(scene(c[:8], [
        ("その前に", BG()),
        ("1年目の2021年", PIL_(HANSHIN, 1, None, hy)),
        ("3年目は", PIL_(HANSHIN, 3, None, hy)),
        ("ところが、その2024年", PIL_(HANSHIN, 4, 4, hy)),
        ("そこから、2025年", PIL_(HANSHIN, 5, 5, hy)),
        ("上がって", BIG("2021年 1600万円 → 2026年 4億5000万円", "28倍", RED, head=YEL)),
        ("では、191億円", BG()),
        ("1年目の2027年", PIL_(CUBS, 0, 0, cy, col=NAVY)),
    ], els=[
        ("その前に", TT("阪神での 6年間の年俸", 140, YELD)),
        ("では、191億円", TT("いつ、いくら？", 160, NAVY)),
    ]))
    out.append(scene(c[8:13], [
        ("2年目は", PIL_(CUBS, 1, None, cy, col=NAVY)),
        ("3年目と4年目", PIL_(CUBS, 3, None, cy, col=NAVY)),
        ("5年目と6年目", PIL_(CUBS, 5, None, cy, col=NAVY)),
        ("合わせて", PIL_(CUBS, 5, None, cy, "計 1億2000万ドル", col=NAVY)),
        ("1年目が一番低く", PH("ep27_wrigley_outside.jpg", (0.5, 0.5))),
    ], els=[("1年目が一番低く", WT("最初の年を 小さく", 140, L.GOLD))],
        notes=[("1年目が一番低く", "※リグレー・フィールド（カブスの本拠地）")]))
    out.append(scene(c[13:19], [
        ("阪神での今年", BIG("阪神 2026年 4億5000万円 → カブス 1年目", "約13億円", NAVY, head=NAVY)),
        ("6年で割ると", BIG("1億2000万ドル ÷ 6年 ＝ 1年あたり", "約32億円", RED, head=NAVY)),
        ("1位はソフトバンク", HB(PAYROLL, 2, None, "2026年 球団の年俸の総額（選手会・開幕時）")),
        ("そして4位", HB(PAYROLL, 3, None, "2026年 球団の年俸の総額（選手会・開幕時）")),
        ("佐藤ひとり", HB(PAYROLL, 4, 4, "2026年 球団の年俸の総額（選手会・開幕時）")),
        ("お金のほかにも", BG()),
    ], els=[("お金のほかにも", TT("お金のほかの 約束", 150, NAVY))],
        notes=[("6年で割ると", "※中日スポーツ（2026年11月25日）の計算による")]))
    out.append(scene(c[19:], [
        ("2028年までは", LST([("2028年まで：どの球団へのトレードも 断れる", NAVY), ("2029年から：8球団へのトレードを 断れる", NAVY)], "契約の約束")),
        ("遠征先のホテル", LST([("2028年まで：どの球団へのトレードも 断れる", SUB), ("2029年から：8球団へのトレードを 断れる", SUB),
                          ("遠征のホテルは スイートルーム", NAVY), ("日本に帰る 飛行機の切符", NAVY)], "契約の約束")),
        ("そして、契約が結ばれた", LST([("11月24日　合意と報道", INK), ("11月27日　カブスが発表", NAVY), ("12月1日　労使協定が切れる", RED),
                                ("12月2日　ロックアウト", RED)], "2026年")),
        ("佐藤の契約は、扉", PH("ep27_wrigley_night.jpg", (0.5, 0.5))),
        ("ここで、もう1つ", BG()),
        ("メジャーでは", LST([("総額が 決まった線を超えると 球団に税金", INK), ("数えるのは 契約の1年あたりの平均", NAVY)], "ぜいたく税")),
        ("佐藤の場合", HB([("実際に払う 1年目", 800, "800万ドル", NAVY), ("税の計算の 1年目", 2000, "2000万ドル", RED)], None, None, "2027年")),
        ("ただし、ロックアウト", BG()),
    ], els=[
        ("佐藤の契約は、扉", WT("扉が閉まる 直前に", 140, L.GOLD)),
        ("ここで、もう1つ", TT("ぜいたく税", 180, NAVY)),
        ("ただし、ロックアウト", TT("仕組みが 変わるかも", 140, RED)),
    ], notes=[("佐藤の契約は、扉", "※リグレー・フィールド"), ("佐藤の場合", "※ぜいたく税の額は Bleed Cubbie Blue の2027年の試算")]))

    # ---- 第2章 ----
    c = SEC["第2章 1年前、村上につくはずだった額"]
    out.append(chap(2, "1年前、村上につくはずだった額"))
    hdr = ["", "契約", "1年目"]
    cw = [380, 700, 520]
    out.append(scene(c[:6], [
        ("なぜ、佐藤には", BG()),
        ("答えの手がかり", BG()),
        ("2025年の冬", PH("face_YS-Munetaka_MUrakami20220812-2.jpg", (0.5, 0.3))),
        ("アメリカのメディア", BIG("村上の予想（アメリカのメディア）", "5年 1億2000万ドル", NAVY, head=NAVY)),
        ("ところが、実際", HB([("予想", 12000, "5年 1億2000万ドル", (120, 124, 134)), ("実際", 3400, "2年 3400万ドル", RED)], None, None, "村上宗隆（ホワイトソックス）")),
        ("同じ冬、巨人", PH("ep19_okamoto.jpg", (0.5, 0.35))),
    ], els=[
        ("なぜ、佐藤には", TT("なぜ この額に？", 160, NAVY)),
        ("答えの手がかり", TT("1年前", 220, RED)),
        ("2025年の冬", WT("2025年の冬 ポスティング", 130)),
        ("同じ冬、巨人", WT("4年 6000万ドル", 150, L.GOLD)),
    ], notes=[("2025年の冬", "※2022年　ヤクルト時代の村上宗隆"), ("同じ冬、巨人", "※巨人時代の岡本和真")]))
    out.append(scene(c[6:], [
        ("三振の多さ", BG()),
        ("では、2人は", BG()),
        ("村上は、打率", TAB(hdr, [["村上", "2年 3400万ドル", "35本"]], cw)),
        ("岡本は、33本", TAB(hdr, [["村上", "2年 3400万ドル", "35本"], ["岡本", "4年 6000万ドル", "33本"]], cw)),
        ("日本から来た", BG()),
        ("そこに現れた", TAB(hdr, [["村上", "2年 3400万ドル", "35本"], ["岡本", "4年 6000万ドル", "33本"], ["佐藤", "日本で三冠王", "27歳"]], cw)),
        ("村上につくと", TAB(hdr, [["村上", "2年 3400万ドル", "35本"], ["岡本", "4年 6000万ドル", "33本"], ["佐藤", "6年 1億2000万ドル", "？"]], cw, hi=2)),
        ("メジャーの契約の話", BG()),
    ], els=[
        ("三振の多さ", TT("日本の長距離打者は 通用しない？", 110, INK)),
        ("では、2人は", TT("1年目は どうだった？", 140, NAVY)),
        ("日本から来た", TT("1年目から 30本以上", 150, RED)),
        ("メジャーの契約の話", lambda i: [T("海の向こうのお金の話も 続けます", 84, i, INK, y=330),
                                   E(P(pill, "チャンネル登録", RED, (255, 255, 255), 80), 960, 560, at=i, until=i, anim="slam", sfx="boom")]),
    ], notes=[("村上は、打率", "※2026年のメジャーの成績（Baseball-Reference）")], hold=0.8))

    # ---- 第3章 ----
    c = SEC["第3章 191億円は、高いのか"]
    out.append(chap(3, "191億円は、高いのか"))
    out.append(scene(c[:9], [
        ("では、1億2000万ドル", BG()),
        ("答えを出すのに", BG()),
        ("1人目は", PH("face_Seiya_Suzuki_at_bat.jpg", (0.5, 0.3))),
        ("1年目は14本", PIL_(SUZUKI, 3, 3, "鈴木誠也　カブスでの本塁打", col=NAVY)),
        ("5年間で", PIL_(SUZUKI, 4, None, "鈴木誠也　カブスでの本塁打", "5年で 113本", col=NAVY)),
        ("そして、契約が終わった", HB([("鈴木　カブス 5年", 1700, "年 1700万ドル", (120, 124, 134)), ("鈴木　パドレス 5年", 2200, "年 2200万ドル", GRN),
                                 ("佐藤　カブス 6年", 2000, "年 2000万ドル", NAVY)], None, 1, "1年あたりの額")),
        ("しかも、佐藤が", PH("ep27_wrigley_inside.jpg", (0.5, 0.5))),
        ("カブスは、日本の選手", PH("Kosuke_Fukudome_-_2008_-_cropped.jpg", (0.5, 0.3))),
    ], els=[
        ("では、1億2000万ドル", TT("191億円は 高いのか", 150, RED)),
        ("答えを出すのに", TT("先に渡った 2人の前例", 140, NAVY)),
        ("1人目は", WT("5年 8500万ドル", 150, L.GOLD)),
        ("しかも、佐藤が", WT("鈴木の後を 埋める", 140)),
        ("カブスは、日本の選手", WT("2008年 福留孝介から", 130, L.GOLD)),
    ], notes=[("1人目は", "※カブス時代の鈴木誠也"), ("しかも、佐藤が", "※リグレー・フィールドの中"),
              ("カブスは、日本の選手", "※2008年　カブスの福留孝介")]))
    out.append(scene(c[9:], [
        ("ところが、このオフ", LST([("鈴木誠也 → パドレス", INK), ("今永昇太 → レンジャーズ", INK)], "このオフ、カブスを出た日本人")),
        ("その空いた場所", BG()),
        ("2人目は", PH("face_Masataka_Yoshida_April14,_2026_(cropped).jpg", (0.5, 0.3))),
        ("1年目は、打率", PIL_(YOSHIDA, 0, None, "吉田正尚　レッドソックスでの本塁打", col=(150, 40, 40))),
        ("ところが、その後", PIL_(YOSHIDA, 3, 3, "吉田正尚　レッドソックスでの本塁打", col=(150, 40, 40))),
        ("同じように海を渡っても", BG()),
        ("だからこそ", PIL_(CUBS, 5, 0, cy, col=NAVY)),
        ("佐藤の191億円は", TWO("鈴木のように 打ち続ければ", "安い", "吉田のように 止まれば", "重い")),
    ], els=[
        ("その空いた場所", TT("空いた場所に 佐藤", 160, NAVY)),
        ("2人目は", WT("5年 9000万ドル", 150, L.GOLD)),
        ("同じように海を渡っても", TT("6年 打ち続けて 元が取れる", 120, RED)),
    ], notes=[("2人目は", "※2026年4月　レッドソックスの吉田正尚")]))

    # ---- 第4章 ----
    c = SEC["第4章 阪神の帳簿"]
    out.append(chap(4, "阪神の帳簿"))
    out.append(scene(c[:9], [
        ("ここからは", LED([], None, rtitle=None)),
        ("主砲がいなくなる", BG()),
        ("譲渡金は、メジャー", LST([("メジャーの球団 → 日本の球団", NAVY), ("額は 選手の契約の大きさで決まる", INK)], "ポスティングの譲渡金")),
        ("もし佐藤が", HB([("海外FAで出たら", 0.0001, "0円", (120, 124, 134)), ("ポスティング", 1987.5, "譲渡金あり", YEL)], None, None, "阪神に入るお金")),
        ("阪神が、ポスティング", PH("ep15_koshien_ginsan.jpg", (0.5, 0.5))),
        ("契約の総額のうち、2500", CALC([("2500万ドルまでの部分", "× 20%", None)])),
        ("2500万ドルから", CALC([("2500万ドルまでの部分", "× 20%", None), ("5000万ドルまでの部分", "× 17.5%", None)])),
        ("5000万ドルを超える", CALC([("2500万ドルまでの部分", "× 20%", None), ("5000万ドルまでの部分", "× 17.5%", None),
                               ("5000万ドルを超える部分", "× 15%", None)])),
        ("佐藤の1億2000万ドル", CALC([("2500万ドル × 20%", "500万ドル", NAVY), ("2500万ドル × 17.5%", "437万5000ドル", NAVY),
                                ("7000万ドル × 15%", "1050万ドル", NAVY)])),
    ], els=[
        ("主砲がいなくなる", TT("譲渡金", 220, YELD)),
        ("阪神が、ポスティング", WT("ポスティングだから 入るお金", 120, L.GOLD)),
        ("もし佐藤が", lambda i: E(P(C.note, "海外FAの権利は 1軍で9年。佐藤は6年目", 40), 960, 860, at=i, until=i, anim="fade")),
    ], notes=[("阪神が、ポスティング", "※阪神甲子園球場")]))
    out.append(scene(c[9:16], [
        ("合わせて、1987万", CALC([("2500万ドル × 20%", "500万ドル", NAVY), ("2500万ドル × 17.5%", "437万5000ドル", NAVY),
                               ("7000万ドル × 15%", "1050万ドル", NAVY)], "約31億7000万円")),
        ("これまでの譲渡金", HB(FEES, -1, None, "これまでの譲渡金")),
        ("2011年、ダルビッシュ", PH("face_960px-Yu_Darvish_on_March_13,_2012_(3).jpg", (0.5, 0.3))),
        ("2013年の田中", HB(FEES, 2, None, "これまでの譲渡金")),
        ("2022年の吉田", HB(FEES, 3, None, "これまでの譲渡金")),
        ("佐藤の1987万", HB(FEES, 4, 4, "これまでの譲渡金")),
        ("この額を、阪神", BG()),
    ], els=[
        ("2011年、ダルビッシュ", WT("入札で 約5170万ドル", 140, L.GOLD)),
        ("この額を、阪神", TT("阪神の決算と 比べると", 140, YELD)),
    ], notes=[("2011年、ダルビッシュ", "※2012年　レンジャーズのダルビッシュ有"), ("合わせて、1987万", "※1ドル約159円で換算")]))
    out.append(scene(c[16:27], [
        ("阪神タイガースの球団の", HB([("球団の純利益（2026年3月期）", 27.5, "約27億5000万円", YEL), ("佐藤の譲渡金", 31.7, "約31億7000万円", NAVY)], 0)),
        ("選手1人を", HB([("球団の純利益（2026年3月期）", 27.5, "約27億5000万円", YEL), ("佐藤の譲渡金", 31.7, "約31億7000万円", NAVY)], None, 1)),
        ("では、このお金", BG()),
        ("球団本部長は", QUOTE("阪神・嶌村球団本部長（スポニチ 2026年12月2日）",
                           "「譲渡金が入る、入らないにかかわらず、補強はしていきますので、それがあるからどうかではないです」")),
        ("ただ、このオフ", LED([("佐藤の譲渡金", "＋約31億7000万円", NAVY)], [], None, None, "入るお金", "出るお金（FA 3人）")),
        ("オリックスの中川", LED([("佐藤の譲渡金", "＋約31億7000万円", NAVY)], FA[:1], None, None, "入るお金", "出るお金（FA 3人）")),
        ("ロッテの小島", LED([("佐藤の譲渡金", "＋約31億7000万円", NAVY)], FA[:2], None, None, "入るお金", "出るお金（FA 3人）")),
        ("中日の上林", LED([("佐藤の譲渡金", "＋約31億7000万円", NAVY)], FA, None, None, "入るお金", "出るお金（FA 3人）")),
        ("いずれも報道", LED([("佐藤の譲渡金", "＋約31億7000万円", NAVY)], FA, None, ("合わせて", "約24億円", RED), "入るお金", "出るお金（FA 3人）")),
    ], els=[("では、このお金", TT("何に使われる？", 160, NAVY))],
        notes=[("阪神タイガースの球団の", "※官報の決算公告による"), ("いずれも報道", "※金額は報道による推定")]))
    out.append(scene(c[27:], [
        ("入ってきたお金", LED([("佐藤の譲渡金", "＋約31億7000万円", NAVY)], FA, ("入る", "約31億7000万円", NAVY), ("出る", "約24億円", RED),
                            "入るお金", "出るお金（FA 3人）")),
        ("帳簿の上では", BIG("約31億7000万円 − 約24億円 ＝ 残り", "約7億円", GRN, head=YEL)),
        ("ただし、出ていく", BG()),
        ("中川と小島は", LST([("中川 → オリックスが 阪神から1人選べる", INK), ("小島 → ロッテが 阪神から1人選べる", INK)], "人的補償（お金を選ぶこともできる）", head=YEL)),
        ("人的補償は、来年", BIG("人的補償で 選手が動くのは", "このオフが最後", RED, head=YEL)),
        ("そして、帳簿に書けない", BG()),
        ("三冠王が打った", BIG("帳簿に書けないもの", "39本 106打点", YELD, head=YEL)),
    ], els=[
        ("ただし、出ていく", TT("出ていくのは お金だけではない", 110, RED)),
        ("そして、帳簿に書けない", TT("帳簿に 書けないもの", 150, NAVY)),
    ], notes=[("帳簿の上では", "※球界金融道の計算。金額は報道による推定")]))

    # ---- 締め ----
    c = SEC["締め"]
    out.append(dict(S([], BG(), move="in", hold=1.6, els=[E(P(ink, "答え", 220, RED), 960, 440, anim="zoom", sfx="boom")]),
                    chapter="答え"))
    out.append(scene(c[:6], [
        ("191億円は、高いのか", BG()),
        ("鈴木誠也のように", TWO("鈴木のように 打ち続ければ", "安い", "吉田のように 止まれば", "重い")),
        ("阪神は、得をしたのか", BG()),
        ("お金の帳簿だけ", BIG("入るお金 約31億7000万円 − FA 3人 約24億円", "残り 約7億円", GRN, head=YEL)),
        ("ただ、阪神の本当の答え", PH("ep06_koshien_aerial.jpg", (0.5, 0.5))),
        ("三冠王の抜けた穴", BG()),
    ], els=[
        ("191億円は、高いのか", TT("191億円は 高いのか", 150, RED)),
        ("阪神は、得をしたのか", TT("阪神は 得をしたのか", 150, YELD)),
        ("ただ、阪神の本当の答え", WT("答えは 来年の順位表", 140, L.GOLD)),
        ("三冠王の抜けた穴", lambda i: [T("帳簿の最後の1行は", 96, i, INK, y=330), T("まだ 空いたまま", 150, i, NAVY, y=520)]),
    ], notes=[("ただ、阪神の本当の答え", "※阪神甲子園球場（上空から）")]))
    out.append(scene(c[6:], [
        ("佐藤は、メジャー1年目", BIG("村上 35本　岡本 33本　→　佐藤は？", "何本？", RED, head=NAVY, y=380)),
        ("大谷翔平の7億ドル", PH("ep22_ohtani_dodgers.jpg", (0.5, 0.3))),
        ("次回は、12月26日", BG()),
        ("1958年、長嶋", BG()),
    ], els=[
        ("佐藤は、メジャー1年目", lambda i: E(P(pill, "予想をコメントで", NAVY, (255, 255, 255), 72), 960, 760, at=i, until=i, anim="slam", sfx="boom")),
        ("大谷翔平の7億ドル", WT("大谷の7億ドルも あわせて", 120, L.GOLD)),
        ("次回は、12月26日", TT("次回 12月26日", 170, NAVY)),
        ("1958年、長嶋", lambda i: [T("長嶋茂雄の契約金 1800万円", 100, i, INK, y=330), T("今いくら？", 180, i, RED, y=540)]),
    ], notes=[("大谷翔平の7億ドル", "※2024年　ドジャースの大谷翔平")], hold=1.2))
    return out


SPEECH_FIX = {
    "今永昇太": "いまながしょうた",  # 昇太が ノボリフトシ になる
    "今永": "いまなが",            # 合成側は イマエイ／イマヒサシ（Wikipedia：いまなが しょうた）
    "吉田正尚": "吉田まさたか",     # 合成側は タダシナオ（Wikipedia：よしだ まさたか）
    "小島": "おじま",              # 合成側は コジマ（NPB：おじま かずや）
    "上林誠知": "うえばやしせいじ",  # マコトチ、音は カンバヤシ寄り（NPB：うえばやし せいじ）
    "こう話しました": "こう、はなしました",  # コウワシ
    "何本": "なんぼん",
    "年ごとの": "ねんごとの",       # トシゴト
    "最初の年に": "最初のとしに",   # ネン
    "数日後": "すうじつご",         # スウニチゴ
    "三冠王の抜けた穴": "さんかんおうの抜けた穴",
    "一番低く": "いちばん低く",
    "2割0分7厘": "2割れいぶ7厘",  # ゼロフン
}


def _fix_speech(scenes):
    import readings
    keys = sorted(SPEECH_FIX, key=len, reverse=True)
    for sc in scenes:
        out = []
        for line in sc["lines"]:
            text, sp = (line if isinstance(line, tuple) else (line, readings.speech(line)))
            for k in keys:
                if k[:1].isdigit():
                    sp = re.sub(r"(?<![0-9０-９])" + re.escape(k), lambda m, v=SPEECH_FIX[k]: v, sp)
                else:
                    sp = sp.replace(k, SPEECH_FIX[k])
            out.append((text, sp) if sp != text else text)
        sc["lines"] = out
    return scenes


SCENES = _arrange(ep05._finish(_fix_speech(build())))
PHOTOS = check_unique(SCENES)
