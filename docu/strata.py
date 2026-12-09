"""24本目「プロ野球のお金の90年史」の見た目：墨のチャコールに、10年ごとに色の違う地層。

- 背景：チャコールの地に、下から、これまでに掘った層の帯が積み上がる（今の層は明るく）。
- カード：平たい白いカード（左に層の色の帯）。文節ごとに1枚ずつ出す。
- 層の扉、判定のカード（3項目＋判子）、右端の地層メーター、地層の年表。
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import look as L

W, H = 1920, 1080
CHAR = (26, 27, 31)
INK = (30, 30, 34)
PAPERW = (246, 244, 238)
MUTED = (112, 110, 104)

DECADES = ["1930年代", "1940年代", "1950年代", "1960年代", "1970年代",
           "1980年代", "1990年代", "2000年代", "2010年代", "2020年代"]
# 古い層は焦げ茶、新しい層ほど青緑
COLORS = [(112, 74, 50), (128, 84, 50), (156, 106, 52), (170, 136, 58), (140, 138, 66),
          (96, 132, 78), (62, 124, 100), (46, 118, 124), (42, 102, 142), (52, 84, 150)]
VERDICT_COLOR = {"S": (255, 96, 84), "A": (226, 150, 40), "B": (120, 128, 140), "保留": (150, 150, 150)}


def bright(c, k=1.35):
    return tuple(min(255, round(v * k)) for v in c)


def f(size, bold=True, serif=False):
    if serif:
        return L.font("NotoSerifJP-Black.ttf", size)
    return L.font("NotoSansJP-Black.ttf" if bold else "NotoSansJP-Bold.ttf", size)


def tw(s, fo):
    return ImageDraw.Draw(Image.new("L", (1, 1))).textlength(s, font=fo)


# ---- 背景 -------------------------------------------------------------------
def ground(d=0, seed=0, upto=None, scale=1.12):
    """チャコールの地。下に、0〜upto 層目までの帯を積む（d 層目を明るく）。Ken Burns 用に少し大きめ"""
    upto = d if upto is None else upto
    pw, ph = round(W * scale), round(H * scale)
    rng = np.random.default_rng(seed)
    g = rng.random((9, 16)).astype(np.float32)
    m = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((pw, ph), Image.BICUBIC), np.float32) / 255
    base = np.array(CHAR, np.float32)
    rgb = base + (m[..., None] - 0.5) * 10
    # 上ほど少し明るく（奥行き）
    yy = np.linspace(1.0, 0.0, ph, dtype=np.float32)[:, None, None]
    rgb = rgb + yy * 8
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(im, "RGBA")
    bh = round(ph * 0.022)
    y = ph
    for k in range(0, (upto if upto >= 0 else -1) + 1):
        c = COLORS[k]
        a = 210 if k == d else 120
        # ゆるい波の帯（地層らしく）
        pts = []
        for x in range(0, pw + 40, 40):
            pts.append((x, y - bh + 4 * np.sin(x / 170 + k * 1.7)))
        poly = pts + [(pw, y), (0, y)]
        dr.polygon(poly, fill=c + (a,))
        y -= bh
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    return im


# ---- カード -----------------------------------------------------------------
def card(value, label=None, color=(60, 60, 60), w=None, note=None, vsize=84):
    """平たい白いカード。label（小さい灰色）と value（大きい黒）。左に層の色の帯"""
    fv, fl, fn = f(vsize), f(46, False), f(34, False)
    vw = tw(value, fv)
    lw = tw(label, fl) if label else 0
    nw = tw(note, fn) if note else 0
    cw = w or round(max(vw, lw, nw) + 96)
    ch = round(vsize * 1.25) + (64 if label else 0) + (46 if note else 0) + 30
    im = Image.new("RGBA", (cw + 12, ch + 12), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((8, 10, cw + 4, ch + 6), radius=16, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, cw, ch), radius=16, fill=PAPERW + (255,))
    d.rounded_rectangle((0, 0, 14, ch), radius=7, fill=tuple(color) + (255,))
    y = 18
    if label:
        d.text((44, y), label, font=fl, fill=MUTED)
        y += 64
    d.text((44, y - 6), value, font=fv, fill=INK)
    y += round(vsize * 1.25)
    if note:
        d.text((44, y - 4), note, font=fn, fill=MUTED)
    return im


def chip(s, color, size=40):
    """色の札（「1つ目 給料」など）"""
    fo = f(size)
    w = round(tw(s, fo)) + 48
    im = Image.new("RGBA", (w, round(size * 1.6)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, im.height - 1), radius=im.height // 2, fill=tuple(color) + (255,))
    d.text((24, round(size * 0.18)), s, font=fo, fill=(255, 255, 255))
    return im


def big(s, color=(255, 255, 255), size=150, sub=None, subcolor=(220, 220, 220)):
    """大きな字（数字や問い）。うすい影つき"""
    fo = f(size)
    fs = f(round(size * 0.32), False)
    w = round(max(tw(s, fo), tw(sub, fs) if sub else 0)) + 60
    h = round(size * 1.35) + (round(size * 0.5) if sub else 0)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text(((w - tw(s, fo)) / 2 + 4, 6), s, font=fo, fill=(0, 0, 0, 200))  # 影は字と同じ位置に
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im)
    d.text(((w - tw(s, fo)) / 2, 0), s, font=fo, fill=color)
    if sub:
        d.text(((w - tw(sub, fs)) / 2, round(size * 1.3)), sub, font=fs, fill=subcolor)
    return im


def photo_panel(name, focus=(0.5, 0.4), w=620, h=700, cap=None):
    """右の写真パネル（白い縁、少し傾けない、下に小さな説明）"""
    im = L.photo(name)
    im = L.cover(im, w, h, focus).convert("RGB")
    out = Image.new("RGBA", (w + 24, h + 24 + (44 if cap else 0)), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((0, 0, w + 23, h + 23), radius=10, fill=PAPERW + (255,))
    out.paste(im, (12, 12))
    if cap:
        fo = f(24, False)
        d.text((6, h + 30), cap, font=fo, fill=(205, 205, 205))
    return out


# ---- 層の扉・判定・メーター・年表 ---------------------------------------------
def door(k, title):
    """層の扉：「N層目」と年代を大きく、題を下に"""
    c = COLORS[k]
    im = Image.new("RGBA", (1500, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s1 = f"{k + 1}層目" if k < 10 else ""
    d.rounded_rectangle((520, 0, 980, 96), radius=48, fill=c + (255,))
    fo = f(56)
    d.text((750 - tw(s1, fo) / 2, 12), s1, font=fo, fill=(255, 255, 255))
    fb = f(210)
    s2 = DECADES[k]
    d.text((750 - tw(s2, fb) / 2, 120), s2, font=fb, fill=bright(c, 1.6))
    ft = f(70, False)
    d.text((750 - tw(title, ft) / 2, 440), title, font=ft, fill=(236, 236, 236))
    return im


def verdict(k, rows, grade, reason=None, upto=3):
    """判定のカード。rows = [(物差し, ひとこと), ...]（3つ）。upto 行まで見せる。grade は S/A/B/保留"""
    c = COLORS[k]
    cw, rh = 1400, 150
    ch = 150 + rh * 3 + (96 if reason else 0)
    im = Image.new("RGBA", (cw + 260, ch + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, cw, ch), radius=22, fill=PAPERW + (255,))
    d.rounded_rectangle((0, 0, cw, 110), radius=22, fill=c + (255,))
    d.rectangle((0, 70, cw, 110), fill=c + (255,))
    ft = f(62)
    d.text((40, 16), f"{DECADES[k]}の判定", font=ft, fill=(255, 255, 255))
    labels = ["給料（今のお金）", "お金の事件", "球団の財布"]
    for i, (lab, txt) in enumerate(rows[:3]):
        y = 140 + i * rh
        d.line((40, y + rh - 8, cw - 40, y + rh - 8), fill=(220, 216, 206), width=2)
        if i >= upto:
            continue
        d.text((44, y + 10), labels[i] if lab is None else lab, font=f(36, False), fill=MUTED)
        d.text((44, y + 54), txt, font=f(62), fill=INK)
    if reason and upto >= 3:
        d.text((44, 140 + rh * 3 + 16), reason, font=f(44, False), fill=(70, 70, 70))
    return im


def stamp(grade, size=300):
    """判子（S/A/B/保留）。赤や橙の丸に字、少し傾ける"""
    col = VERDICT_COLOR.get(grade, (150, 150, 150))
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((8, 8, size - 8, size - 8), outline=col + (255,), width=16)
    d.ellipse((30, 30, size - 30, size - 30), outline=col + (200,), width=4)
    fo = f(round(size * (0.55 if len(grade) == 1 else 0.24)))
    d.text(((size - tw(grade, fo)) / 2, size * (0.13 if len(grade) == 1 else 0.36)), grade, font=fo, fill=col + (255,))
    return im.rotate(-12, resample=Image.BICUBIC)


def meter(cur, grades):
    """右端の地層メーター：10層を下から積む。判定済みの層は字、今の層は明るく枠"""
    bw, bh, gap = 150, 62, 6
    im = Image.new("RGBA", (bw + 20, 10 * (bh + gap) + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(10):
        y = im.height - 10 - (k + 1) * (bh + gap)
        c = COLORS[k]
        done = k < len(grades) and grades[k]
        a = 255 if k == cur else (200 if done else 70)
        d.rounded_rectangle((10, y, 10 + bw, y + bh), radius=8, fill=c + (a,),
                            outline=(255, 255, 255, 255) if k == cur else None, width=4)
        lab = DECADES[k][:4]
        d.text((22, y + 14), lab, font=f(26, False), fill=(255, 255, 255, 230 if k <= max(cur, len(grades) - 1) else 120))
        if done:
            g = grades[k]
            fo = f(34 if len(g) == 1 else 20)
            d.text((10 + bw - 18 - tw(g, fo), y + (10 if len(g) == 1 else 18)), g, font=fo,
                   fill=VERDICT_COLOR.get(g, (200, 200, 200)) if g != "B" else (235, 235, 235), stroke_width=3, stroke_fill=(20, 16, 14))
    return im


def column(grades, upto=10, hi=None, w=1500, h=760, title=None):
    """地層の年表（大）：10層を下から積み、層ごとに年代・判定・ひとこと。upto 層まで見せる"""
    rows = 10
    rh = (h - (90 if title else 20)) // rows
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if title:
        fo = f(52)
        d.text((w / 2 - tw(title, fo) / 2, 6), title, font=fo, fill=(240, 240, 240))
    for k in range(rows):
        y = h - (k + 1) * rh
        c = COLORS[k]
        show = k < upto
        a = 255 if (hi is None or k == hi or (isinstance(hi, (set, list, tuple)) and k in hi)) else 140
        d.rectangle((0, y + 3, w, y + rh - 3), fill=c + ((a if show else 40),))
        d.text((30, y + rh / 2 - 27), DECADES[k], font=f(46), fill=(255, 255, 255, 255 if show else 90))
        if show and k < len(grades) and grades[k]:
            g, note = grades[k] if isinstance(grades[k], tuple) else (grades[k], "")
            fo = f(52 if len(g) == 1 else 36)
            d.text((330, y + rh / 2 - (32 if len(g) == 1 else 22)), g, font=fo,
                   fill=VERDICT_COLOR.get(g, (230, 230, 230)) if g != "B" else (245, 245, 245), stroke_width=3, stroke_fill=(20, 16, 14))
            if note:
                d.text((460, y + rh / 2 - 25), note, font=f(42, False), fill=(245, 245, 245))
    return im


def steps(points, w=1500, h=640, unit="万円", title=None, color=(232, 196, 110), vmax=None, labels=None):
    """階段の線（平均年俸の線など）。points = [(年, 値), ...]"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    top = 80 if title else 20
    if title:
        fo = f(60)
        d.text((w / 2 - tw(title, fo) / 2, 0), title, font=fo, fill=(240, 240, 240))
    x0, x1, y0, y1 = 120, w - 100, h - 70, top + 40
    ys = [p[0] for p in points]
    vmax = vmax or max(p[1] for p in points) * 1.15
    X = lambda yr: x0 + (yr - ys[0]) / max(1, ys[-1] - ys[0]) * (x1 - x0)  # noqa: E731
    Y = lambda v: y0 - v / vmax * (y0 - y1)  # noqa: E731
    d.line((x0, y0, x1, y0), fill=(160, 160, 160), width=3)
    pts = [(X(a), Y(b)) for a, b in points]
    d.line(pts, fill=color, width=8, joint="curve")
    for (a, b), (x, y) in zip(points, pts):
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=color)
        d.text((x - 40, y0 + 12), str(a), font=f(46, False), fill=(220, 220, 220))
        lab = (labels or {}).get(a, f"{b}{unit}")
        lx = min(max(x - tw(lab, f(48)) / 2, 0), w - tw(lab, f(48)) - 4)  # 端で切れないように
        d.text((lx, y - 72), lab, font=f(48), fill=(255, 255, 255))
    return im


def hbars(rows, w=1500, h=640, title=None, color=(232, 196, 110), vmax=None):
    """横棒（今のお金に直した球界最高など）。rows = [(名前, 値, 表示), ...]"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    top = 96 if title else 10
    if title:
        fo = f(60)
        d.text((w / 2 - tw(title, fo) / 2, 0), title, font=fo, fill=(240, 240, 240))
    n = len(rows)
    rh = (h - top) / n
    vmax = vmax or max(r[1] for r in rows) * 1.1
    lw = 600
    for i, (name, v, disp) in enumerate(rows):
        y = top + i * rh
        c = color[i] if isinstance(color, list) else color
        d.text((10, y + rh / 2 - 32), name, font=f(50, False), fill=(235, 235, 235))
        bw = (w - lw - 440) * v / vmax
        d.rounded_rectangle((lw, y + rh * 0.2, lw + max(8, bw), y + rh * 0.8), radius=8, fill=tuple(c) + (255,))
        d.text((lw + bw + 18, y + rh / 2 - 36), disp, font=f(60), fill=(255, 255, 255))
    return im
