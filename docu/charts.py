"""2本目の図解パーツ (暗い背景に金の線で描く)。

どれも RGBA の画像を返す。配置とアニメは film.E で決める。
"""
from __future__ import annotations

from PIL import Image, ImageDraw, ImageFilter, ImageOps

import look as L

INK = (240, 234, 220)
DIM = (170, 165, 155)
PANEL = (8, 8, 10, 190)


def _f(size, name="NotoSerifJP-Black.ttf"):
    return L.font(name, size)


def _tw(d, s, f):
    return d.textlength(s, font=f)


# 枠からはみ出した文字の記録 (film.check が読んで報告する)
OVERFLOWS = []


def fit(s, size, max_w, name="NotoSerifJP-Black.ttf", min_size=20):
    """max_w に収まるまで文字を小さくしたフォントを返す"""
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    while size > min_size and _tw(d, s, _f(size, name)) > max_w:
        size -= 2
    return _f(size, name)


def put(d, xy, s, font, fill, anchor, box):
    """文字を置き、box (x0, y0, x1, y1) からはみ出していたら記録する"""
    d.text(xy, s, font=font, fill=fill, anchor=anchor)
    b = d.textbbox(xy, s, font=font, anchor=anchor)
    if b[0] < box[0] - 1 or b[1] < box[1] - 1 or b[2] > box[2] + 1 or b[3] > box[3] + 1:
        OVERFLOWS.append((s, tuple(round(v) for v in b), box))


def panel(w, h, border=L.GOLD, fill=PANEL, width=3):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=fill, outline=border + (255,), width=width)
    d.rectangle((10, 10, w - 11, h - 11), outline=border + (90,), width=1)
    return im


def chapter_card(no, title):
    """章の扉: 「第◯章」と章タイトル、間に金の線"""
    kanji = "〇一二三四五六七八九十"
    n = kanji[no] if no <= 10 else str(no)
    head = L.text(f"第{n}章", "NotoSerifJP-Black.ttf", 54, L.GOLD, pad=10)
    t = L.text(title, "NotoSerifJP-Black.ttf", 104, L.WHITE, pad=10)
    w = max(head.width, t.width) + 80
    im = Image.new("RGBA", (w, head.height + t.height + 60), (0, 0, 0, 0))
    im.alpha_composite(head, ((w - head.width) // 2, 0))
    d = ImageDraw.Draw(im)
    y = head.height + 18
    d.line((40, y, w - 40, y), fill=L.GOLD + (220,), width=3)
    im.alpha_composite(t, ((w - t.width) // 2, y + 26))
    return im


def move(src, dst, year=None, size=56, max_w=900):
    """「中日 → 巨人（1993年オフ）」のような移籍の札。max_w より広くなるときは縮める"""
    f = _f(size)
    fs = _f(round(size * 0.6), "NotoSansJP-Bold.ttf")
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    a, b = _tw(d, src, f), _tw(d, dst, f)
    arrow = 110
    yr = f"（{year}）" if year else ""
    yw = _tw(d, yr, fs) if yr else 0
    w = round(a + b + arrow + yw + 120)
    h = round(size * 1.9)
    im = panel(w, h)
    d = ImageDraw.Draw(im)
    x = 40
    cy = h // 2
    box = (12, 6, w - 12, h - 6)
    put(d, (x, cy), src, f, INK, "lm", box)
    x += a + 20
    d.line((x, cy, x + arrow - 30, cy), fill=L.GOLD, width=6)
    d.polygon([(x + arrow - 34, cy - 16), (x + arrow - 6, cy), (x + arrow - 34, cy + 16)], fill=L.GOLD)
    x += arrow
    put(d, (x, cy), dst, f, L.WHITE, "lm", box)
    if yr:
        put(d, (x + b + 10, cy + 4), yr, fs, DIM, "lm", box)
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    return im


def note(s="※金額は報道による推定", size=30):
    return L.caption_small(s, size)


def bullet_list(items, size=60, width=None, gap=34, mark="◆", max_w=1700):
    """箇条書き (左に金のしるし)。width を決めたときは、収まらない行を小さくする"""
    f = _f(size)
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    tw = max(_tw(d, s, f) for s in items)
    w = width or min(max_w, round(tw + size * 2.4 + 80))
    lh = round(size * 1.25) + gap
    h = lh * len(items) + 70
    im = panel(w, h)
    d = ImageDraw.Draw(im)
    for i, s in enumerate(items):
        y = 45 + i * lh + size // 2 + 4
        d.text((50, y), mark, font=_f(round(size * 0.6)), fill=L.GOLD, anchor="lm")
        x = 50 + size * 1.2
        put(d, (x, y), s, fit(s, size, w - x - 40), INK, "lm", (14, 14, w - 14, h - 14))
    return im


def timeline(marks, upto=99, w=1640, h=330):
    """横の年表。marks = [(年, ラベル), ...]。upto 番目までを明るく、upto 番目を金で強調"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = 150
    d.line((40, y, w - 40, y), fill=(200, 190, 170, 200), width=5)
    n = len(marks)
    fy, fl = _f(50), _f(34, "NotoSansJP-Bold.ttf")
    # 端のラベルがはみ出さないよう、いちばん広い文字の半分だけ内側から並べる
    half = max(max(_tw(d, yr, fy), *(_tw(d, p, fl) for p in lab.split("\n"))) for yr, lab in marks) / 2
    m = max(120, half + 20)
    for i, (yr, lab) in enumerate(marks):
        x = m + (w - 2 * m) * i / max(1, n - 1)
        on = i <= upto
        col = L.GOLD if i == upto else (INK if on else (110, 105, 100))
        r = 18 if i == upto else 12
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
        d.text((x, y - 40), yr, font=fy, fill=col, anchor="ms")
        for k, part in enumerate(lab.split("\n")):
            d.text((x, y + 62 + k * 44), part, font=fl, fill=col, anchor="ms")
    return im


def table(header, rows, col_w, row_h=96, highlight=None, size=44):
    """表。highlight は強調する行番号"""
    w = sum(col_w)
    h = row_h * (len(rows) + 1)
    im = Image.new("RGBA", (w + 6, h + 6), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w + 5, h + 5), fill=PANEL)
    fh, fb = _f(size), _f(size, "NotoSansJP-Bold.ttf")
    d.rectangle((3, 3, w + 2, row_h), fill=(70, 52, 20, 230))
    x = 3
    for c, cw in zip(header, col_w):
        put(d, (x + cw / 2, row_h / 2 + 3), c, fit(c, size, cw - 24), L.GOLD, "mm", (x, 3, x + cw, row_h))
        x += cw
    for r, row in enumerate(rows):
        y0 = 3 + row_h * (r + 1)
        if highlight == r:
            d.rectangle((3, y0, w + 2, y0 + row_h), fill=(232, 196, 110, 60))
        x = 3
        for c, cw in zip(row, col_w):
            for k, part in enumerate(str(c).split("\n")):
                n = len(str(c).split("\n"))
                yy = y0 + row_h / 2 + (k - (n - 1) / 2) * (size * 1.1)
                put(d, (x + cw / 2, yy), part, fit(part, size, cw - 24, "NotoSansJP-Bold.ttf"), INK, "mm",
                    (x, y0, x + cw, y0 + row_h))
            x += cw
        d.line((3, y0, w + 2, y0), fill=L.GOLD + (110,), width=2)
    d.rectangle((0, 0, w + 5, h + 5), outline=L.GOLD + (255,), width=3)
    return im


def days_bar(days, total=145, w=1300, h=220, label=None):
    """一軍登録日数のゲージ (145日で1年)"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, x1, y0, y1 = 40, w - 40, 80, 150
    d.rectangle((x0, y0, x1, y1), fill=(30, 30, 34, 220), outline=L.GOLD, width=3)
    fx = x0 + (x1 - x0) * min(days, total) / total
    d.rectangle((x0 + 4, y0 + 4, fx - 4, y1 - 4), fill=L.GOLD + (230,))
    f = _f(52)
    d.text((x0, 50), label or f"一軍登録 {days}日", font=f, fill=INK, anchor="ls")
    d.text((x1, 50), f"{total}日 ＝ 1年", font=f, fill=L.GOLD, anchor="rs")
    return im


def protect_grid(protected=28, total=70, cols=14, highlight=None):
    """支配下70人のうち28人を守る図。highlight は指名される1人の番号"""
    cell = 70
    rows = (total + cols - 1) // cols
    w, h = cols * cell + 40, rows * cell + 150
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=PANEL, outline=L.GOLD + (255,), width=3)
    for i in range(total):
        r, c = divmod(i, cols)
        cx, cy = 20 + c * cell + cell // 2, 20 + r * cell + cell // 2
        if i < protected:
            d.ellipse((cx - 24, cy - 24, cx + 24, cy + 24), fill=L.GOLD)
        elif i == highlight:
            d.ellipse((cx - 28, cy - 28, cx + 28, cy + 28), fill=L.RED, outline=L.WHITE, width=4)
        else:
            d.ellipse((cx - 24, cy - 24, cx + 24, cy + 24), outline=(220, 220, 220), width=4)
    f = _f(44)
    y = 20 + rows * cell + 50
    d.ellipse((40, y - 18, 76, y + 18), fill=L.GOLD)
    d.text((90, y), f"プロテクト {protected}人", font=f, fill=L.GOLD, anchor="lm")
    d.ellipse((w // 2 + 30, y - 18, w // 2 + 66, y + 18), outline=(220, 220, 220), width=4)
    d.text((w // 2 + 80, y), "名簿に載る選手", font=f, fill=INK, anchor="lm")
    return im


def option_cards(left, right, title=None, w=700, gap=120):
    """「AかBか」の2択カード。left/right = (見出し, 中身)。w は1枚の幅"""
    h = 330
    th = 110 if title else 0
    im = Image.new("RGBA", (w * 2 + gap, h + th), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if title:
        d.text(((w * 2 + gap) / 2, 50), title, font=_f(64), fill=L.GOLD, anchor="mm")
    for i, (head, body) in enumerate((left, right)):
        x = i * (w + gap)
        p = panel(w, h)
        im.alpha_composite(p, (x, th))
        box = (x + 14, th + 14, x + w - 14, th + h - 14)
        put(d, (x + w / 2, th + 80), head, fit(head, 48, w - 60, "NotoSansJP-Bold.ttf"), DIM, "mm", box)
        for k, part in enumerate(body.split("\n")):
            put(d, (x + w / 2, th + 175 + k * 80), part, fit(part, 70, w - 60), L.WHITE, "mm", box)
    d.text((w + gap / 2, th + h / 2), "or", font=_f(60), fill=L.GOLD, anchor="mm")
    return im


def money_bars(rows, unit="億円", w=1400, vmax=None):
    """横棒で金額を比べる。rows = [(ラベル, 値, 金色か)]"""
    vmax = vmax or max(v for _, v, _ in rows)
    lh = 120
    im = Image.new("RGBA", (w, lh * len(rows) + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, im.height - 1), radius=12, fill=(6, 6, 8, 170))  # 写真の上でも数字が読めるように
    f, fv = _f(46, "NotoSansJP-Bold.ttf"), _f(56)
    lab_w = 420 if w >= 1200 else 230  # 狭い画面 (ショート) ではラベル欄を詰める
    for i, (lab, v, hi) in enumerate(rows):
        y = 10 + i * lh
        d.text((lab_w - 20, y + 45), lab, font=fit(lab, 46, lab_w - 40, "NotoSansJP-Bold.ttf"), fill=INK, anchor="rm")
        bw = (w - lab_w - 260) * v / vmax
        col = L.GOLD if hi else (175, 175, 182)
        d.rectangle((lab_w, y + 10, lab_w + bw, y + 80), fill=col + (235,))
        vs = f"{v:g}{unit}"
        d.text((lab_w + bw + 20, y + 45), vs, font=fv, fill=col, anchor="lm")
    return im


def rank_card(rank, name, lines, amount, photo=None, focus=(0.5, 0.25), h=430, w=1180):
    """ランキングの札: 順位・写真・名前・移籍・金額。
    左に順位・名前・移籍、右下に金額。金額が左の文字に重ならないよう、文字の幅を測って縮める"""
    im = panel(w, h, width=4)
    d = ImageDraw.Draw(im)
    x = 40
    if photo:
        pw = round((h - 80) * 300 / 350)
        ph = L.grade(L.cover(L.photo(photo), pw, h - 80, focus), "dark")
        im.paste(ph, (40, 40))
        d.rectangle((40, 40, 40 + pw, h - 40), outline=L.GOLD, width=3)
        x = 80 + pw
    box = (x, 20, w - 30, h - 20)
    avail = w - x - 50
    k = h / 430  # 小さい札では文字も小さく
    rank_f = _f(round(64 * k))
    name_f = fit(name, round(86 * k), avail)
    line_f = _f(round(38 * k), "NotoSansJP-Bold.ttf")
    y_rank = round(95 * k)
    y_name = y_rank + round(105 * k)
    put(d, (x, y_rank), f"第{rank}位", rank_f, L.GOLD, "ls", box)
    put(d, (x, y_name), name, name_f, L.WHITE, "ls", box)
    y = y_name + round(58 * k)
    for s in lines:
        put(d, (x, y), s, fit(s, round(38 * k), avail, "NotoSansJP-Bold.ttf"), DIM, "ls", box)
        y += round(50 * k)
    # 金額は残りの高さに収まる大きさで、右下にそろえる
    room = h - 30 - (y - round(30 * k))
    size = round(78 * k)
    while True:
        g = L.gold(amount, size=size)
        bb = g.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox()
        gw, gh = bb[2] - bb[0], bb[3] - bb[1]
        if (gw <= avail and gh <= room) or size <= 30:
            break
        size -= 4
    gx, gy = w - 40 - gw - bb[0], h - 30 - gh - bb[1]
    im.alpha_composite(g, (max(0, gx), max(0, gy)), (max(0, -gx), max(0, -gy)))
    if gy + bb[1] < y - round(30 * k):
        OVERFLOWS.append((amount, "金額が上の行に重なる", box))
    return im


def portrait(name, focus=(0.5, 0.3), w=420, h=520, mood="dark"):
    """小さめの人物写真 (枠つき)"""
    ph = L.grade(L.cover(L.photo(name), w, h, focus), mood).convert("RGBA")
    d = ImageDraw.Draw(ph)
    d.rectangle((0, 0, w - 1, h - 1), outline=L.GOLD, width=4)
    return ph


def name_plate(name, sub=None):
    """写真のない人物の名札"""
    f = _f(72)
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    w = round(max(_tw(d, name, f), _tw(d, sub or "", _f(38, "NotoSansJP-Bold.ttf"))) + 120)
    h = 200 if sub else 140
    im = panel(w, h)
    d = ImageDraw.Draw(im)
    box = (12, 8, w - 12, h - 8)
    put(d, (w / 2, 75), name, f, L.WHITE, "mm", box)
    if sub:
        put(d, (w / 2, 150), sub, _f(38, "NotoSansJP-Bold.ttf"), DIM, "mm", box)
    return im


def quote(s, size=58):
    """「」つきの引用 (白い文字に金のかぎかっこ)"""
    return L.text(f"「{s}」", "NotoSerifJP-Black.ttf", size, L.WHITE)


# ---- 3本目（契約更改）で使う部品 ----------------------------------------------
def case_card(no, year, title, who):
    """事件簿の扉: 「CASE 03」「1994年」「野茂英雄と任意引退」を、事件ファイルのように見せる"""
    w, h = 1300, 520
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 書類の紙 (少し傾けたファイルの見た目は回転で出す)
    d.rectangle((0, 40, w - 1, h - 1), fill=(222, 210, 180, 245), outline=(120, 90, 50, 255), width=4)
    d.rectangle((40, 0, 420, 60), fill=(222, 210, 180, 245), outline=(120, 90, 50, 255), width=4)  # 見出しのつまみ
    d.rectangle((44, 44, 416, 60), fill=(222, 210, 180, 255))
    ink = (50, 32, 22)
    box = (30, 50, w - 30, h - 20)
    put(d, (80, 34), f"事件簿 {no:02d}", fit(f"事件簿 {no:02d}", 40, 320), (120, 40, 30), "lm", (40, 0, 420, 60))
    put(d, (80, 140), year, _f(64), (120, 40, 30), "lm", box)
    put(d, (80, 270), title, fit(title, 96, w - 160 - 300), ink, "lm", box)  # 右下のはんこを避ける
    put(d, (80, 390), who, fit(who, 52, w - 420, "NotoSansJP-Bold.ttf"), (90, 70, 50), "lm", box)
    # 「極秘」風のはんこ
    st = Image.new("RGBA", (260, 260), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    sd.ellipse((10, 10, 250, 250), outline=(190, 30, 30, 230), width=12)
    sd.text((130, 130), "銭闘", font=_f(84), fill=(190, 30, 30, 230), anchor="mm")
    st = st.rotate(-14, resample=Image.BICUBIC)
    im.alpha_composite(st, (w - 330, h - 320))
    return im.rotate(1.5, resample=Image.BICUBIC, expand=True)


def contract_doc(amount="", name="選手名", stamped=False, scale=0.72):
    """統一契約書の紙。amount を空にすると「金額は空欄」の見た目になる。scale で全体を縮める"""
    w, h = 760, 900
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=(244, 240, 228, 250), outline=(90, 80, 60, 255), width=3)
    ink = (40, 36, 30)
    box = (20, 20, w - 20, h - 20)
    put(d, (w / 2, 90), "統一契約書", _f(64), ink, "mm", box)
    d.line((60, 140, w - 60, 140), fill=ink, width=2)
    rows = [("選手", name), ("契約期間", "1年"), ("参稼報酬", amount)]
    for i, (k, v) in enumerate(rows):
        y = 230 + i * 130
        put(d, (70, y), k, _f(40, "NotoSansJP-Bold.ttf"), (110, 100, 80), "lm", box)
        d.line((300, y + 34, w - 60, y + 34), fill=(150, 140, 120), width=2)
        if v:
            put(d, (310, y), v, fit(v, 52, w - 380), ink, "lm", box)
    for k in range(5):  # 本文の行 (読めない細い線)
        y = 650 + k * 34
        d.line((70, y, w - 70 - (k % 3) * 60, y), fill=(190, 182, 165), width=6)
    if stamped:
        sd = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
        s2 = ImageDraw.Draw(sd)
        s2.ellipse((10, 10, 190, 190), outline=(200, 30, 30, 235), width=10)
        s2.text((100, 100), "印", font=_f(96), fill=(200, 30, 30, 235), anchor="mm")
        im.alpha_composite(sd.rotate(-10, resample=Image.BICUBIC), (w - 260, h - 260))
    return im.resize((round(w * scale), round(h * scale)), Image.LANCZOS)


def vbars(rows, unit="万円", h=560, bw=150, gap=70, vmax=None, note_between=None):
    """縦の棒グラフ。rows = [(下のラベル, 値, 表示する文字, 金色か)]。
    note_between = (左の棒の番号, 文字) で、その棒と次の棒の間に注記を入れる"""
    vmax = vmax or max(v for _, v, _, _ in rows)
    n = len(rows)
    w = n * bw + (n - 1) * gap + 80
    top = 90
    im = Image.new("RGBA", (w, h + 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    base = top + h
    d.line((20, base, w - 20, base), fill=(200, 190, 170, 220), width=4)
    for i, (lab, v, txt, hi) in enumerate(rows):
        x = 40 + i * (bw + gap)
        bh = h * v / vmax
        col = L.GOLD if hi else (150, 150, 158)
        d.rectangle((x, base - bh, x + bw, base), fill=col + (235,))
        vf = fit(txt, 46, bw + gap - 10)
        d.text((x + bw / 2, base - bh - 18), txt, font=vf, fill=col, anchor="ms")
        d.text((x + bw / 2, base + 50), lab, font=fit(lab, 42, bw + gap - 10, "NotoSansJP-Bold.ttf"), fill=INK,
               anchor="ms")
    if note_between:
        i, s = note_between
        x = 40 + i * (bw + gap) + bw + gap / 2
        d.text((x, base - 40), s, font=fit(s, 30, gap + bw, "NotoSansJP-Bold.ttf"), fill=DIM, anchor="ms")
    return im


def flow(steps, hi=None, w_box=330, h_box=150, arrow=90):
    """箱と矢印の流れ図。steps = [文字, ...] (\\n で改行)。hi は強調する箱の番号"""
    n = len(steps)
    w = n * w_box + (n - 1) * arrow
    im = Image.new("RGBA", (w, h_box), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, s in enumerate(steps):
        x = i * (w_box + arrow)
        col = L.GOLD if i == hi else (200, 190, 170)
        p = panel(w_box, h_box, border=col)
        im.alpha_composite(p, (x, 0))
        parts = s.split("\n")
        for k, part in enumerate(parts):
            yy = h_box / 2 + (k - (len(parts) - 1) / 2) * 52
            put(d, (x + w_box / 2, yy), part, fit(part, 44, w_box - 40), L.WHITE if i == hi else INK, "mm",
                (x + 12, 8, x + w_box - 12, h_box - 8))
        if i < n - 1:
            ax = x + w_box + 12
            d.line((ax, h_box / 2, ax + arrow - 34, h_box / 2), fill=L.GOLD, width=6)
            d.polygon([(ax + arrow - 38, h_box / 2 - 16), (ax + arrow - 12, h_box / 2), (ax + arrow - 38, h_box / 2 + 16)],
                      fill=L.GOLD)
    return im


def big_number(top, bottom, size=150):
    """「2億円」→「400万円」のように、上下2段で数字を見せる (下が金色)"""
    a = L.text(top, "NotoSerifJP-Black.ttf", round(size * 0.7), (200, 195, 185))
    arrow = L.text("↓", "NotoSerifJP-Black.ttf", round(size * 0.6), L.GOLD)
    b = L.gold(bottom, size=size)
    w = max(a.width, b.width, arrow.width)
    im = Image.new("RGBA", (w, a.height + arrow.height + b.height - 120), (0, 0, 0, 0))
    y = 0
    for s in (a, arrow, b):
        im.alpha_composite(s, ((w - s.width) // 2, y))
        y += s.height - 60
    return im


def plbars(rows, unit="億円", h=520, bw=130, gap=50, upto=None):
    """赤字も描ける縦の棒グラフ（15本目 球団の純利益）。rows = [(下のラベル, 値, 表示する文字, 金色か)]。
    値がマイナスの棒は、0の線より下に赤で描く。upto を指定すると、その番号までの棒だけ描く"""
    vmax = max(max(v for _, v, _, _ in rows), 1)
    vmin = min(min(v for _, v, _, _ in rows), 0)
    span = vmax - vmin
    n = len(rows)
    w = n * bw + (n - 1) * gap + 80
    top = 80
    im = Image.new("RGBA", (w, h + 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    zero = top + h * vmax / span
    d.line((20, zero, w - 20, zero), fill=(200, 190, 170, 220), width=4)
    for i, (lab, v, txt, hi) in enumerate(rows):
        x = 40 + i * (bw + gap)
        bottom_lab = top + h + 60
        d.text((x + bw / 2, bottom_lab), lab, font=fit(lab, 38, bw + gap - 6, "NotoSansJP-Bold.ttf"), fill=INK, anchor="ms")
        if upto is not None and i > upto:
            continue
        bh = h * abs(v) / span
        if v >= 0:
            col = L.GOLD if hi else (150, 150, 158)
            d.rectangle((x, zero - bh, x + bw, zero), fill=col + (235,))
            d.text((x + bw / 2, zero - bh - 16), txt, font=fit(txt, 40, bw + gap - 6), fill=col, anchor="ms")
        else:
            col = (226, 52, 44)
            d.rectangle((x, zero, x + bw, zero + bh), fill=col + (235,))
            d.text((x + bw / 2, zero - 16), txt, font=fit(txt, 40, bw + gap - 6), fill=col, anchor="ms")
    return im


CHALK = (236, 240, 226)
BOARD = (18, 46, 34, 225)


def scatter(points, xlab, ylab, xr, yr, w=1500, h=760, upto=None, hi=(), xticks=(), yticks=(), line=None, labels=()):
    """散布図（20本目 監督の年俸：横＝推定年俸、縦＝勝率）。黒板の緑にチョークの白。
    points = [(名前, x, y)]。upto までの点だけ描き、hi に入った名前は金色で大きく。
    line = (y の値, 文字) で横の目安線を引く"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=18, fill=BOARD, outline=(120, 150, 120, 255), width=4)
    x0, y0, x1, y1 = 170, 50, w - 60, h - 130

    def px(v):
        return x0 + (x1 - x0) * (v - xr[0]) / (xr[1] - xr[0])

    def py(v):
        return y1 - (y1 - y0) * (v - yr[0]) / (yr[1] - yr[0])

    d.line((x0, y1, x1, y1), fill=CHALK + (230,), width=4)
    d.line((x0, y0, x0, y1), fill=CHALK + (230,), width=4)
    ft = _f(40, "NotoSansJP-Bold.ttf")
    for v, s in xticks:
        d.line((px(v), y1, px(v), y1 + 12), fill=CHALK + (200,), width=3)
        d.text((px(v), y1 + 50), s, font=ft, fill=CHALK, anchor="ms")
    for v, s in yticks:
        d.line((x0 - 12, py(v), x0, py(v)), fill=CHALK + (200,), width=3)
        d.line((x0, py(v), x1, py(v)), fill=CHALK + (40,), width=1)
        d.text((x0 - 20, py(v)), s, font=ft, fill=CHALK, anchor="rm")
    d.text(((x0 + x1) / 2, h - 30), xlab, font=_f(40, "NotoSansJP-Bold.ttf"), fill=L.GOLD, anchor="ms")
    d.text((x0 + 10, y0 - 12), ylab, font=_f(40, "NotoSansJP-Bold.ttf"), fill=L.GOLD, anchor="ls")
    if line:
        v, s = line
        for xx in range(x0, x1, 30):
            d.line((xx, py(v), xx + 16, py(v)), fill=(226, 120, 90, 230), width=3)
        d.text((x1 - 10, py(v) - 12), s, font=ft, fill=(226, 120, 90), anchor="rs")
    shown = points if upto is None else points[:upto + 1]
    for pt in shown:
        name, x, y = pt[:3]
        side = pt[3] if len(pt) > 3 else None
        big = name in hi
        r = 22 if big else 15
        col = L.GOLD if big else CHALK
        cx, cy = px(x), py(y)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,), outline=(20, 20, 20, 255), width=2)
        if side == "N":
            continue
        f = _f(54 if big else 42, "NotoSansJP-Bold.ttf")
        left = side == "L" if side else cx > (x0 + x1) / 2 + 250
        d.text((cx - r - 12 if left else cx + r + 12, cy), name, font=f, fill=col, anchor="rm" if left else "lm",
               stroke_width=4, stroke_fill=(10, 30, 20))
    for x, y, txt in labels:  # 点が重なるところは、まとめて名前を書く
        d.text((px(x), py(y)), txt, font=_f(38, "NotoSansJP-Bold.ttf"), fill=CHALK, anchor="lm",
               stroke_width=4, stroke_fill=(10, 30, 20))
    return im


def name_card(name, team, lines, amount, photo=None, focus=(0.5, 0.25), w=1500, h=520, amount_note="推定年俸"):
    """監督の名刺（20本目）：写真｜名前・球団・現役と監督の実績｜推定年俸。黒板の緑"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=18, fill=BOARD, outline=(120, 150, 120, 255), width=4)
    x = 40
    if photo:
        pw = round((h - 80) * 0.82)
        ph = L.grade(L.cover(L.photo(photo), pw, h - 80, focus), "dark")
        im.paste(ph, (40, 40))
        d.rectangle((40, 40, 40 + pw, h - 40), outline=CHALK, width=3)
        x = 80 + pw
    right = 420
    avail = w - x - right - 40
    box = (x, 20, w - right, h - 20)
    put(d, (x, 120), name, fit(name, 86, avail), L.WHITE, "ls", box)
    put(d, (x, 180), team, fit(team, 40, avail, "NotoSansJP-Bold.ttf"), L.GOLD, "ls", box)
    y = 250
    for s in lines:
        put(d, (x, y), s, fit(s, 38, avail, "NotoSansJP-Bold.ttf"), CHALK, "ls", box)
        y += 58
    if y - 40 > h - 20:
        OVERFLOWS.append((name, "行が多すぎる", box))
    # 右：推定年俸
    cx = w - right / 2 - 20
    d.line((w - right - 10, 50, w - right - 10, h - 50), fill=CHALK + (120,), width=2)
    d.text((cx, 170), amount_note, font=_f(38, "NotoSansJP-Bold.ttf"), fill=CHALK, anchor="ms")
    size = 96
    while True:
        g = L.gold(amount, size=size)
        bb = g.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox()
        if bb[2] - bb[0] <= right - 40 or size <= 40:
            break
        size -= 4
    im.alpha_composite(g, (round(cx - (bb[0] + bb[2]) / 2), round(300 - (bb[1] + bb[3]) / 2)))
    return im


# ---- 21本目（球団の値段）で使う部品：紺の証書・値札の白・朱の判子 -------------------------------
NAVY = (16, 30, 60)
PAPER = (246, 241, 228)
SHU = (210, 64, 40)
NAVYBOX = (12, 24, 50, 232)


def _tag(d, x0, y0, x1, y1, fill=PAPER, outline=NAVY):
    """値札の形（左端を山形に切り、ひもの穴をあける）"""
    n = (y1 - y0) / 2
    d.polygon([(x0 + n * 0.7, y0), (x1, y0), (x1, y1), (x0 + n * 0.7, y1), (x0, y0 + n)], fill=fill, outline=outline)
    r = max(6, (y1 - y0) // 10)
    cx, cy = x0 + n * 0.75, y0 + n
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(0, 0, 0, 0), outline=outline, width=3)
    return x0 + n * 0.75 + r + 16


def price_card(buyer, seller, year, amount, lines=(), w=1560, h=520, sub="買った額"):
    """値札カード：左に年と「売った→買った」、右に大きな値札"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=16, fill=NAVYBOX, outline=PAPER + (200,), width=3)
    lw = w - 720
    box = (30, 20, lw, h - 20)
    put(d, (50, 100), year, _f(60), L.GOLD, "ls", box)
    put(d, (50, 190), f"{seller} → {buyer}", fit(f"{seller} → {buyer}", 64, lw - 80), L.WHITE, "ls", box)
    y = 270
    for s in lines:
        put(d, (50, y), s, fit(s, 40, lw - 80, "NotoSansJP-Bold.ttf"), PAPER, "ls", box)
        y += 60
    if y - 40 > h - 20:
        OVERFLOWS.append((buyer, "行が多すぎる", box))
    # 右：値札
    x0, y0, x1, y1 = w - 680, 90, w - 40, h - 90
    tx = _tag(d, x0, y0, x1, y1)
    d.text((tx, y0 + 60), sub, font=_f(38, "NotoSansJP-Bold.ttf"), fill=NAVY, anchor="ls")
    f = fit(amount, 110, x1 - tx - 30)
    d.text(((tx + x1) / 2, y1 - 60), amount, font=f, fill=SHU, anchor="ms")
    return im


def source_card(paper, date, headline, note=None, w=1500, h=420):
    """出典カード：新聞の切り抜き風。左上に「出典」、媒体と日付、見出し、右下に朱の「確認」の判子"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 切り抜きのギザギザ
    pts, step = [], 24
    for i, x in enumerate(range(0, w + 1, step)):
        pts.append((x, 6 if i % 2 else 0))
    for i, x in enumerate(range(w, -1, -step)):
        pts.append((x, h - (6 if i % 2 else 0)))
    d.polygon(pts, fill=PAPER + (250,))
    box = (20, 10, w - 20, h - 10)
    d.rectangle((40, 40, 190, 96), fill=NAVY)
    d.text((115, 80), "出典", font=_f(40, "NotoSansJP-Bold.ttf"), fill=PAPER, anchor="ms")
    put(d, (220, 82), f"{paper}　{date}", fit(f"{paper}　{date}", 46, w - 280, "NotoSansJP-Bold.ttf"), NAVY, "ls", box)
    d.line((40, 120, w - 40, 120), fill=NAVY + (160,), width=3)
    hl = f"「{headline}」"
    put(d, (60, 240), hl, fit(hl, 84, w - 360), (20, 20, 24), "ls", box)
    if note:
        put(d, (60, 330), note, fit(note, 38, w - 360, "NotoSansJP-Bold.ttf"), (80, 80, 90), "ls", box)
    # 判子
    cx, cy, r = w - 150, h - 130, 86
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=SHU + (230,), width=8)
    d.text((cx, cy + 20), "確認", font=_f(54), fill=SHU + (230,), anchor="ms")
    return im


def calc_card(lines, result, title="球界金融道の計算", w=1500, h=None):
    """自分たちの計算：式を1行ずつ、最後に答えを朱で"""
    h = h or 150 + 84 * len(lines) + 150
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=16, fill=PAPER + (245,), outline=NAVY, width=5)
    box = (20, 10, w - 20, h - 10)
    d.rectangle((0, 0, w - 1, 90), fill=NAVY)
    d.text((40, 64), title, font=_f(48, "NotoSansJP-Bold.ttf"), fill=PAPER, anchor="ls")
    y = 180
    for s in lines:
        put(d, (60, y), s, fit(s, 58, w - 120, "NotoSansJP-Bold.ttf"), NAVY, "ls", box)
        y += 84
    put(d, (w - 60, h - 50), result, fit(result, 96, w - 120), SHU, "rs", box)
    if y > h - 140:
        OVERFLOWS.append((result, "行が多すぎる", box))
    return im


def tag_timeline(items, upto=None, hi=None, w=1760, h=600):
    """値札つきの年表。items = [(年, 「売った→買った」, 額)]。上下交互に値札を下げる。
    upto 番目まで表示、hi 番目を朱で強調"""
    upto = len(items) - 1 if upto is None else upto
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=16, fill=NAVYBOX)
    y = h // 2
    d.line((40, y, w - 40, y), fill=PAPER + (220,), width=5)
    n = len(items)
    m = 150
    tw, th = min(300, (w - 2 * m) / max(1, n - 1) * 1.7), 170
    for i, (yr, who, amt) in enumerate(items):
        if i > upto:
            break
        x = m + (w - 2 * m) * i / max(1, n - 1)
        col = SHU if i == hi else L.GOLD
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=col)
        d.text((x, y + (52 if i % 2 == 0 else -28)), yr, font=_f(44), fill=PAPER, anchor="ms")
        top = i % 2 == 1
        ty0 = y + 80 if top else y - 80 - th
        ty0 = y + 80 if top else y - 80 - th
        d.line((x, y + (20 if top else -20), x, ty0 + (0 if top else th)), fill=PAPER + (160,), width=2)
        x0 = x - tw / 2
        x0 = min(max(x0, 10), w - 10 - tw)
        tx = _tag(d, x0, ty0, x0 + tw, ty0 + th, fill=PAPER + (255,) if i != hi else (255, 236, 226, 255),
                  outline=col if i == hi else NAVY)
        box = (x0, ty0, x0 + tw, ty0 + th)
        put(d, (tx, ty0 + 58), who, fit(who, 34, x0 + tw - tx - 12, "NotoSansJP-Bold.ttf"), NAVY, "ls", box)
        put(d, (tx, ty0 + th - 30), amt, fit(amt, 62, x0 + tw - tx - 12), SHU, "ls", box)
    return im


def ratio_bars(rows, w=1500, vmax=None, unit="倍"):
    """値段が売上の何倍か。rows = [(ラベル, 倍, 注, 朱か)]"""
    vmax = vmax or max(v for _, v, _, _ in rows)
    lh = 116
    im = Image.new("RGBA", (w, lh * len(rows) + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, im.height - 1), radius=14, fill=NAVYBOX)
    lab_w = 460
    for i, (lab, v, sub, hi) in enumerate(rows):
        y = 15 + i * lh
        d.text((lab_w - 24, y + 42), lab, font=fit(lab, 46, lab_w - 50, "NotoSansJP-Bold.ttf"), fill=PAPER, anchor="rm")
        d.text((lab_w - 24, y + 88), sub, font=fit(sub, 28, lab_w - 50, "NotoSansJP-Bold.ttf"), fill=(180, 186, 200), anchor="rm")
        bw = (w - lab_w - 250) * v / vmax
        col = SHU if hi else L.GOLD
        d.rectangle((lab_w, y + 22, lab_w + bw, y + 92), fill=col + (240,))
        d.text((lab_w + bw + 20, y + 58), f"約{v:g}{unit}", font=_f(58), fill=col, anchor="lm")
    return im


# ---- 22本目：白地に黒と赤の「契約書」 ---------------------------------------------------
SHEET = (252, 250, 245)
INKK = (24, 24, 28)
RED = (198, 30, 38)
GRAYK = (110, 108, 104)


def _sheet(w, h, border=True, alpha=250):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=SHEET + (alpha,))
    if border:
        d.rectangle((10, 10, w - 11, h - 11), outline=INKK, width=4)
        d.rectangle((22, 22, w - 23, h - 23), outline=INKK, width=1)
    return im, d


def clause_card(no, title, lines=(), amount=None, w=1560, h=None):
    """契約書の条文：赤い「第N条」、黒い見出し、本文、右下に赤い額"""
    h = h or 210 + 76 * len(lines) + (150 if amount else 40)
    im, d = _sheet(w, h)
    box = (30, 30, w - 30, h - 30)
    d.text((70, 120), f"第{no}条", font=_f(64), fill=RED, anchor="ls")
    put(d, (330, 120), title, fit(title, 64, w - 400), INKK, "ls", box)
    d.line((70, 150, w - 70, 150), fill=INKK, width=2)
    y = 230
    for s in lines:
        put(d, (90, y), s, fit(s, 50, w - 180, "NotoSansJP-Bold.ttf"), INKK, "ls", box)
        y += 76
    if amount:
        put(d, (w - 70, h - 60), amount, fit(amount, 104, w - 160), RED, "rs", box)
    return im


def src_sheet(paper, date, headline, note=None, w=1500, h=400):
    """出典カード（白地）：黒い「出典」、媒体と日付、見出し、赤い「確認」の判子"""
    im, d = _sheet(w, h)
    box = (30, 30, w - 30, h - 30)
    d.rectangle((50, 50, 200, 106), fill=INKK)
    d.text((125, 90), "出典", font=_f(40, "NotoSansJP-Bold.ttf"), fill=SHEET, anchor="ms")
    put(d, (230, 92), f"{paper}　{date}", fit(f"{paper}　{date}", 46, w - 290, "NotoSansJP-Bold.ttf"), INKK, "ls", box)
    hl = f"「{headline}」"
    put(d, (60, 240), hl, fit(hl, 76, w - 340), INKK, "ls", box)
    if note:
        put(d, (64, 320), note, fit(note, 38, w - 340, "NotoSansJP-Bold.ttf"), GRAYK, "ls", box)
    cx, cy, r = w - 150, h - 130, 84
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=RED, width=8)
    d.text((cx, cy + 20), "確認", font=_f(52), fill=RED, anchor="ms")
    return im


def calc_sheet(lines, result, title="球界金融道の計算", w=1500):
    """自分たちの計算（白地）：上に赤い帯、式、右下に赤い答え"""
    h = 150 + 84 * len(lines) + 150
    im, d = _sheet(w, h, border=False)
    d.rectangle((0, 0, w - 1, h - 1), outline=RED, width=5)
    d.rectangle((0, 0, w - 1, 90), fill=RED)
    d.text((40, 64), title, font=_f(48, "NotoSansJP-Bold.ttf"), fill=SHEET, anchor="ls")
    box = (20, 10, w - 20, h - 10)
    y = 180
    for s in lines:
        put(d, (60, y), s, fit(s, 58, w - 120, "NotoSansJP-Bold.ttf"), INKK, "ls", box)
        y += 84
    put(d, (w - 60, h - 50), result, fit(result, 96, w - 120), RED, "rs", box)
    return im


def big_sheet(top, bottom, w=1400, h=480):
    """大きな数字（白地）：上に黒い説明、下に赤い数字"""
    im, d = _sheet(w, h)
    box = (40, 30, w - 40, h - 30)
    put(d, (w // 2, 150), top, fit(top, 60, w - 140, "NotoSansJP-Bold.ttf"), INKK, "ms", box)
    put(d, (w // 2, h - 90), bottom, fit(bottom, 150, w - 140), RED, "ms", box)
    return im


def list_sheet(items, size=64, w=1400):
    """箇条書き（白地、赤い四角のしるし）"""
    lh = round(size * 1.9)
    h = 80 + lh * len(items)
    im, d = _sheet(w, h)
    box = (30, 30, w - 30, h - 30)
    for i, s in enumerate(items):
        y = 60 + i * lh + lh // 2
        d.rectangle((80, y - 16, 112, y + 16), fill=RED)
        put(d, (150, y), s, fit(s, size, w - 220, "NotoSansJP-Bold.ttf"), INKK, "lm", box)
    return im


def table_sheet(header, rows, col_w, hi=None, size=46, row_h=96):
    """表（白地）：見出しは黒地に白、hi 行は赤字"""
    w = sum(col_w) + 60
    h = row_h * (len(rows) + 1) + 60
    im, d = _sheet(w, h)
    box = (30, 30, w - 30, h - 30)
    x0, y0 = 30, 30
    d.rectangle((x0, y0, w - 30, y0 + row_h), fill=INKK)
    x = x0
    for c, cw in zip(header, col_w):
        put(d, (x + cw // 2, y0 + row_h // 2), c, fit(c, size, cw - 30, "NotoSansJP-Bold.ttf"), SHEET, "mm", box)
        x += cw
    for r, row in enumerate(rows):
        y = y0 + row_h * (r + 1)
        d.line((x0, y + row_h, w - 30, y + row_h), fill=(190, 186, 178), width=2)
        col = RED if r == hi else INKK
        x = x0
        for j, (c, cw) in enumerate(zip(row, col_w)):
            put(d, (x + cw // 2, y + row_h // 2), c, fit(c, size, cw - 30, "NotoSansJP-Bold.ttf" if j == 0 else "NotoSerifJP-Black.ttf"),
                col, "mm", box)
            x += cw
    return im


def stairs(rows, upto=None, hi=None, w=1760, h=760):
    """年俸の階段。rows = [(年, 球団, 円の値, 表示)]。高さは対数（桁の違いを1枚に収める）。
    upto 段目まで表示、hi 段目を赤で強調"""
    import math
    upto = len(rows) - 1 if upto is None else upto
    im, d = _sheet(w, h)
    box = (30, 30, w - 30, h - 30)
    vals = [math.log10(v) for _, _, v, _ in rows]
    lo, top = min(vals) - 0.4, max(vals)
    n = len(rows)
    left, right, base, ceil = 70, w - 70, h - 130, 120
    sw = (right - left) / n
    for i, (yr, team, v, lab) in enumerate(rows):
        if i > upto:
            break
        y = base - (base - ceil) * (vals[i] - lo) / (top - lo)
        x0, x1 = left + i * sw, left + (i + 1) * sw
        col = RED if i == hi else INKK
        d.rectangle((x0 + 4, y, x1 - 4, base), fill=(col + (255,)) if i == hi else (60, 60, 66, 255))
        put(d, ((x0 + x1) / 2, y - 18), lab, fit(lab, 40, sw - 8), col, "ms", box)
        put(d, ((x0 + x1) / 2, base + 50), yr, fit(yr, 38, sw - 8), INKK, "ms", box)
        put(d, ((x0 + x1) / 2, base + 92), team, fit(team, 28, sw - 8, "NotoSansJP-Bold.ttf"), GRAYK, "ms", box)
    d.line((left, base, right, base), fill=INKK, width=4)
    return im


def pay_schedule(phase=2, w=1760, h=720):
    """大谷の支払い表：2024〜2043年の20本の棒。2024〜33年は200万ドル（黒）、2034〜43年は6800万ドル（赤）。
    phase 0：前半だけ、1：後半も、2：両方に説明"""
    im, d = _sheet(w, h)
    box = (30, 30, w - 30, h - 30)
    left, right, base, ceil = 80, w - 60, h - 120, 230
    n = 20
    sw = (right - left) / n
    for i in range(n):
        yr = 2024 + i
        later = i >= 10
        if later and phase < 1:
            continue
        v = 68 if later else 2
        y = base - (base - ceil) * v / 68
        x0, x1 = left + i * sw + 6, left + (i + 1) * sw - 6
        d.rectangle((x0, y, x1, base), fill=RED if later else INKK)
        if (i % 3 == 0 and i < n - 2) or i == n - 1:
            d.text(((x0 + x1) / 2, base + 46), str(yr), font=_f(30), fill=INKK, anchor="ms")
    d.line((left, base, right, base), fill=INKK, width=4)
    mid = left + sw * 5
    d.text((mid, base - 60), "毎年 200万ドル", font=_f(52), fill=INKK, anchor="ms")
    d.text((mid, base - 120), "2024〜2033年　試合に出る10年", font=_f(36, "NotoSansJP-Bold.ttf"), fill=GRAYK, anchor="ms")
    if phase >= 1:
        m2 = left + sw * 15
        d.text((m2, ceil - 50), "毎年 6800万ドル（後払い）", font=_f(52), fill=RED, anchor="ms")
        d.text((m2, ceil - 100), "2034〜2043年", font=_f(36, "NotoSansJP-Bold.ttf"), fill=GRAYK, anchor="ms")
    return im


def hbars_sheet(rows, unit="", w=1500, vmax=None):
    """横棒（白地）。rows = [(ラベル, 値, 表示, 注, 赤か)]"""
    vmax = vmax or max(r[1] for r in rows)
    lh = 120
    h = lh * len(rows) + 70
    im, d = _sheet(w, h)
    lab_w = 470
    for i, (lab, v, disp, sub, hi) in enumerate(rows):
        y = 35 + i * lh
        d.text((lab_w - 24, y + 48), lab, font=fit(lab, 46, lab_w - 70, "NotoSansJP-Bold.ttf"), fill=INKK, anchor="rm")
        if sub:
            d.text((lab_w - 24, y + 92), sub, font=fit(sub, 28, lab_w - 70, "NotoSansJP-Bold.ttf"), fill=GRAYK, anchor="rm")
        bw = (w - lab_w - 330) * v / vmax
        col = RED if hi else INKK
        d.rectangle((lab_w, y + 26, lab_w + bw, y + 96), fill=col)
        d.text((lab_w + bw + 20, y + 62), disp, font=fit(disp, 54, 300), fill=col, anchor="lm")
    return im


# ---- 23本目：黄ばんだ新聞紙にセピアとえんじ（昭和の年俸） -----------------------------------------
NEWS = (238, 228, 204)       # 生成りの新聞紙
SEPIA = (70, 48, 30)         # 墨に近いセピア
ENJI = (150, 30, 42)         # えんじ
SEPIAL = (132, 108, 82)      # 薄いセピア（注）
KRAFT = (196, 160, 112)      # 給料袋の茶封筒


def _news(w, h, border=True, alpha=248):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=NEWS + (alpha,))
    if border:
        d.rectangle((8, 8, w - 9, h - 9), outline=SEPIA, width=3)
    return im, d


def _vtext(d, x, y, s, font, fill, gap=1.04):
    """縦書き（1字ずつ下へ）。長音・括弧は回す代わりに縦向きの字に置き換える。y は先頭の字の上端"""
    rep = {"ー": "｜", "-": "｜", "（": "︵", "）": "︶", "、": "︑", "。": "︒", "〜": "≀"}
    size = font.size
    for ch in s:
        ch = rep.get(ch, ch)
        d.text((x, y + size / 2), ch, font=font, fill=fill, anchor="mm")
        y += size * gap
    return y


def midashi(cols, sub=None, date=None, w=1500, h=720, color=None):
    """新聞の見出し：右から縦書きの大見出し（cols は1列ずつ）、下に横書きの小見出し、左上に日付"""
    im, d = _news(w, h)
    color = color or ENJI
    n = len(cols)
    top, bottom = 60, h - (170 if sub else 60)
    size = min(170, int((bottom - top) / max(len(c) for c in cols) / 1.04))
    colw = size * 1.45
    x = w / 2 + (n - 1) * colw / 2
    for i, c in enumerate(cols):
        ch = (bottom - top - len(c) * size * 1.04) / 2  # 列ごとに上下の真ん中へ
        _vtext(d, x, top + max(0, ch) if i else top, c, _f(size), color if i == 0 else SEPIA)
        x -= colw
    if date:
        d.text((50, 70), date, font=_f(40, "NotoSansJP-Bold.ttf"), fill=SEPIAL, anchor="ls")
    if sub:
        d.line((40, h - 150, w - 40, h - 150), fill=SEPIA, width=3)
        put(d, (w // 2, h - 60), sub, fit(sub, 58, w - 120, "NotoSansJP-Bold.ttf"), SEPIA, "ms", (20, 20, w - 20, h - 20))
    return im


def kyuryo(name, year, rows, total, note=None, w=1180, h=760):
    """給料袋（茶封筒）：上に「給料」、名前と年、明細（rows = [(項目, 額)]）、下に えんじの合計"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 40, w - 1, h - 1), 16, fill=KRAFT + (255,))
    d.polygon([(0, 60), (w // 2, 0), (w - 1, 60)], fill=(176, 140, 94, 255))
    d.rectangle((40, 90, w - 40, h - 40), outline=SEPIA, width=3)
    d.text((w // 2, 190), "給　料", font=_f(96), fill=SEPIA, anchor="ms")
    box = (40, 90, w - 40, h - 40)
    put(d, (80, 270), f"{year}　{name}", fit(f"{year}　{name}", 52, w - 160, "NotoSansJP-Bold.ttf"), SEPIA, "ls", box)
    y = 360
    for k, v in rows:
        d.line((80, y + 22, w - 80, y + 22), fill=(150, 118, 80), width=2)
        put(d, (90, y), k, fit(k, 46, w // 2 - 100, "NotoSansJP-Bold.ttf"), SEPIA, "ls", box)
        put(d, (w - 90, y), v, fit(v, 54, w // 2 - 60), SEPIA, "rs", box)
        y += 84
    d.rectangle((80, h - 170, w - 80, h - 168), fill=SEPIA)
    put(d, (w - 90, h - 80), total, fit(total, 84, w - 200), ENJI, "rs", box)
    if note:
        put(d, (90, h - 80), note, fit(note, 34, w // 2 - 120, "NotoSansJP-Bold.ttf"), SEPIAL, "ls", box)
    return im


def kiri(paper, date, headline, note=None, w=1500, h=420, quote=True):
    """新聞の切り抜き（出典）：ギザギザの縁、媒体と日付、見出し"""
    import random
    rnd = random.Random(len(headline))
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for x in range(0, w, 30):
        pts.append((x, rnd.randint(0, 10)))
    for y in range(0, h, 30):
        pts.append((w - rnd.randint(0, 10), y))
    for x in range(w, 0, -30):
        pts.append((x, h - rnd.randint(0, 10)))
    for y in range(h, 0, -30):
        pts.append((rnd.randint(0, 10), y))
    d.polygon(pts, fill=(244, 236, 214, 252))
    box = (20, 20, w - 20, h - 20)
    d.rectangle((50, 46, 190, 100), fill=SEPIA)
    d.text((120, 86), "出典", font=_f(38, "NotoSansJP-Bold.ttf"), fill=NEWS, anchor="ms")
    put(d, (220, 88), f"{paper}　{date}", fit(f"{paper}　{date}", 44, w - 280, "NotoSansJP-Bold.ttf"), SEPIA, "ls", box)
    hl = f"「{headline}」" if quote else headline
    put(d, (60, 236), hl, fit(hl, 74, w - 120), SEPIA, "ls", box)
    d.line((60, 262, w - 60, 262), fill=SEPIAL, width=2)
    if note:
        put(d, (64, 330), note, fit(note, 38, w - 120, "NotoSansJP-Bold.ttf"), SEPIAL, "ls", box)
    return im


def soroban(lines, result, title="球界金融道の計算", w=1500):
    """計算（帳面風）：えんじの縦線2本と罫線、式、右下にえんじの答え"""
    h = 150 + 86 * len(lines) + 150
    im, d = _news(w, h, border=False)
    d.rectangle((0, 0, w - 1, h - 1), outline=SEPIA, width=4)
    d.text((50, 76), title, font=_f(48), fill=ENJI, anchor="ls")
    d.line((40, 104, w - 40, 104), fill=ENJI, width=3)
    d.line((40, 112, w - 40, 112), fill=ENJI, width=1)
    box = (20, 10, w - 20, h - 10)
    y = 186
    for s in lines:
        d.line((50, y + 22, w - 50, y + 22), fill=(205, 190, 160), width=2)
        put(d, (64, y), s, fit(s, 56, w - 130, "NotoSansJP-Bold.ttf"), SEPIA, "ls", box)
        y += 86
    put(d, (w - 60, h - 50), result, fit(result, 96, w - 120), ENJI, "rs", box)
    return im


def monosashi(rows, upto=None, w=1700, vmax=None, title=None):
    """2本のものさし：rows = [(名前, 元の額の表示, 物価で(億円), 給料で(億円) or None)]。
    1人につき上下2本の横棒（物価＝セピア、給料＝えんじ）。目盛りはものさしの刻み"""
    upto = len(rows) - 1 if upto is None else upto
    vmax = vmax or max(max(r[2], r[3] or 0) for r in rows)
    lh = 190
    top = 120 if title else 60
    h = top + lh * len(rows) + 90
    im, d = _news(w, h)
    box = (20, 20, w - 20, h - 20)
    lab_w, right = 470, w - 470
    if title:
        put(d, (w // 2, 80), title, fit(title, 48, w - 120, "NotoSansJP-Bold.ttf"), SEPIA, "ms", box)
    # ものさしの刻み（1億ごと）
    base_y = top + lh * len(rows) + 10
    sc = (right - lab_w) / vmax
    d.line((lab_w, base_y, right, base_y), fill=SEPIA, width=3)
    v = 0
    while v <= vmax + 1e-6:
        x = lab_w + v * sc
        d.line((x, base_y, x, base_y - 18), fill=SEPIA, width=3)
        d.text((x, base_y + 44), f"{v:g}億" if v else "0", font=_f(32, "NotoSansJP-Bold.ttf"), fill=SEPIAL, anchor="ms")
        v += 1
    for i, (name, orig, a, b) in enumerate(rows):
        if i > upto:
            break
        y = top + i * lh
        put(d, (lab_w - 30, y + 56), name, fit(name, 50, lab_w - 70, "NotoSansJP-Bold.ttf"), SEPIA, "rm", box)
        put(d, (lab_w - 30, y + 116), orig, fit(orig, 34, lab_w - 70, "NotoSansJP-Bold.ttf"), SEPIAL, "rm", box)
        d.rectangle((lab_w, y + 28, lab_w + a * sc, y + 82), fill=SEPIA)
        t = f"物価で {yen(a)}"
        d.text((lab_w + a * sc + 16, y + 56), t, font=fit(t, 40, 400), fill=SEPIA, anchor="lm")
        if b:
            d.rectangle((lab_w, y + 96, lab_w + b * sc, y + 150), fill=ENJI)
            t = f"給料で {yen(b)}"
            d.text((lab_w + b * sc + 16, y + 124), t, font=fit(t, 40, 400), fill=ENJI, anchor="lm")
    return im


def yen(oku):
    """億円の数（1.12 など）を「約1億1200万円」に"""
    man = round(oku * 10000 / 100) * 100
    o, m = divmod(int(man), 10000)
    if o and m:
        return f"約{o}億{m}万円"
    if o:
        return f"約{o}億円"
    return f"約{m}万円"


def nenpyo(events, upto=None, hi=None, w=1760, h=640, y0=1935, y1=1990):
    """横に長い年表：events = [(年, 名前, 額の表示)]。点を打ち、上下交互にラベル。hi 番目をえんじに"""
    upto = len(events) - 1 if upto is None else upto
    im, d = _news(w, h)
    box = (20, 20, w - 20, h - 20)
    left, right, mid = 80, w - 80, h // 2 + 20
    d.line((left, mid, right, mid), fill=SEPIA, width=5)
    for yr in range(1940, y1 + 1, 10):
        x = left + (right - left) * (yr - y0) / (y1 - y0)
        d.line((x, mid - 12, x, mid + 12), fill=SEPIA, width=3)
        d.text((x, mid + 52), str(yr), font=_f(30, "NotoSansJP-Bold.ttf"), fill=SEPIAL, anchor="ms")
    for i, (yr, name, lab) in enumerate(events):
        if i > upto:
            break
        x = left + (right - left) * (yr - y0) / (y1 - y0)
        col = ENJI if i == hi else SEPIA
        r = 16 if i == hi else 11
        d.ellipse((x - r, mid - r, x + r, mid + r), fill=col)
        up = i % 2 == 0
        ly = mid - 80 if up else mid + 110
        d.line((x, mid - r if up else mid + r, x, ly + (10 if up else -50)), fill=col, width=2)
        put(d, (x, ly - 60 if up else ly + 10), name, fit(name, 44, 290, "NotoSansJP-Bold.ttf"), col, "ms", box)
        put(d, (x, ly if up else ly + 76), lab, fit(lab, 58, 290), col, "ms", box)
    return im
