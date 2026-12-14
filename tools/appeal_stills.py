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

# 3 役割の分け方
im, d = canvas("作り方（隠さずに）")
cw = (W - 240) // 2
for i, (head, col, rows) in enumerate((
        ("私が決める・直す", ACC, ["何を取り上げるか", "どの切り口で見せるか", "どの数字を使い、どれを使わないか", "出来上がりを見て直す"]),
        ("AIツールに手伝ってもらう", SUB, ["調べものの下調べ", "台本の下書き", "図や画面づくり", "ナレーション（合成音声）"]))):
    x = 80 + i * (cw + 80)
    d.rounded_rectangle((x, 200, x + cw, 960), radius=24, outline=col, width=6)
    d.text((x + cw / 2, 280), head, font=f(64), fill=col, anchor="mm")
    for k, s in enumerate(rows):
        d.text((x + 60, 430 + k * 130), "・" + s, font=f(54, False), fill=INK, anchor="lm")
im.save(OUT / "03_roles.png")

# 4 回ごとに作り分けている（公開済みの回）
im, d = canvas("毎回、題材ごとに違う問いを立てて答え合わせしています")
gw, gh, top, cols = 560, 315, 190, 3
gx = (W - cols * gw - (cols - 1) * 40) // 2
for i, (ep, fn, cap) in enumerate(VARIETY):
    pic = Image.open(ROOT / "output" / f"qa_{ep}" / fn).convert("RGB").resize((gw, gh), Image.LANCZOS)
    x, y = gx + (i % cols) * (gw + 40), top + (i // cols) * (gh + 110)
    im.paste(pic, (x, y))
    d.rectangle((x, y, x + gw, y + gh), outline=(180, 176, 168), width=2)
    d.text((x + gw / 2, y + gh + 46), cap, font=f(38), fill=INK, anchor="mm")
im.save(OUT / "04_variety.png")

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
d.text((W / 2, 760), "これまでの回は、見た目が似ていました", font=f(56, False), fill=SUB, anchor="mm")
d.text((W / 2, 880), "→ これからは、題材ごとに色と図の形を変える", font=f(64), fill=INK, anchor="mm")
im.save(OUT / "04b_next.png")

# 5 出典と確かさ（巨人の回の実際の記録から）
im, d = canvas("1本ごとに、出典と確かさを記録してから使います（巨人の回）")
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
d.text((100, H - 80), "◎ 公式の記録　○ 大手の報道で一致　1社だけ・出典不明の数字は使わない", font=f(36, False), fill=SUB)
im.save(OUT / "05_research.png")

# 6 残している記録（公開済みの回まで）
eps = {q.name.split("_")[0] for pat in ("ep*_research.md", "ep*_factcheck.md") for q in (ROOT / "script").glob(pat)}
n_research = len([e for e in eps if int(e[2:]) <= 19])
n_yomi = sum(1 for _ in open(ROOT / "script" / "yomi.tsv")) - 1
im, d = canvas("視聴者の指摘から手順を決め、記録をすべて残しています")
items = [("読み間違いの指摘", "→ 人名・地名の読みを出典で確かめる手順に"),
         (f"{n_yomi}語", "読みの確認表（出典つき）"),
         (f"{n_research}本", "調べものと出典・確かさの記録"),
         ("19本目から", "依頼と直しの記録（日付つき）")]
for i, (num, cap) in enumerate(items):
    y = 260 + i * 180
    d.text((700, y + 60), num, font=f(72 if len(num) > 6 else 100), fill=ACC, anchor="rm")
    d.text((760, y + 60), cap, font=f(54, False), fill=INK, anchor="lm")
im.save(OUT / "06_records.png")

# 7 締め
im, d = canvas()
d.text((W / 2, 400), "1本ずつ調べて、確かめて、作っています", font=f(84), fill=INK, anchor="mm")
d.text((W / 2, 560), "収益は、発信の幅を広げるために", font=f(64, False), fill=SUB, anchor="mm")
d.text((W / 2, 720), "再審査を、よろしくお願いいたします", font=f(64, False), fill=SUB, anchor="mm")
im.save(OUT / "07_end.png")
print("ok", sorted(p.name for p in OUT.glob("*.png")))
