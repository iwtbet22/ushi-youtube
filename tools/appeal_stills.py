"""収益化の再審査請求（2026-12）の説明動画に使う静止画を作る（1920x1080）。

  python3 tools/appeal_stills.py   → output/appeal/01_title.png ...

各回の確認用動画（output/epXX_preview.mp4）から場面を切り出し、
調べものの記録（script/ep27_research.md）と制作記録の数を並べる。
"""
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output" / "appeal"
OUT.mkdir(parents=True, exist_ok=True)
FONT = ROOT / "assets" / "fonts"
W, H = 1920, 1080
BG, INK, SUB, ACC = (246, 242, 232), (28, 30, 36), (96, 100, 110), (176, 40, 36)


def f(size, bold=True):
    return ImageFont.truetype(str(FONT / ("NotoSansJP-Black.ttf" if bold else "NotoSansJP-Bold.ttf")), size)


def frame(ep, k, n=7):
    """確認用動画の、長さの k/n の位置の1枚"""
    src = ROOT / "output" / f"ep{ep}_preview.mp4"
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                       "-of", "csv=p=0", str(src)]).decode())
    dst = OUT / f"_f{ep}_{k}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(int(d * k / n)), "-i", str(src),
                    "-frames:v", "1", str(dst)], check=True)
    return Image.open(dst).convert("RGB")


def canvas(title):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 16), fill=ACC)
    d.text((80, 70), title, font=f(64), fill=INK)
    return im, d


def grid(cells, title, path, cols=3):
    """cells = [(画像, 説明)]"""
    im, d = canvas(title)
    rows = (len(cells) + cols - 1) // cols
    gw, top = 560, 190
    gh = gw * 9 // 16
    gx = (W - cols * gw - (cols - 1) * 40) // 2
    for i, (pic, cap) in enumerate(cells):
        x = gx + (i % cols) * (gw + 40)
        y = top + (i // cols) * (gh + 110)
        im.paste(pic.resize((gw, gh), Image.LANCZOS), (x, y))
        d.rectangle((x, y, x + gw, y + gh), outline=(180, 176, 168), width=2)
        d.text((x + gw / 2, y + gh + 46), cap, font=f(40), fill=INK, anchor="mm")
    im.save(OUT / path)


# 1 表紙
im, d = canvas("")
d.text((W / 2, 420), "球界金融道", font=f(150), fill=INK, anchor="mm")
d.text((W / 2, 600), "チャンネルの作り方について", font=f(80, False), fill=SUB, anchor="mm")
d.text((W / 2, 760), "プロ野球のお金を、出どころまで確かめて答え合わせする", font=f(52, False), fill=INK, anchor="mm")
im.save(OUT / "01_title.png")

# 2 回ごとに題材・図・色を変えている
grid([(frame(21, 1), "球団の値段（年表・値札）"), (frame(22, 3), "大谷翔平の契約（年俸の柱）"),
      (frame(23, 4), "昭和のスター（当時の新聞）"), (frame(24, 3), "お金の90年史（10の層）"),
      (frame(25, 2), "現役ドラフト（選手カード）"), (frame(27, 5), "佐藤輝明（帳簿と計算式）")],
     "回ごとに、題材に合わせて図の形と色を変えています", "02_variety.png")

# 3 独自の計算
grid([(frame(21, 3), "球団を買った額を足し合わせる"), (frame(22, 1), "後払いの割合を出す"),
      (frame(23, 2), "昔の契約金を今の給料に直す"), (frame(22, 5), "収入を日本の平均年俸と比べる")],
     "報道の数字をそのまま読まず、毎回自分たちで計算しています", "03_calc.png", cols=2)

# 4 調べものの記録（27本目の実物から）
im, d = canvas("1本ごとに、出典と確かさを記録してから台本を書きます")
rows = [("事実", "出典", "確かさ"),
        ("カブスと6年1億2000万ドル", "ESPN・MLB Trade Rumors ほか", "○"),
        ("年ごとの額 800万→2400万ドル", "AP通信（スポーツ報知）", "○"),
        ("2026年 打率.306 39本 106打点", "NPB 公式記録で確認", "◎"),
        ("阪神への譲渡金 1987万5000ドル", "規則から自分で計算・報道と照合", "◎"),
        ("12球団の年俸総額と比べて4位相当", "選手会の調べ・中日スポーツ", "○"),
        ("「阪神は差し引き60億円超のプラス」", "1社の見立てだけ", "△ 使わない")]
y = 200
for i, (a, b, c) in enumerate(rows):
    if i:
        d.line((80, y - 6, W - 80, y - 6), fill=(214, 208, 196), width=2)
    fn = f(40) if i == 0 else f(44, False)
    col = SUB if i == 0 else INK
    d.text((100, y + 50), a, font=fn, fill=col, anchor="lm")
    d.text((1000, y + 50), b, font=f(38, False) if i else fn, fill=col, anchor="lm")
    d.text((1800, y + 50), c, font=fn, fill=ACC if "使わない" in c else col, anchor="rm")
    y += 110
d.text((100, H - 70), "◎ 公式の記録　○ 大手の報道で一致　△ 1社だけ（使わないか、出どころを明記）", font=f(34, False), fill=SUB)
im.save(OUT / "04_research.png")

# 5 残している記録
n_research = len({q.name.split("_")[0] for pat in ("ep*_research.md", "ep*_factcheck.md") for q in (ROOT / "script").glob(pat)})
n_script = len(list((ROOT / "script").glob("*_narration.txt")))
n_yomi = sum(1 for _ in open(ROOT / "script" / "yomi.tsv")) - 1
im, d = canvas("制作の記録を、1本ごとにすべて残しています")
items = [(f"{n_research}本", "調べものと出典・確かさの記録"), (f"{n_script}本", "台本"),
         (f"{n_yomi}語", "人名・地名の読みの確認表（出典つき）"), ("19本目から", "依頼と直しの記録（日付つき）")]
for i, (num, cap) in enumerate(items):
    y = 250 + i * 190
    d.text((660, y + 60), num, font=f(100), fill=ACC, anchor="rm")
    d.text((720, y + 60), cap, font=f(60, False), fill=INK, anchor="lm")
im.save(OUT / "05_records.png")

# 6 締め
im, d = canvas("")
d.text((W / 2, 440), "1本ずつ調べて、確かめて、作っています", font=f(84), fill=INK, anchor="mm")
d.text((W / 2, 620), "再審査を、よろしくお願いいたします", font=f(64, False), fill=SUB, anchor="mm")
im.save(OUT / "06_end.png")

for p in OUT.glob("_f*.png"):
    p.unlink()
print("ok", sorted(p.name for p in OUT.glob("*.png")))
