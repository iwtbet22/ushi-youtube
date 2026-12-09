"""25本目「現役ドラフト2026 移籍した12人の年俸と成績」全編（急ぎの回）。

台本は script/ep25_narration.txt をそのまま読み込む（文の食い違いが起きないように）。事実と出典は script/ep25_research.md。
編集のきまりは23本目までの形（箱の字幕、声の速さ +0%、左上ラベルなし）。
見た目の方針（CLAUDE.md「収益化を守るために」）：ep23 の新聞紙・ep24 の墨と変え、明るい白い紙に12球団の色。
主な図は「移籍の地図」（実質トレード3組と、3球団のひと回り2つ）と、選手ごとの「選手カード」（1軍・2軍・通算・年俸の4段）。
選手の写真は使わない（ライセンスの確かな写真がそろわないため）。
"""
import re
from functools import partial as P
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import charts as C
import look as L
import news as N
import ep05
from ep04 import _arrange
from ep05 import G
from ep06 import check_unique
from film import E, S
import film

film.style(rate="+8%", vignette=0.22)  # 白い紙なので、四すみを暗くしすぎない
film.TAIL = 0.24  # 公開した版（12/9）はこの声で書き出した。ユーザーの判断で書き出し直しはしない（research.md）

ROOT = Path(__file__).resolve().parent.parent
TXT = (ROOT / "script" / "ep25_narration.txt").read_text(encoding="utf-8")

INK = (34, 38, 48)
SUB = (110, 116, 128)
LINE = (214, 218, 226)
ACC = (214, 60, 46)      # この回の差し色（朱）
PAPERC = (248, 247, 243)

TEAM = {  # (表示名, 色, 字の色)
    "巨人": ("巨人", (236, 110, 0), (255, 255, 255)), "ヤクルト": ("ヤクルト", (0, 132, 86), (255, 255, 255)),
    "DeNA": ("DeNA", (0, 104, 190), (255, 255, 255)), "中日": ("中日", (0, 58, 140), (255, 255, 255)),
    "阪神": ("阪神", (246, 196, 0), (30, 30, 30)), "広島": ("広島", (204, 24, 34), (255, 255, 255)),
    "日本ハム": ("日本ハム", (60, 120, 180), (255, 255, 255)), "楽天": ("楽天", (134, 0, 36), (255, 255, 255)),
    "西武": ("西武", (16, 44, 104), (255, 255, 255)), "ロッテ": ("ロッテ", (28, 28, 32), (255, 255, 255)),
    "オリックス": ("オリックス", (176, 150, 70), (255, 255, 255)), "ソフトバンク": ("ソフトバンク", (250, 200, 30), (30, 30, 30)),
}


def F(size, name="NotoSansJP-Black.ttf"):
    return L.font(name, size)


def tw(d, s, f):
    return d.textlength(s, font=f)


# ---- 背景：明るい紙（方眼のうすい線） ------------------------------------------------------
def board(seed=0, tint=(1.0, 1.0, 1.0)):
    pw, ph = round(N.W * 1.18), round(N.H * 1.18)
    rng = np.random.default_rng(seed)
    g = rng.random((9, 16)).astype(np.float32)
    m = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((pw, ph), Image.BICUBIC), np.float32) / 255
    base = np.array(PAPERC, np.float32)
    rgb = np.stack([(base[0] - 6 + m * 8) * tint[0], (base[1] - 6 + m * 8) * tint[1], (base[2] - 6 + m * 8) * tint[2]], -1)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for x in range(0, pw, 56):
        d.line((x, 0, x, ph), fill=(232, 233, 236), width=1)
    for y in range(0, ph, 56):
        d.line((0, y, pw, y), fill=(232, 233, 236), width=1)
    return N._grain(im, 4, seed)


_SEED = [2500]


def BG(*items, tint=(1.0, 1.0, 1.0)):
    _SEED[0] += 1
    base = P(board, _SEED[0], tint)
    return G(*items, base=base) if items else base


def ink(s, size, color=INK, name="ZenKakuGothicNew-Black.ttf"):
    return L.text(s, name, size, color, 0, (0, 0, 0), False)


def INKT(s, size, i, color=INK, y=440, until="same", **k):
    return E(P(ink, s, size, color), 960, y, at=i, until=i if until == "same" else until,
             anim=k.pop("anim", "rise"), sfx=k.pop("sfx", None), **k)


def pill(s, color, fg=(255, 255, 255), size=40, padx=26, pady=12):
    f = F(size)
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    w = int(tw(d0, s, f)) + padx * 2
    h = size + pady * 2 + 6
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=color + (255,))
    d.text((w / 2, h / 2), s, font=f, fill=fg, anchor="mm")
    return im


def sheet(w, h, r=26):
    """白いカード（影つき）"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((10, 14, w - 4, h - 2), radius=r, fill=(0, 0, 0, 60))
    from PIL import ImageFilter
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 14, h - 16), radius=r, fill=(255, 255, 255, 255), outline=LINE, width=2)
    return im


# ---- 選手カード（1600x780。背景の上に、そのままの大きさで置く） ------------------------------------
CW, CH = 1600, 780
CX0, CY0 = 960 - CW // 2, 430 - CH // 2      # 画面の上での左上
ROW_Y = [230, 360, 490, 620]                   # カードの中での行の上端
ROW_H = 118


def card(p):
    im = sheet(CW, CH)
    d = ImageDraw.Draw(im)
    fn, fc, ff = TEAM[p["from"]]
    tn, tc, tf = TEAM[p["to"]]
    # 上の帯：元の球団 → 新しい球団
    d.rounded_rectangle((0, 0, CW - 14, 150), radius=26, fill=tc + (255,))
    d.rectangle((0, 120, CW - 14, 150), fill=tc + (255,))
    d.rounded_rectangle((0, 0, 560, 150), radius=26, fill=fc + (255,))
    d.rectangle((520, 0, 560, 150), fill=fc + (255,))
    d.polygon([(560, 0), (620, 75), (560, 150)], fill=fc + (255,))
    d.text((290, 75), f"{fn}から", font=F(54), fill=ff, anchor="mm")
    d.text((640 + (CW - 14 - 640) / 2, 75), f"{tn}へ", font=F(66), fill=tf, anchor="mm")
    # 左の列：名前とプロフィール
    d.text((48, 232), p["name"], font=F(74, "ZenKakuGothicNew-Black.ttf"), fill=INK, anchor="ls")
    d.text((50, 272), p["kana"], font=F(30, "NotoSansJP-Bold.ttf"), fill=SUB, anchor="ls")
    y = 330
    for s in p["prof"]:
        fs = 34
        while fs > 22 and tw(d, s, F(fs, "NotoSansJP-Bold.ttf")) > 570:
            fs -= 1
        d.text((50, y), s, font=F(fs, "NotoSansJP-Bold.ttf"), fill=INK, anchor="ls")
        y += 54
    y += 10
    for s in p["tags"]:
        f = F(32)
        w = tw(d, s, f) + 40
        d.rounded_rectangle((50, y - 38, 50 + w, y + 10), radius=24, fill=(255, 236, 230), outline=ACC, width=2)
        d.text((70, y - 14), s, font=f, fill=ACC, anchor="lm")
        y += 64
    # 右の表：1軍・2軍・通算・年俸
    x0 = 640
    labels = ["今季 1軍", "今季 2軍", "1軍 通算", "年俸（推定）"]
    vals = [p["ichi"], p["ni"], p["tsu"], None]
    for k, (lab, v) in enumerate(zip(labels, vals)):
        y0 = ROW_Y[k]
        d.rounded_rectangle((x0, y0, CW - 40, y0 + ROW_H - 10), radius=16, fill=(244, 245, 248))
        d.text((x0 + 28, y0 + (ROW_H - 10) / 2), lab, font=F(34, "NotoSansJP-Bold.ttf"), fill=SUB, anchor="lm")
        if v is not None:
            d.text((x0 + 250, y0 + (ROW_H - 10) / 2), v, font=F(44), fill=INK, anchor="lm")
    a, b = p["pay"]
    diff = b - a
    y0 = ROW_Y[3]
    cy = y0 + (ROW_H - 10) / 2
    s = "据え置き" if diff == 0 else (f"+{man(diff)}" if diff > 0 else f"−{man(-diff)}")
    col = (40, 120, 70) if diff > 0 else (ACC if diff < 0 else SUB)
    k = 1.0
    while True:
        fa, fb, fd = F(int(42 * k)), F(int(56 * k)), F(int(36 * k))
        xa = x0 + 230 + tw(d, man(a), fa) + int(20 * k)
        xb = xa + int(64 * k)
        xc = xb + tw(d, man(b), fb) + int(22 * k)
        if xc + tw(d, s, fd) <= CW - 64 or k < 0.7:
            break
        k -= 0.04
    d.text((x0 + 230, cy), man(a), font=fa, fill=SUB, anchor="lm")
    d.text((xa, cy), "→", font=fa, fill=SUB, anchor="lm")
    d.text((xb, cy), man(b), font=fb, fill=INK, anchor="lm")
    d.text((xc, cy + 4), s, font=fd, fill=col, anchor="lm")
    d.text((CW - 40, CH - 34), "成績：NPB　年俸：今季 日刊スポーツ／来季 スポーツ報知（推定）", font=F(24, "NotoSansJP-Bold.ttf"),
           fill=SUB, anchor="rs")
    return im


def man(v):
    """万円の表示"""
    if v >= 10000:
        o, r = divmod(v, 10000)
        return f"{o}億{r}万円" if r else f"{o}億円"
    return f"{v}万円"


def mark(k):
    """表の行を囲む朱の枠"""
    w, h = CW - 40 - 640 + 16, ROW_H - 10 + 16
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((3, 3, w - 4, h - 4), radius=20, outline=ACC + (255,), width=6)
    return im


def MARK(k, i, until):
    return E(P(mark, k), CX0 + 640 - 8, CY0 + ROW_Y[k] - 8, at=i, until=until, anchor="tl", anim="fade")


# ---- 12人のデータ（NPB の個人年度別成績・ファーム成績。年俸は推定） ------------------------------
PL = {
    "仲地": dict(name="仲地 礼亜", kana="なかち れいあ", frm="中日", to="オリックス",
               prof=["投手　右投右打　25歳", "嘉手納高 → 沖縄大", "2022年 ドラフト1位"], tags=["最速152キロ", "今回ただ1人のドラ1"],
               ichi="5試合 0勝0敗 防御率9.00", ni="17試合 4勝2敗 防御率2.99", tsu="16試合 2勝5敗 防御率5.59", pay=(900, 830)),
    "佐藤": dict(name="佐藤 一磨", kana="さとう かずま", frm="オリックス", to="中日",
               prof=["投手　左投左打　25歳", "横浜隼人高", "2019年 育成ドラフト1位"], tags=["190センチの左腕", "育成から支配下"],
               ichi="7試合 0勝1敗 防御率9.00", ni="17試合 4勝2敗 防御率3.72", tsu="15試合 2勝3敗 防御率6.88", pay=(800, 800)),
    "大竹": dict(name="大竹 風雅", kana="おおたけ ふうが", frm="ソフトバンク", to="日本ハム",
               prof=["投手　右投左打　27歳", "光南高 → 東北福祉大", "2021年 ドラフト5位"], tags=["最速155キロ", "ひじの手術から支配下へ"],
               ichi="6試合 自責点0 防御率0.00", ni="29試合 4勝3敗5S 防御率4.66", tsu="6試合 防御率0.00", pay=(600, 700)),
    "上川畑": dict(name="上川畑 大悟", kana="かみかわばた だいご", frm="日本ハム", to="ソフトバンク",
                prof=["内野手　右投左打　29歳", "倉敷商 → 日本大 → NTT東日本", "2021年 ドラフト9位"], tags=["二遊間を守れる", "1年目 打率.291"],
                ichi="23試合 打率.220", ni="42試合 打率.319 出塁率.428", tsu="352試合 打率.241", pay=(3900, 3400)),
    "山村": dict(name="山村 崇嘉", kana="やまむら たかよし", frm="西武", to="阪神",
               prof=["内野手　右投左打　24歳", "東海大相模高", "2020年 ドラフト3位"], tags=["森下翔太の2学年後輩", "昨季71試合"],
               ichi="29試合 打率.200 1本 6打点", ni="61試合 打率.341 3本 31打点", tsu="162試合 打率.229 9本", pay=(2300, 2000)),
    "津田": dict(name="津田 淳哉", kana="つだ じゅんや", frm="阪神", to="西武",
               prof=["投手　右投右打　25歳", "高田商 → 大阪経済大", "2023年 ドラフト6位"], tags=["今季 1軍初登板", "上がり幅 12人で最大"],
               ichi="9試合 防御率4.35", ni="38試合 3勝2敗6S 防御率1.99", tsu="9試合 防御率4.35", pay=(720, 900)),
    "泉": dict(name="泉 圭輔", kana="いずみ けいすけ", frm="巨人", to="広島",
              prof=["投手　右投右打　29歳", "金沢西高 → 金沢星稜大", "2018年 ドラフト6位（ソフトバンク）"], tags=["1軍179登板", "3球団目"],
              ichi="16試合 防御率2.45", ni="19試合 1勝2敗1S 防御率2.57", tsu="179試合 5勝5敗 28H 防御率2.93", pay=(3500, 2900)),
    "益田": dict(name="益田 武尚", kana="ますだ たけひさ", frm="広島", to="楽天",
               prof=["投手　右投右打　28歳", "嘉穂高 → 北九州市立大 → 東京ガス", "2022年 ドラフト3位"], tags=["社会人出身の右腕", "年俸アップ"],
               ichi="16試合 防御率5.09", ni="23試合 0勝1敗1S 防御率2.42", tsu="38試合 1勝0敗 3H 防御率4.93", pay=(1000, 1100)),
    "小森": dict(name="小森 航大郎", kana="こもり こうたろう", frm="楽天", to="巨人",
               prof=["内野手　右投右打　23歳", "宇部工高", "2021年 ドラフト4位（ヤクルト）"], tags=["12人で最年少", "人的補償から3球団目"],
               ichi="19試合 18打数 安打0", ni="29試合 打率.366 5本 7盗塁", tsu="56試合 打率.152 1本", pay=(850, 800)),
    "関根": dict(name="関根 大気", kana="せきね たいき", frm="DeNA", to="ヤクルト",
               prof=["外野手　左投左打　31歳", "東邦高", "2013年 ドラフト5位"], tags=["12人で最年長", "2023年 140試合"],
               ichi="7試合 打率.190", ni="74試合 打率.311 二塁打16", tsu="660試合 打率.236", pay=(4040, 3070)),
    "橋本": dict(name="橋本 星哉", kana="はしもと せいや", frm="ヤクルト", to="ロッテ",
               prof=["捕手　右投左打　26歳", "興国高 → 中央学院大", "2022年 育成ドラフト1位"], tags=["捕手の指名は2人目", "2軍で10盗塁"],
               ichi="13試合 打率.143", ni="73試合 打率.295 4本 33打点", tsu="29試合 打率.129", pay=(650, 660)),
    "廣畑": dict(name="廣畑 敦也", kana="ひろはた あつや", frm="ロッテ", to="DeNA",
               prof=["投手　右投右打　29歳", "玉野光南高 → 帝京大 → 三菱自動車倉敷", "2021年 ドラフト3位"], tags=["1年目に30登板"],
               ichi="4試合 防御率9.00", ni="18試合 1勝2敗 防御率4.83", tsu="58試合 1勝3敗1S 防御率5.30", pay=(1300, 1000)),
}
for _p in PL.values():
    _p["from"] = _p.pop("frm")

ORDER = ["仲地", "佐藤", "大竹", "上川畑", "山村", "津田", "泉", "益田", "小森", "関根", "橋本", "廣畑"]


# ---- 移籍の地図 ------------------------------------------------------------------------------
GROUPS = [["中日", "オリックス"], ["日本ハム", "ソフトバンク"], ["阪神", "西武"], ["巨人", "広島", "楽天"], ["DeNA", "ヤクルト", "ロッテ"]]
WHO = {("オリックス", "中日"): "仲地", ("中日", "オリックス"): "佐藤", ("日本ハム", "ソフトバンク"): "大竹",
       ("ソフトバンク", "日本ハム"): "上川畑", ("阪神", "西武"): "山村", ("西武", "阪神"): "津田",
       ("広島", "巨人"): "泉", ("楽天", "広島"): "益田", ("巨人", "楽天"): "小森",
       ("ヤクルト", "DeNA"): "関根", ("ロッテ", "ヤクルト"): "橋本", ("DeNA", "ロッテ"): "廣畑"}  # (取った球団, 出した球団)


def _arrow(d, a, b, col, w=8, shrink=70, bend=0.0):
    ax, ay = a
    bx, by = b
    vx, vy = bx - ax, by - ay
    L_ = (vx * vx + vy * vy) ** 0.5
    ux, uy = vx / L_, vy / L_
    nx, ny = -uy, ux
    ax2, ay2 = ax + ux * shrink + nx * bend, ay + uy * shrink + ny * bend
    bx2, by2 = bx - ux * shrink + nx * bend, by - uy * shrink + ny * bend
    d.line((ax2, ay2, bx2, by2), fill=col, width=w)
    hx, hy = bx2, by2
    d.polygon([(hx, hy), (hx - ux * 26 + nx * 15, hy - uy * 26 + ny * 15), (hx - ux * 26 - nx * 15, hy - uy * 26 - ny * 15)], fill=col)
    return (ax2 + bx2) / 2, (ay2 + by2) / 2


def route_map(hi=None, names=True, w=1760, h=760):
    """hi = GROUPS の番号（その組だけ濃く）。names = 矢印に選手の名前をつける"""
    im = sheet(w, h)
    d = ImageDraw.Draw(im)
    cols = [120, 370, 620, 960, 1430]
    for gi, g in enumerate(GROUPS):
        on = hi is None or hi == gi
        a = 255 if on else 70
        cx = cols[gi]
        if len(g) == 2:
            pos = {g[0]: (cx, 200), g[1]: (cx, 560)}
        else:
            pos = {g[0]: (cx, 180), g[1]: (cx + 150, 540), g[2]: (cx - 150, 540)}
        # 矢印は「出した球団 → 取った球団」（選手の動き）
        for (to, frm), who in WHO.items():
            if to in g and frm in g:
                bend = 22 if len(g) == 2 else 0
                if len(g) == 2 and g.index(frm) == 1:
                    bend = -22
                mx, my = _arrow(d, pos[frm], pos[to], (90, 96, 110, a), 7, 78, bend)
                if names:
                    f = F(30)
                    off = (-62 if bend < 0 else 62) if len(g) == 2 else 0
                    if len(g) == 2:
                        tx, ty = mx + off, my
                    else:  # 三角の外側へ寄せる
                        gx, gy = cx, (180 + 540 + 540) / 3
                        vx, vy = mx - gx, my - gy
                        nn = max(1.0, (vx * vx + vy * vy) ** 0.5)
                        tx, ty = mx + vx / nn * 58, my + vy / nn * 58
                    d.text((tx, ty), who, font=f, fill=(INK if on else (190, 190, 196)), anchor="mm",
                           stroke_width=5, stroke_fill=(255, 255, 255))
        for t, (x, y) in pos.items():
            n, c, fg = TEAM[t]
            r = 70
            cc = c + (a,)
            d.ellipse((x - r, y - r, x + r, y + r), fill=cc)
            f = F(34 if len(n) <= 3 else 26 if len(n) <= 4 else 22)
            d.text((x, y), n, font=f, fill=fg + (a,), anchor="mm")
    d.text((w / 2 - 7, h - 70), "矢印は選手の動き（出した球団 → 取った球団）", font=F(28, "NotoSansJP-Bold.ttf"), fill=SUB, anchor="mm")
    return im


def MAP(hi=None, names=True):
    return BG((P(route_map, hi, names), 960, 430, 1760, 760))


# ---- 指名順の決め方 --------------------------------------------------------------------------
def steps(items, hi=None, w=1700, h=330):
    im = sheet(w, h)
    d = ImageDraw.Draw(im)
    n = len(items)
    bw = (w - 60 - (n - 1) * 60) / n
    for k, (top, sub) in enumerate(items):
        x0 = 30 + k * (bw + 60)
        on = hi is None or k <= hi
        fill = (255, 236, 230) if (hi == k) else ((244, 245, 248) if on else (250, 250, 251))
        d.rounded_rectangle((x0, 40, x0 + bw, h - 60), radius=20, fill=fill, outline=ACC if hi == k else LINE, width=3)
        c = INK if on else (200, 200, 205)
        d.text((x0 + bw / 2, 110), top, font=F(40), fill=c, anchor="mm")
        yy = 170
        for s in sub.split("\n"):
            d.text((x0 + bw / 2, yy), s, font=F(28, "NotoSansJP-Bold.ttf"), fill=SUB if on else (210, 210, 214), anchor="mm")
            yy += 42
        if k < n - 1:
            ax = x0 + bw + 10
            d.polygon([(ax, 150), (ax + 40, 175), (ax, 200)], fill=(ACC if on else (220, 220, 224)))
    return im


STEPS = [("予備指名", "各球団が\nほしい選手に1票"), ("1番目", "票がいちばん多い球団\n（同数はウエーバー順）"),
         ("バトン", "指名権は\n選手を取られた球団へ"), ("止まったら", "まだ指名していない\n票の多い球団へ")]


def STEPS_BG(hi):
    return BG((P(steps, STEPS, hi), 960, 300, 1700, 330))


# ---- 一覧の図 --------------------------------------------------------------------------------
def pay_rank(w=1500, h=780):
    im = sheet(w, h)
    d = ImageDraw.Draw(im)
    rows = sorted(ORDER, key=lambda k: -PL[k]["pay"][1])
    d.text((40, 52), "来季の年俸（推定）　灰色は今季", font=F(36), fill=INK, anchor="ls")
    vmax = 4200
    y = 90
    rh = (h - 120) / 12
    for k in rows:
        a, b = PL[k]["pay"]
        n, c, _ = TEAM[PL[k]["to"]]
        d.text((40, y + rh / 2), k, font=F(32), fill=INK, anchor="lm")
        x0 = 200
        L_ = w - 200 - 300
        d.rectangle((x0, y + 8, x0 + L_ * a / vmax, y + rh - 8), fill=(222, 224, 230))
        d.rectangle((x0, y + 14, x0 + L_ * b / vmax, y + rh - 14), fill=c)
        diff = b - a
        s = "±0" if diff == 0 else (f"+{diff}" if diff > 0 else f"−{-diff}")
        d.text((x0 + L_ * max(a, b) / vmax + 16, y + rh / 2), f"{man(b)}（{s}）", font=F(28), fill=INK, anchor="lm")
        y += rh
    return im


def farm_table(w=1640, h=640):
    im = sheet(w, h)
    d = ImageDraw.Draw(im)
    d.text((40, 60), "今季の2軍で", font=F(40), fill=INK, anchor="ls")
    left = [("小森", ".366", "29試合 5本"), ("山村", ".341", "61試合 31打点"), ("上川畑", ".319", "42試合 出塁率.428"), ("関根", ".311", "74試合 二塁打16")]
    right = [("津田", "1.99", "38試合 6S"), ("益田", "2.42", "23試合"), ("泉", "2.57", "19試合"), ("仲地", "2.99", "17試合 80三振")]
    for x, title, rows in [(40, "打率 3割をこえた打者", left), (w // 2 + 10, "防御率2点台までの投手", right)]:
        d.text((x, 130), title, font=F(34, "NotoSansJP-Bold.ttf"), fill=SUB, anchor="ls")
        y = 160
        for n, v, s in rows:
            d.rounded_rectangle((x, y, x + w // 2 - 80, y + 100), radius=16, fill=(244, 245, 248))
            d.text((x + 24, y + 50), n, font=F(40), fill=INK, anchor="lm")
            d.text((x + 230, y + 50), v, font=F(56), fill=ACC, anchor="lm")
            d.text((x + 420, y + 52), s, font=F(28, "NotoSansJP-Bold.ttf"), fill=SUB, anchor="lm")
            y += 112
    d.text((w - 40, h - 40), "NPB ファーム成績（2026年）", font=F(24, "NotoSansJP-Bold.ttf"), fill=SUB, anchor="rs")
    return im


def all12(w=1760, h=760):
    im = sheet(w, h)
    d = ImageDraw.Draw(im)
    cw, rh = (w - 60) / 3, (h - 60) / 4
    for k, key in enumerate(ORDER):
        p = PL[key]
        r, c = divmod(k, 3)
        x0, y0 = 30 + c * cw, 30 + r * rh
        n1, c1, _ = TEAM[p["from"]]
        n2, c2, f2 = TEAM[p["to"]]
        d.rounded_rectangle((x0 + 8, y0 + 8, x0 + cw - 8, y0 + rh - 8), radius=16, fill=(246, 247, 249), outline=LINE, width=2)
        d.rectangle((x0 + 8, y0 + 8, x0 + 22, y0 + rh - 8), fill=c2)
        d.text((x0 + 44, y0 + rh / 2 - 24), p["name"], font=F(46, "ZenKakuGothicNew-Black.ttf"), fill=INK, anchor="lm")
        d.text((x0 + 46, y0 + rh / 2 + 34), f"{n1} → {n2}", font=F(28, "NotoSansJP-Bold.ttf"), fill=SUB, anchor="lm")
    return im


def past3(w=1500, h=700):
    im = sheet(w, h)
    d = ImageDraw.Draw(im)
    d.text((44, 74), "移った先で化けた選手（過去の現役ドラフト）", font=F(38), fill=INK, anchor="ls")
    rows = [("大竹耕太郎", "ソフトバンク → 阪神", "移籍1年目に 12勝"), ("田中瑛斗", "日本ハム → 巨人", "最優秀中継ぎ（防御率1.52）"),
            ("辰見鴻之介", "楽天 → 広島", "代走で27盗塁の日本記録")]
    y = 120
    for n, mv, s in rows:
        d.rounded_rectangle((40, y, w - 54, y + 160), radius=18, fill=(244, 245, 248))
        d.text((80, y + 62), n, font=F(52, "ZenKakuGothicNew-Black.ttf"), fill=INK, anchor="lm")
        d.text((82, y + 122), mv, font=F(30, "NotoSansJP-Bold.ttf"), fill=SUB, anchor="lm")
        d.text((w - 94, y + 82), s, font=F(52), fill=ACC, anchor="rm")
        y += 185
    d.text((w - 54, h - 36), "デイリースポーツ 2026/12/9 ほか", font=F(24, "NotoSansJP-Bold.ttf"), fill=SUB, anchor="rs")
    return im


def big(top, bottom, w=1400, h=420, col=None):
    im = sheet(w, h)
    d = ImageDraw.Draw(im)
    d.text((w / 2 - 7, 120), top, font=F(44, "NotoSansJP-Bold.ttf"), fill=SUB, anchor="mm")
    d.text((w / 2 - 7, 260), bottom, font=F(120), fill=col or INK, anchor="mm")
    return im


def BIG(top, bottom, y=400, col=None):
    return BG((P(big, top, bottom, 1400, 420, col), 960, y, 1400, 420))


def chips(items, w=1500, h=200):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ps = [pill(s, c, size=52) for s, c in items]
    tot = sum(p.width for p in ps) + 40 * (len(ps) - 1)
    x = (w - tot) // 2
    for p in ps:
        im.alpha_composite(p, (x, (h - p.height) // 2))
        x += p.width + 40
    return im


# ---- 台本を読む --------------------------------------------------------------------------------
def parse():
    secs, cur = [], None
    for raw in TXT.split("\n")[7:]:
        s = raw.strip()
        if s.startswith("【"):
            cur = dict(title=s.strip("【】"), pars=[[]])
            secs.append(cur)
            continue
        if cur is None:
            continue
        if not s:
            if cur["pars"][-1]:
                cur["pars"].append([])
            continue
        if s.startswith("（"):
            continue
        cur["pars"][-1].append(s)
    for sec in secs:
        sec["pars"] = [p for p in sec["pars"] if p]
    return {s["title"]: s["pars"] for s in secs}


SEC = parse()


def find(lines, key):
    for i, s in enumerate(lines):
        if key in s:
            return i
    raise KeyError(key)


def player_scene(key, lines):
    p = PL[key]
    els = []
    rows = [("今季の1軍", 0), ("1軍では", 0), ("2軍", 1), ("通算", 2), ("年俸", 3)]
    hits = []
    for i, s in enumerate(lines):
        for k_, r in rows:
            if s.startswith(k_) or (k_ in s[:8]):
                hits.append((i, r))
                break
    for n, (i, r) in enumerate(hits):
        until = hits[n + 1][0] - 1 if n + 1 < len(hits) else i
        els.append(MARK(r, i, max(i, until)))
    sc = S(lines, BG((P(card, p), 960, 430, CW, CH)), move="in", els=els, hold=0.6)
    sc["right"] = None
    return sc


def plain_scene(lines, bg, els=(), hold=0.0, move="in"):
    return S(lines, bg, move=move, els=list(els), hold=hold)


def build():
    out = []
    # オープニング
    p = SEC["オープニング"][0]
    out.append(plain_scene(p[:2], BG(), els=[
        INKT("現役ドラフト 2026", 150, 0, INK, y=330, until=0, anim="slam", sfx="boom"),
        INKT("移籍した 12人", 110, 0, ACC, y=520, until=0),
        E(P(big, "12人の来季の年俸（推定）を足すと", "1億8160万円", 1400, 420, ACC), 960, 400, at=1, anim="zoom", sfx="boom"),
    ]))
    out.append(plain_scene(p[2:4], BG(), els=[
        E(P(chips, [("今季 1軍", INK), ("今季 2軍", (90, 96, 110)), ("1軍 通算", (60, 120, 180)), ("年俸", ACC)]), 960, 420, at=1, anim="rise"),
        INKT("2軍を見ると 話が変わる", 100, 0, ACC, y=420, until=0),
    ]))
    out.append(plain_scene(p[4:], BG(), els=[INKT("来季 化けそうな1人は？", 130, 0, ACC, y=420, anim="slam", sfx="boom")], hold=0.6))
    # 仕組みと指名順
    ps = SEC["現役ドラフトの仕組みと、指名順の決め方"]
    n0 = len(out)
    out.append(plain_scene(ps[0], BG(), els=[
        INKT("出場の機会が少ない選手を ほかの球団が指名", 66, 0, INK, y=300, until=0),
        INKT("2022年から　今年で5回目", 70, 0, ACC, y=440, until=0, sfx=None),
        INKT("各球団が 2人以上を出す", 90, 1, INK, y=320, until=1),
        E(P(C.note, "対象外：外国人、複数年契約、来季年俸5000万円以上（1人だけ1億円未満まで可）、FA権の行使経験者・資格者、育成など", 30),
          960, 520, at=1, until=1, anim="fade"),
        INKT("シーズン中にトレードで移った選手も 対象に", 66, 2, ACC, y=380, until=2),
    ]))
    p2 = ps[1]
    out[n0]["chapter"] = "現役ドラフトの仕組みと、指名順の決め方"
    out.append(S(p2[:1], BG(), move="in", els=[INKT("指名の順番は？", 150, 0, INK, y=420, anim="slam", sfx="boom")]))
    out.append(S(p2[1:3], STEPS_BG(1), move="still", els=[
        INKT("ほしい選手に 1票", 90, 0, ACC, y=640, until=0), INKT("票がいちばん多い球団が 1番目", 80, 1, ACC, y=640, until=1)]))
    out.append(S(p2[3:5], STEPS_BG(2), move="still", els=[
        INKT("取られた球団が 次を指名", 90, 0, ACC, y=640, until=1)]))
    out.append(S(p2[5:], STEPS_BG(3), move="still", els=[
        INKT("取った球団の選手は 取り返せない", 70, 1, INK, y=640, until=1),
        INKT("12球団が 1人ずつ取って 1人ずつ出す", 80, 2, ACC, y=640, until=2)]))
    p3 = ps[2]
    out.append(S(p3[:3], MAP(None, False), move="still", hold=0.5))
    out.append(S(p3[3:], MAP(None, True), move="still", els=[
        E(P(pill, "実際の指名順は 公表されていない", ACC, (255, 255, 255), 44), 960, 920 - 60, at=0, until=1, anim="rise")], hold=0.5))
    p4 = ps[3]
    out.append(S(p4, BG(), move="in", els=[
        INKT("2巡目は 不成立", 120, 0, INK, y=300, anim="slam", sfx="boom"),
        E(P(chips, [("投手 7人", ACC), ("内野手 3人", INK), ("外野手 1人", (0, 132, 86)), ("捕手 1人", (60, 120, 180))]), 960, 500, at=(0, 2), anim="rise"),
    ], hold=0.5))
    # 12人
    sections = [("中日とオリックス", 0, ["仲地", "佐藤"]), ("日本ハムとソフトバンク", 1, ["大竹", "上川畑"]), ("阪神と西武", 2, ["山村", "津田"]),
                ("巨人・広島・楽天のひと回り", 3, ["泉", "益田", "小森"]), ("DeNA・ヤクルト・ロッテのひと回り", 4, ["関根", "橋本", "廣畑"])]
    for title, gi, keys in sections:
        pars = SEC[title]
        door = S([], MAP(gi, True), move="still", hold=2.4, els=[
            E(P(pill, title, ACC, (255, 255, 255), 56), 960, 90, anim="rise", sfx="boom")])
        door["chapter"] = title
        out.append(door)
        ki = 0
        for par in pars:
            if ki < len(keys) and PL[keys[ki]]["name"].split()[0] in par[0]:
                out.append(player_scene(keys[ki], par))
                ki += 1
            else:
                out.append(S(par, MAP(gi, True), move="still", hold=0.4))
        assert ki == len(keys), title
    # 並べ直す
    pr = SEC["年俸と成績で並べ直す"]
    out.append(dict(S(pr[0], BG((P(pay_rank), 960, 430, 1500, 780)), move="still", hold=0.6), chapter="年俸と成績で並べ直す"))
    out.append(S(pr[1], BG((P(farm_table), 960, 400, 1640, 640)), move="still", els=[
        INKT("1軍と2軍の差", 90, 3, ACC, y=860 - 60, until=3)], hold=0.6))
    past = BG((P(past3), 960, 420, 1500, 700))
    out.append(S(pr[2], past, move="still", hold=0.4))
    # あなたの1人は
    pe = SEC["あなたの1人は"]
    a12 = BG((P(all12), 960, 430, 1760, 760))
    out.append(dict(S(pe[0], a12, move="still", hold=0.6), chapter="あなたの1人は"))
    end = pe[1]
    out.append(S(end, BG(), move="in", els=[
        INKT("来年のシーズンのあと 答え合わせ", 90, 0, INK, y=380, until=0),
        E(P(pill, "チャンネル登録", ACC, (255, 255, 255), 60), 960, 420, at=1, until=1, anim="slam", sfx="boom"),
        E(P(big, "次回 12月31日 夜6時", "2026年の契約更改 事件簿", 1400, 420), 960, 400, at=2, anim="zoom", sfx="boom"),
    ], hold=1.2))
    return out


SPEECH_FIX = {
    "廣畑": "ひろはた",
    "礼亜": "れいあ",
    "上川畑": "かみかわばた",
    "崇嘉": "たかよし",
    "武尚": "たけひさ",
    "航大郎": "こうたろう",
    "星哉": "せいや",
    "瑛斗": "えいと",
    "辰見鴻之介": "たつみこうのすけ",
    "水谷瞬": "水谷しゅん",
    "上がり幅": "あがり幅",
    "三振は": "さんしんは",
    "山村": "やまむら",
    "12人の中では": "12人の中でわ",
    "2024年のオフに": "2024年の、オフに",
    "見逃したくない方は": "見逃したくないかたは",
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
