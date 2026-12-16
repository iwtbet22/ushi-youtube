"""収益化の再審査請求（2026-12）の説明動画に使う静止画を作る（1920x1080）。

  python3 tools/appeal_stills.py   → output/appeal/01_title.png ...

公開済みの回（巨人の回＝19本目まで）だけを使う。場面は各回の静止画（film.py epXX --qa の output/qa_epXX/）から取る。
台本は script/appeal_2026-12.md。
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output" / "appeal"
OUT.mkdir(parents=True, exist_ok=True)
for old in OUT.glob("*.png"):
    old.unlink()
FONT = ROOT / "assets" / "fonts"
W, H = 1920, 1080
BG, INK, SUB, ACC = (246, 242, 232), (28, 30, 36), (96, 100, 110), (176, 40, 36)

# 公開済みの回の場面（qa の静止画）。(回, ファイル, 説明)
VARIETY = [
    ("ep11", "015_01.png", "球界再編：球団が売られた年"),
    ("ep15", "030_03.png", "阪神：決算から見る稼ぎ方"),
    ("ep16", "034_01.png", "ソフトバンク：育成にかけるお金"),
    ("ep17", "034_03.png", "現役ドラフト：移った選手のその後"),
    ("ep18", "000_00.png", "戦力外：166人のその後"),
    ("ep19", "021_02.png", "巨人：お金で強さを買えたか"),
]
# 12月後半に公開する回（予約済み）。確認用動画の長さの k/7 の位置
NEXT = [("21", 1, "球団の値段"), ("22", 3, "大谷翔平の契約"), ("27", 5, "佐藤輝明の191億円")]


def f(size, bold=True):
    return ImageFont.truetype(str(FONT / ("NotoSansJP-Black.ttf" if bold else "NotoSansJP-Bold.ttf")), size)


def canvas(title=""):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 16), fill=ACC)
    if title:
        d.text((80, 70), title, font=f(64), fill=INK)
    return im, d


def lines(d, rows, y0, size=60, gap=120, x=W / 2, anchor="mm"):
    for i, (s, col) in enumerate(rows):
        d.text((x, y0 + i * gap), s, font=f(size, False), fill=col, anchor=anchor)


# 1 表紙
im, d = canvas()
d.text((W / 2, 430), "球界金融道", font=f(150), fill=INK, anchor="mm")
d.text((W / 2, 620), "チャンネルの作り方について", font=f(80, False), fill=SUB, anchor="mm")
im.save(OUT / "01_title.png")

# 2 なぜ作っているか
im, d = canvas("このチャンネルを作っている理由")
# 文は個人の事情を含むので、リポジトリの外（output/appeal_private/why.txt、1行ずつ）から読む
why = ROOT / "output" / "appeal_private" / "why.txt"
rows = why.read_text().strip().splitlines() if why.exists() else ["（output/appeal_private/why.txt がない）"]
lines(d, [(s, ACC if i == len(rows) - 1 else INK) for i, s in enumerate(rows)], 300, 66, 135)
im.save(OUT / "02_why.png")



# 4 回ごとに作り分けている（公開済みの回）
im, d = canvas("形式はそろえていますが、主題は毎回ちがいます")
gw, gh, top, cols = 560, 315, 190, 3
gx = (W - cols * gw - (cols - 1) * 40) // 2
for i, (ep, fn, cap) in enumerate(VARIETY):
    pic = Image.open(ROOT / "output" / f"qa_{ep}" / fn).convert("RGB").resize((gw, gh), Image.LANCZOS)
    x, y = gx + (i % cols) * (gw + 40), top + (i // cols) * (gh + 110)
    im.paste(pic, (x, y))
    d.rectangle((x, y, x + gw, y + gh), outline=(180, 176, 168), width=2)
    d.text((x + gw / 2, y + gh + 46), cap, font=f(38), fill=INK, anchor="mm")
im.save(OUT / "03_variety.png")

# 4b 見た目も回ごとに（12月後半の回）
import subprocess  # noqa: E402
im, d = canvas("これから公開する回は、見た目も題材ごとに変えます")
gw, gh = 560, 315
gw, gh = 586, 330
gx = (W - 3 * gw - 2 * 30) // 2
for i, (ep, k, cap) in enumerate(NEXT):
    src = ROOT / "output" / f"ep{ep}_preview.mp4"
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                         "-of", "csv=p=0", str(src)]).decode())
    tmp = OUT / f"_n{ep}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(int(dur * k / 7)), "-i", str(src), "-frames:v", "1",
                    str(tmp)], check=True)
    pic = Image.open(tmp).convert("RGB").resize((gw, gh), Image.LANCZOS)
    tmp.unlink()
    x, y = gx + i * (gw + 30), 230
    im.paste(pic, (x, y))
    d.rectangle((x, y, x + gw, y + gh), outline=(180, 176, 168), width=2)
    d.text((x + gw / 2, y + gh + 50), cap, font=f(44), fill=INK, anchor="mm")
d.text((W / 2, 760), "これからは、形式だけでなく", font=f(56, False), fill=SUB, anchor="mm")
d.text((W / 2, 880), "主題に合わせて、色と図の形も変える", font=f(64), fill=INK, anchor="mm")
im.save(OUT / "05_next.png")

# 5 出典と確かさ（巨人の回の実際の記録から）
im, d = canvas("調べもの：数字ごとに出典と確かさを記録する（巨人の回）")
rows = [("事実", "出典", "確かさ"),
        ("FAで獲った選手は12球団最多の31人", "ベースボールチャンネル", "○"),
        ("2026年の観客 286万2832人", "NPB 公式", "◎"),
        ("読売の基幹7社 営業収益 2675億円", "文化通信", "○"),
        ("2012年 6選手に契約金36億円と報道", "朝日新聞（巨人側の反論も紹介）", "○"),
        ("「巨人軍の純利益3億円」", "出典を確かめられない", "× 使わない")]
y = 210
for i, (a, b, c) in enumerate(rows):
    if i:
        d.line((80, y - 6, W - 80, y - 6), fill=(214, 208, 196), width=2)
    fn = f(40) if i == 0 else f(46, False)
    col = SUB if i == 0 else INK
    d.text((100, y + 56), a, font=fn, fill=col, anchor="lm")
    d.text((1060, y + 56), b, font=f(40, False) if i else fn, fill=col, anchor="lm")
    d.text((1820, y + 56), c, font=fn, fill=ACC if "使わない" in c else col, anchor="rm")
    y += 125
d.text((100, H - 80), "◎ 公式の記録　○ 大手の報道で一致　× 出典を確かめられない数字は使わない", font=f(36, False), fill=SUB)
im.save(OUT / "04a_research.png")



# 4b 台本：直しの記録（巨人の回）
im, d = canvas("台本：下書きを読んで、作り直させる（巨人の回）")
d.rounded_rectangle((100, 200, W - 100, 560), 24, fill=(255, 255, 255), outline=(214, 208, 196), width=3)
d.text((150, 250), "依頼と直しの記録　2026-11-28", font=f(44, False), fill=SUB)
d.text((150, 340), "私：「セ・リーグ編の紹介と変わらない」", font=f(64), fill=INK)
d.text((150, 450), "→ 切り口を「巨人は、お金で強さを買えたのか」に", font=f(56, False), fill=ACC)
d.text((W / 2, 680), "最初の案：決算・親会社・東京ドーム（前の回と同じ話）", font=f(50, False), fill=SUB, anchor="mm")
d.text((W / 2, 800), "↓", font=f(60), fill=SUB, anchor="mm")
d.text((W / 2, 920), "作り直し：FAで獲った31人の答え合わせ", font=f(64), fill=INK, anchor="mm")
im.save(OUT / "04b_script.png")

# 4c 映像：全場面を静止画にして確かめる（巨人の回の実際の点検画像）
im, d = canvas("映像：全部の場面を静止画にして確かめる")
sh = Image.open(ROOT / "output" / "qa_ep19" / "sheet_03.jpg").convert("RGB")
sh = sh.resize((1760, int(sh.height * 1760 / sh.width)), Image.LANCZOS)
im.paste(sh, (80, 200))
d.text((W / 2, 200 + sh.height + 70), "巨人の回の点検画像（121場面のうちの一部）", font=f(46, False), fill=SUB, anchor="mm")
im.save(OUT / "04c_check.png")

# 4d 読み：確認表（実際の yomi.tsv から）
n_yomi = sum(1 for ln in open(ROOT / "script" / "yomi.tsv") if ln.strip() and not ln.startswith("#"))
im, d = canvas(f"読み：人名・地名の読みを出典で確かめる（{n_yomi}語）")
want = ["関内", "炭谷", "銀仁朗", "小笠原", "金子鋭"]
rows = {}
for ln in open(ROOT / "script" / "yomi.tsv"):
    c = ln.rstrip("\n").split("\t")
    if len(c) >= 3 and c[0] in want and c[0] not in rows:
        rows[c[0]] = c
y = 190
d.text((120, y), "語", font=f(40), fill=SUB); d.text((480, y), "読み", font=f(40), fill=SUB); d.text((860, y), "出典", font=f(40), fill=SUB)
for w in want:
    if w not in rows:
        continue
    y += 125
    d.line((100, y - 30, W - 100, y - 30), fill=(214, 208, 196), width=2)
    _, yomi, src = rows[w][:3]
    src = src if len(src) <= 22 else src[:21] + "…"
    d.text((120, y + 20), w, font=f(64), fill=ACC if w == "関内" else INK, anchor="lm")
    d.text((480, y + 20), yomi, font=f(56, False), fill=INK, anchor="lm")
    d.text((860, y + 20), src, font=f(44, False), fill=SUB, anchor="lm")
d.text((W / 2, H - 70), "関内は、視聴者からの指摘で直した語。そこから、この手順を始めた", font=f(44, False), fill=ACC, anchor="mm")
im.save(OUT / "04d_yomi.png")

# 4e 具体例：元の素材 → 自分の作業 → 完成（巨人の回）
im, d = canvas("具体例（巨人の回）：元の素材 → 作業 → 完成した動画")
cols = [("元の素材", ["NPB の公式記録", "各社の報道", "FA選手の一覧", "写真（コモンズ）"]),
        ("作業", ["31人を照らし合わせ", "出た選手も調べる", "問いを立てる", "台本・図を点検"])]
for i, (hd, items) in enumerate(cols):
    x = 60 + i * 600
    d.rounded_rectangle((x, 200, x + 540, 880), 24, fill=(255, 255, 255), outline=(214, 208, 196), width=3)
    d.text((x + 270, 280), hd, font=f(60), fill=ACC, anchor="mm")
    for k, t in enumerate(items):
        d.text((x + 270, 420 + k * 120), t, font=f(48, False), fill=INK, anchor="mm")
    d.text((x + 570, 540), "→", font=f(64), fill=SUB, anchor="mm")
fr = Image.open(ROOT / "output" / "qa_ep19" / "017_00.png").convert("RGB").resize((640, 360), Image.LANCZOS)
im.paste(fr, (1240, 360))
d.text((1560, 280), "完成", font=f(60), fill=ACC, anchor="mm")
d.text((1560, 790), "本編の場面（31人の答え合わせ）", font=f(40, False), fill=SUB, anchor="mm")
im.save(OUT / "04e_example.png")

# 7 締め
im, d = canvas()
d.text((W / 2, 400), "1本ずつ調べて、確かめて、作っています", font=f(84), fill=INK, anchor="mm")
d.text((W / 2, 560), "収益は、発信の幅を広げるために", font=f(64, False), fill=SUB, anchor="mm")
d.text((W / 2, 720), "再審査を、よろしくお願いいたします", font=f(64, False), fill=SUB, anchor="mm")
im.save(OUT / "06_end.png")
print("ok", sorted(p.name for p in OUT.glob("*.png")))
