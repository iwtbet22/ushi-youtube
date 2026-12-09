"""24本目「プロ野球のお金の90年史」全編（1時間以上）。

台本は script/ep24_narration.txt をそのまま読み込む（文を二重に持たない）。事実と出典は script/ep24_research.md。
見た目の方針（CLAUDE.md「収益化を守るために」）：墨のチャコールに、10年ごとに色の違う地層。
この回から、参考チャンネルの分析（script/analytics/reference_deep_2026-12-08.md）で決めた編集：
  - 背景は動かないチャコール。平たいカードを、文節（読点）ごとに1枚ずつ出す（画面の変化を今の約2倍に）
  - 1行の短い字幕（左下）、左上に「いま何の話か」、右上に出典、声 +10%
  - 右端に地層メーター（どこまで掘ったか、判定済みの層）
数字のカードは台本の文から自動で作り（金額・人数・割合）、層の扉・判定・写真・図は下の表で指定する。
"""
from __future__ import annotations

import re
from functools import partial as P
from pathlib import Path

import film
import look as L
import strata as T
from film import E, S

film.style()  # 12/9 ユーザー指示で、字幕・声の速さとも従来の決まりに戻した（research.md の依頼と直し）

ROOT = Path(__file__).resolve().parent.parent
TXT = (ROOT / "script" / "ep24_narration.txt").read_text(encoding="utf-8")

GRADES = ["B", "B", "S", "A", "B", "A", "A", "S", "A", "保留"]
NOTE_GRADE = ["新聞と鉄道の宣伝", "戦争とインフレ", "2リーグ・テレビ・通達", "契約金競争→ドラフト", "黒い霧と身売り",
              "テレビの巨人戦と1億円", "FA と海の向こう", "再編・スト・200億円", "球場を持つ時代", "まだ途中"]

# ---- 判定のカードの中身（台本の判定の段と同じこと） ----------------------------------------------
VERDICT = {
    0: [(None, "月給110円＝官僚の初任給の1.5倍"), (None, "大きな事件なし"), (None, "新聞社と鉄道会社の宣伝")],
    1: [(None, "インフレで給料が2年で9倍"), (None, "戦争で中断、1945年に再開"), (None, "球団は35万円とされる")],
    2: [(None, "長嶋の契約金 約1億1200万円"), (None, "テレビ中継と1枚の通達"), (None, "新聞・鉄道に映画会社、12球団")],
    3: [(None, "金田の年俸 約1億100万円"), (None, "契約金の高騰→ドラフト、黒い霧"), (None, "食品・お菓子の会社も")],
    4: [(None, "長嶋 約1億5600万円→王 約1億1800万円"), (None, "黒い霧、江川事件"), (None, "西鉄・東映が身売り")],
    5: [(None, "落合 約1億6300万円"), (None, "選手会が労働組合に"), (None, "巨人戦のテレビ、南海・阪急の譲渡")],
    6: [(None, "落合 約2億5100万円（調停）"), (None, "FA・逆指名・ポスティング"), (None, "テレビと親会社の財布が細る")],
    7: [(None, "佐々木 約7億1900万円"), (None, "合併とストライキ"), (None, "140億円・200億円、自分で稼ぐ球団へ")],
    8: [(None, "6億5000万円を超える人なし"), (None, "ポスティングの値段が決まる"), (None, "球場を持つ、配信で稼ぐ")],
    9: [(None, "田中 約9億5200万円、大谷 7億ドル"), (None, "コロナで観客が消える"), (None, "球団は稼ぐ事業に")],
}
REASON = {0: "仕組みは始まったばかり", 1: "持ち主の形は変わらず", 2: "今のお金の骨組みがそろった", 3: "ドラフトが生まれた",
          4: "お金の流れの形は同じ", 5: "テレビ・1億円・労働組合", 6: "選手のお金の流れが変わった",
          7: "持ち主・値段・稼ぎ方が変わった", 8: "2000年代の仕組みの上で動いた", 9: "仕組みが変わったかは、まだ分からない"}

# ---- 写真（どれも前の回で取り込み済み。作者とライセンスは assets/ep02/img/credits.json）。段の頭の文字列 → 写真 ----
PHOTO = {
    "始まりは、1934年": ("ep06_shoriki_1955.jpg", (0.5, 0.3), "※正力松太郎（1955年）"),
    "そして1936年2月5日": ("ep06_koshien_1928.png", (0.5, 0.5), "※甲子園球場（1928年）"),
    "ここで、1つ目の物差しです": ("ep23_kawakami_1946.jpg", (0.5, 0.25), "※1946年の川上哲治"),
    "2つ目、お金の事件。この10年に、大きな": ("ep15_hanshin_train.jpg", (0.5, 0.5), "※阪神電車"),
    "1942年、別所毅彦": ("ep23_bessho_1955.jpg", (0.5, 0.25), "※1955年の別所毅彦"),
    "再開したのは": ("ep23_korakuen_1946.jpg", (0.5, 0.5), "※1946年の後楽園球場"),
    "2つ目、お金の事件。この10年のお金の事件は、インフレ": ("ep23_kawakami_1951.jpg", (0.5, 0.25), "※1951年の川上哲治"),
    "1950年。プロ野球は": ("Chunichi_Stadium_1956.jpg", (0.5, 0.5), "※1956年の中日球場"),
    "1つ目の物差し。お金の額が": ("ep23_nagashima_1958.jpg", (0.5, 0.4), "※1958年4月の長嶋茂雄"),
    "2つ目、お金の事件。この10年には、2つの": ("Korakuen_Stadium_Nighter_1951.jpg", (0.5, 0.5), "※1951年の後楽園のナイター"),
    "3つ目、球団はだれのお金で回っていたのか。\n新聞社、鉄道会社に加えて": ("1954_Nishitetsu-Lions_1st-Pacific-League-Champion.jpg", (0.5, 0.5), "※1954年の西鉄ライオンズ"),
    "この10年のひとりは、長嶋の2年後": ("ep23_murayama_1959.jpg", (0.5, 0.25), "※1959年の村山実"),
    "1つ目の物差し、球界最高の給料。\n1961年": ("ep23_kaneda_1956.jpg", (0.5, 0.25), "※1956年の金田正一"),
    "2つ目、お金の事件。この10年の事件は、2つあります": ("Ikenaga_1965.jpg", (0.5, 0.25), "※1965年の池永正明"),
    "3つ目、球団はだれのお金で回っていたのか。\n新聞、鉄道、映画に": ("Sun_Television_20211121-1.jpg", (0.5, 0.5), "※サンテレビ（2021年）"),
    "この10年のひとりは、1967年": ("ep09_enatsu.jpg", (0.5, 0.25), "※江夏豊"),
    "2つ目、お金の事件。前の10年": ("ep23_on_1963.png", (0.5, 0.3), "※1963年の長嶋茂雄と王貞治"),
    "3つ目、球団はだれのお金で回っていたのか。\nこの10年は、球団がよく": ("ep07_seibu_laview.jpg", (0.5, 0.5), "※西武鉄道"),
    "1つ目の物差し、球界最高の給料。\n1970年": ("ep16_oh.jpg", (0.5, 0.25), "※王貞治"),
    "この10年のひとりは、江川事件": ("ep09_egawa.jpg", (0.5, 0.25), "※江川卓"),
    "3つ目の物差しから見てみましょう": ("ep23_korakuen_1984.jpg", (0.5, 0.5), "※1984年の後楽園球場（国土地理院）"),
    "1つ目の物差し、球界最高の給料。\n1984年": ("ep23_yamamoto_2013.jpg", (0.5, 0.25), "※山本浩二（2013年）"),
    "2つ目、お金の事件。この10年の事件は、選手の側": ("Tokyo_Dome_2007-12.jpg", (0.5, 0.5), "※東京ドーム（2007年）"),
    "この10年のひとりは、2人います": ("Hiromitsu_Ochiai.jpg", (0.5, 0.25), "※落合博満"),
    "1つ目の物差し、球界最高の給料。\n1990年": ("ep19_ochiai.jpg", (0.5, 0.25), "※落合博満"),
    "2つ目、お金の事件。この10年のお金の事件は、制度": ("Kazuhiro_Kiyohara_19901013.jpg", (0.5, 0.25), "※1990年の清原和博"),
    "そして、海の向こうへの道です": ("HideoNomo.png", (0.5, 0.25), "※野茂英雄"),
    "3つ目、球団はだれのお金で回っていたのか。\n1999年": ("大阪ドーム040924.jpg", (0.5, 0.5), "※大阪ドーム（2004年）"),
    "この10年のひとりは、FA で": ("ep19_kiyohara.jpg", (0.5, 0.25), "※清原和博"),
    "1つ目の物差し、球界最高の給料。\n2000年": ("face_Ichiro_Suzuki_(51007139682)_(cropped).jpg", (0.5, 0.3), "※イチロー"),
    "3つ目、球団はだれのお金で回っていたのか。ここから": ("TBS_Broadcasting_Center_20200520.jpg", (0.5, 0.5), "※TBS 放送センター"),
    "2つ目、お金の事件。2004年です": ("2004Buffaloesfans.jpg", (0.5, 0.5), "※2004年の近鉄ファン"),
    "その後の数年で": ("Fullcast_Stadium_Miyagi_050911.jpg", (0.5, 0.5), "※2005年の宮城球場"),
    "この10年は、ひとりではなく、お金の影": ("Norihiro_Nakamura__infielder_of_the_Yokohama_BayStars__at_Yokohama_Stadium.jpg", (0.5, 0.25), "※中村紀洋"),
    "3つ目の物差しから。球団は": ("YokohamaStadium_fans.jpg", (0.5, 0.5), "※横浜スタジアム"),
    "1つ目の物差し、球界最高の給料。\nここで": ("ep16_chikugo_air.jpg", (0.5, 0.5), "※ソフトバンクの筑後の施設"),
    "2つ目、お金の事件。この10年は、海の向こう": ("Tanaka_masahiro.jpg", (0.5, 0.25), "※田中将大"),
    "この10年のひとりは、ソフトバンクの千賀": ("Kodai_Senga__52801251674_.jpg", (0.5, 0.25), "※千賀滉大"),
    "2つ目、お金の事件から": ("ep07_paypay_dome.jpg", (0.5, 0.5), "※福岡のドーム"),
    "1つ目の物差し、球界最高の給料。\n2021年": ("Masahiro_Tanaka_20250319.jpg", (0.5, 0.25), "※田中将大（2025年）"),
    "3つ目、球団はだれのお金で回っていたのか。\n2021年": ("ES_CON_FIELD_HOKKAIDO_exterior_from_south_202607a.jpg", (0.5, 0.5), "※エスコンフィールド"),
    "この10年のひとりは、まだ": ("Sutter_Health_Park_view_on_an_off-day.jpg", (0.5, 0.5), "※アスレチックスの本拠地（サクラメント）"),
}

# ---- 出典（段の中に出てくる語 → 右上の出典）。先に書いたものを優先 ----
SOURCES = [
    ("物価", "内閣府 長期経済統計（消費者物価指数）／球界金融道の計算"),
    ("初任給", "朝日新聞社『値段史年表』、厚生労働省／球界金融道の計算"),
    ("通達", "国税庁 直法1-147（1954年8月10日）"),
    ("日本職業野球連盟", "デイリースポーツ 2026/4/29、NPB"),
    ("東西対抗", "NPB（2019/3/1）"),
    ("日本テレビ", "東京ドーム「東京ドームの歴史」"),
    ("6人", "日刊ゲンダイ（菅谷齊）、NPB 選手名簿"),
    ("黒い霧", "朝日・毎日・日経（1969〜70年）"),
    ("永易", "朝日・毎日・日経（1969〜70年）"),
    ("平均年俸", "日本プロ野球選手会"),
    ("視聴率", "マネーポスト（ビデオリサーチ）"),
    ("ストライキ", "しんぶん赤旗 2004/9/18、朝日新聞ほか"),
    ("合併", "日本経済新聞・朝日新聞（2004年）"),
    ("ソフトバンク", "各社の発表・報道"),
    ("ポスティング", "MLB.com、J-CAST、Number"),
    ("DeNA", "DeNA 有価証券報告書、報道"),
    ("調停", "Wikipedia「参稼報酬調停」"),
    ("年俸", "報道（額の多くは推定）"),
    ("契約金", "報道（額の多くは推定）"),
]
DEFAULT_SRC = "出典の一覧は概要欄"

# 文ごとの特別な画面（文の頭の文字列 → 要素の作り方）。なければ数字のカードを自動で
SPECIAL = {}


def sentences(par):
    """段（空行で区切られた塊）の文。画面の指示（（ ）の行）は除く"""
    return [l for l in par.split("\n") if l.strip() and not l.startswith("（")]


def parse():
    secs, cur = [], None
    for line in TXT.split("\n")[8:]:
        if line.startswith("【"):
            cur = {"title": line.strip("【】"), "pars": [[]], "marks": []}
            secs.append(cur)
            continue
        if cur is None:
            continue
        if not line.strip():
            if cur["pars"][-1]:
                cur["pars"].append([])
            continue
        if line.startswith("（"):
            if cur["pars"][-1]:
                cur["pars"].append([])
            cur["pars"][-1].append(line)  # 指示は段の頭に残す（読まない）
            continue
        cur["pars"][-1].append(line)
    for s in secs:
        s["pars"] = ["\n".join(p) for p in s["pars"] if [x for x in p if not x.startswith("（")]]
    return secs


# ---- 数字のカード ---------------------------------------------------------------------------
NUM = re.compile(r"(?:月給|月)?約?[0-9][0-9.]*(?:億[0-9]*)?(?:万[0-9]*)?(?:千)?(?:円|ドル|万人|人|パーセント|か月分|倍|球団|年分|万部)")
KEYWORDS = ["ドラフト", "FA", "フリーエージェント", "逆指名", "ポスティング", "通達", "ストライキ", "交流戦", "育成選手",
            "人的補償", "労働組合", "10年選手制度", "任意引退", "年俸調停", "黒い霧", "放映権", "広告宣伝費", "中央値"]


def _label(sent, start):
    """数字の前の言葉（読点・句点まで）をカードの見出しに"""
    head = sent[:start]
    cut = max(head.rfind("。"), head.rfind("、"))
    lab = head[cut + 1:].strip()
    lab = re.sub(r"(その|この|あの|約)$", "", lab)
    lab = re.sub(r"(は|が|で|を|に|と|も|、)$", "", lab)
    if len(lab) < 2 or lab in ("その", "これ", "それ", "月給", "月"):
        return None
    if len(lab) > 18:
        lab = "…" + lab[-17:]
    return lab or None


def _clause(sent, pos):
    return sum(1 for c in sent[:pos] if c in "、。")


def auto_cards(sent):
    """文の中の数字（なければ用語）を、言われる句の頭で出すカードに"""
    out = []
    for m in NUM.finditer(sent):
        out.append((_clause(sent, m.start()), m.group(0), _label(sent, m.start())))
    if not out:
        for k in KEYWORDS:
            j = sent.find(k)
            if j >= 0:
                out.append((_clause(sent, j), k, None))
                break
    return out[:3]


SLOTS = [120, 400, 680]  # カードを積む高さ（左の列）


def _vs(val, wide=False):
    """カードの数字の大きさ。短いほど大きく（写真の手前で止まる幅に）。写真のない場面は、もっと大きく真ん中に"""
    if wide:
        return 210 if len(val) <= 5 else (176 if len(val) <= 7 else 136)
    return 156 if len(val) <= 5 else (128 if len(val) <= 7 else 100)


def _place(active, i, h, top=None, bottom=860):
    """カードを積む高さを決める。入りきらないときは、前の文までに出たカードを消して上から積み直す
    （同じ文で出たカードは残して、その下に積む）"""
    top = SLOTS[0] if top is None else top
    y = top if not active else active[-1][0]["y"] + active[-1][0]["_h"] + 20
    if y + h <= bottom and len(active) < 3:
        return y
    keep = [(e, s) for e, s in active if (e["at"][0] if isinstance(e["at"], tuple) else e["at"]) == i]
    for e, s in active:
        if (e, s) not in keep:
            e["until"] = max(e["at"][0] if isinstance(e["at"], tuple) else e["at"], i - 1)
    # 同じ文で出たカードは、まだ画面に出ていないので、上から詰め直す
    while keep and top + sum(e["_h"] + 20 for e, _ in keep) + h > bottom:
        e, _ = keep.pop(0)
        e["until"] = (e["at"][0] if isinstance(e["at"], tuple) else e["at"]) - 1  # 入りきらないカードは出さない（数字は字幕と声にある）
    y = top
    for e, _ in keep:
        e["y"] = y
        y += e["_h"] + 20
    active[:] = keep
    return y


def build_par(par, k, label, scene_src, decade_meter=True, photo=None, hold=1.0, extra=None):
    """1段を1つのシーンに。数字のカードを左に積み、写真は右、メーターは右端"""
    lines = sentences(par)
    els = []
    active = []  # (要素, 出した文)
    wide = not photo  # 写真のない段は、カードを大きく真ん中に
    xs, anc = (910, "t") if wide else (120, "tl")
    for i, s in enumerate(lines):
        for ci, val, lab in auto_cards(s):
            if any(e["_val"] == val for e, _ in active):
                continue  # 同じ数字のカードがもう出ている
            note = "※推定" if ("推定" in s or "報じられ" in s) and ("円" in val or "ドル" in val) else None
            vs = _vs(val, wide)
            h = round(vs * 1.25) + (64 if lab else 0) + (46 if note else 0) + 30
            y = _place(active, i, h)
            e = E(P(T.card, val, lab, T.COLORS[k] if k is not None else (90, 90, 90), None, note,
                    vs), xs, y, at=(i, ci), anim="rise", anchor=anc, sfx=None)
            e["_h"] = h
            e["_val"] = val
            els.append(e)
            active.append((e, i))
    tp = topic(par)
    photos = photo or []
    centered = photos and not any("_val" in e for e in els)
    first_card = min([e["at"][0] for e in els if "_val" in e] or [len(lines)])
    first_photo = photos[0][0] if photos else len(lines)
    if tp is None and k is not None and k < 10 and first_card > 0 and first_photo > 0:
        # 写真もカードもない書き出し（「Nつ目の層」など）は、年代を大きく真ん中に
        stop = min(first_card, first_photo)
        els.append(E(P(T.big, T.DECADES[k], T.bright(T.COLORS[k], 1.6), 150), 910, 450, at=0,
                     until=stop - 1 if stop < len(lines) else None, anim="rise"))
    elif tp and tp != "判定" and not (centered and photos[0][0] == 0) and first_card > 0:
        # カードのない書き出しの文では、いま何の話かを大きく出す（左上のラベルをやめたので）
        # 写真のない段は、最初のカードが出るまで出しておく（画面が空かないように）
        els.append(E(P(T.big, tp, T.bright(T.COLORS[k], 1.6) if k is not None and k < 10 else (232, 196, 110),
                       150 if wide else 100),
                     910 if wide else 560, 450, at=0, until=first_card - 1 if first_card < len(lines) else None,
                     anim="rise"))
    for n, (at, (name, focus, cap)) in enumerate(photos):
        until = photos[n + 1][0] - 1 if n + 1 < len(photos) else None
        px = 1120 if any("_val" in e for e in els) else 570  # カードが出ない段は、写真を真ん中に
        els.append(E(P(T.photo_panel, name, focus, 600, 760, cap), px, 50, at=at, until=until, anim="fade", anchor="tl"))
    if decade_meter and k is not None and k < 10:
        els.append(E(P(T.meter, k, GRADES[:k]), 1910, 560, anim="fade", anchor="r"))
    if extra:
        els.extend(extra)
    sc = S(lines, P(T.ground, k if k is not None else -1, hash(par) % 1000, -1 if k is None else k), move="still",
           els=els, hold=hold, label=label, src=scene_src)
    sc["photos"] = [ph[0] for _, ph in photos]
    return sc


def src_for(par):
    for key, s in SOURCES:
        if key in par:
            return s
    return DEFAULT_SRC


def photo_for(par):
    """段の中で写真を出す文と写真。[(文の番号, 写真), ...]（文の頭が PHOTO の鍵と合う所から）"""
    lines = sentences(par)
    out = []
    for key, ph in PHOTO.items():
        parts = key.split("\n")
        for i, s in enumerate(lines):
            if s.startswith(parts[0]) and (len(parts) == 1 or (i + 1 < len(lines) and lines[i + 1].startswith(parts[1]))):
                out.append((i, ph))
                break
    return sorted(out, key=lambda x: x[0])


def topic(par):
    if re.match(r"[0-9０-９]+つ目の層", par):
        return None
    if par.startswith("1つ目") or "1つ目の物差し" in par[:20]:
        return "給料（今のお金で）"
    if par.startswith("2つ目"):
        return "お金の事件"
    if par.startswith("3つ目"):
        return "球団の財布"
    if "この10年のひとり" in par[:20]:
        return "この10年のひとり"
    if "の判定" in par[:20]:
        return "判定"
    return None


# ---- 特別な場面 ----------------------------------------------------------------------------
def door_scene(k, title):
    return S([], P(T.ground, k, 900 + k, k), move="still", hold=4.0, trans="fade",
             label=f"{k + 1}層目 {T.DECADES[k]}", src="", els=[
                 E(P(T.door, k, title), 960, 470, anim="zoom", sfx="boom"),
                 E(P(T.meter, k, GRADES[:k]), 1910, 560, anim="fade", anchor="r"),
             ])


def verdict_scene(par, k):
    lines = sentences(par)
    rows = VERDICT[k]
    g = GRADES[k]
    els = [
        E(P(T.verdict, k, rows, g, REASON[k], 3), 90, 120, at=0, anim="rise", anchor="tl", sfx="whoosh"),
        E(P(T.stamp, g, 280), 1560, 700, at=(0, 1) if len(lines[0]) > 12 else 0, delay=0.1, anim="slam", sfx="boom"),
        E(P(T.meter, k, GRADES[:k + 1]), 1910, 560, at=(0, 1), anim="fade", anchor="r"),
    ]
    return S(lines, P(T.ground, k, 700 + k, k), move="still", els=els, hold=3.5,
             label=f"{T.DECADES[k]}｜判定", src="判定は球界金融道の見方")


def column_scene(lines, upto, hi=None, title=None, label="", src="判定は球界金融道の見方", hold=1.5, k=None):
    gr = [(GRADES[i], NOTE_GRADE[i]) for i in range(10)]
    return S(lines, P(T.ground, 9 if k is None else k, 333, 9 if upto >= 10 else upto - 1), move="still", hold=hold,
             label=label, src=src, els=[E(P(T.column, gr, upto, hi, 1500, 720, title), 960, 485, anim="fade")])


def cards_scene(lines, cards, label, src, k=None, hold=0.0, photo=None):
    """手で決めたカード（(文, 句, 値, 見出し)）を左に積む"""
    els = []
    active = []
    wide = not photo
    for n, (i, ci, val, lab) in enumerate(cards):
        vs = _vs(val, wide)
        h = round(vs * 1.25) + (64 if lab else 0) + 30
        y = _place(active, i, h)
        e = E(P(T.card, val, lab, T.COLORS[k] if k is not None else (200, 160, 60), None, None, vs), 910 if wide else 120, y,
              at=(i, ci), until=None, anim="rise", anchor="t" if wide else "tl", sfx=None)
        e["_h"] = h
        els.append(e)
        active.append((e, i))
    if photo:
        name, focus, cap = photo
        els.append(E(P(T.photo_panel, name, focus, 600, 760, cap), 1120, 50, anim="fade", anchor="tl"))
    return S(lines, P(T.ground, k if k is not None else -1, 55 + len(lines), -1 if k is None else k), move="still",
             els=els, hold=hold, label=label, src=src)


# ---- 組み立て ------------------------------------------------------------------------------
def build():
    secs = parse()
    out = []
    for sec in secs:
        title = sec["title"]
        n0 = len(out)
        _build_section(sec, title, out)
        if len(out) > n0 and title != "オープニング":
            out[n0]["chapter"] = chapter_name(title)
    return out


def chapter_name(title):
    """概要欄のチャプターの名前"""
    m = re.match(r"(\d+)層目(?: (前半|後半))? (\S+) (.*)", title)
    if m:
        if m.group(2) == "後半":
            return f"{m.group(1)}層目 後半　{m.group(3)} {m.group(4)}"
        return f"{m.group(1)}層目 {m.group(3)}" + (" 前半" if m.group(2) else "") + f"　{m.group(4)}"
    return {"判定のしかた": "判定のしかた"}.get(title, title.split(" ")[0])


def _build_section(sec, title, out):
    if True:
        m = re.match(r"(\d+)層目(?: (前半|後半))? (\S+) (.*)", title)
        if title == "オープニング":
            p = sentences(sec["pars"][0])
            # 数字だけを1つずつ（差を見せる）→ 問い
            out.append(cards_scene(p[:2], [(0, 1, "月給110円", "1938年 巨人の新人"), (1, 1, "5216万円", "2026年 平均年俸")],
                                   "90年のお金", "日本プロ野球選手会、Wikipedia", hold=0.3))
            out.append(cards_scene(p[2:5], [(0, 1, "35万円", "1946年 ひとつの球団（とされる）"),
                                            (1, 1, "約200億円", "2004年 ひとつの球団"),
                                            (2, 1, "10年で7億ドル", "2023年 ひとりの選手")],
                                   "90年のお金", "Wikipedia（大川博の著書）、各社の発表", hold=0.3))
            out.append(S(p[5:8], P(T.ground, 9, 5, 9), move="still", label="90年のお金", src="", els=[
                E(P(T.big, "桁が、まるで違う", (255, 255, 255), 150), 960, 430, at=0, anim="slam", sfx="boom", until=1),
                E(P(T.big, "いつ変わった？", (232, 196, 110), 170), 960, 400, at=2, anim="slam", sfx="boom"),
            ]))
            out.append(S(p[8:], P(T.ground, 9, 6, 9), move="still", label="90年のお金", src="", hold=1.0, els=[
                E(P(T.column, [("", "") for _ in range(10)], 10, None, 1100, 700, "10年ずつ、10回"), 760, 495,
                  at=0, anim="fade"),
                E(P(T.big, "答えは最後に", (232, 196, 110), 90), 1600, 520, at=1, anim="rise"),
            ]))
            return
        if title == "判定のしかた":
            p = sentences(sec["pars"][0])
            c = (200, 160, 60)
            out.append(S(p[:4], P(T.ground, -1, 11, -1), move="still", label="判定のしかた", src="", els=[
                E(P(T.big, "調べるのは3つ", (232, 196, 110), 150), 960, 430, at=0, until=0, anim="rise"),
                E(P(T.chip, "1つ目　給料（今のお金で）", c, 100), 360, 170, at=1, anim="rise", anchor="tl"),
                E(P(T.chip, "2つ目　お金の事件", c, 100), 360, 390, at=2, anim="rise", anchor="tl"),
                E(P(T.chip, "3つ目　球団の財布", c, 100), 360, 610, at=3, anim="rise", anchor="tl"),
            ]))
            out.append(S(p[4:7], P(T.ground, -1, 12, -1), move="still", label="判定のしかた", src="判定は球界金融道の見方", els=[
                E(P(T.big, "10年ごとに判定", (232, 196, 110), 150), 960, 430, at=0, until=0, anim="rise"),
                E(P(T.stamp, "S", 230), 330, 420, at=(1, 0), anim="slam", sfx="boom"),
                E(P(T.stamp, "A", 230), 960, 420, at=(1, 2), anim="slam", sfx="boom"),
                E(P(T.stamp, "B", 230), 1590, 420, at=(1, 4), anim="slam", sfx="boom"),
                E(P(T.big, "仕組みが変わった", (255, 255, 255), 68), 330, 640, at=(1, 0), anim="fade"),
                E(P(T.big, "大きく動いた", (255, 255, 255), 68), 960, 640, at=(1, 2), anim="fade"),
                E(P(T.big, "仕組みは同じ", (255, 255, 255), 68), 1590, 640, at=(1, 4), anim="fade"),
            ]))
            out.append(cards_scene(p[7:], [(1, 0, "1955年から", "物価で直す"), (3, 0, "それより前", "初任給の何か月分で"),
                                           (4, 0, "多くは推定", "年俸の額")],
                                   "判定のしかた", "内閣府 長期経済統計、朝日新聞社『値段史年表』"))
            out[-1]["els"].append(E(P(T.big, "昔のお金を、今のお金に", (232, 196, 110), 130), 910, 430, at=0, until=0, anim="rise"))
            return
        if title.startswith("中間の確認"):
            p = sentences(sec["pars"][0])
            out.append(column_scene(p[:2], 5, None, "下から5つの層", "中間の確認", hold=0.5))
            out.append(S(p[2:], P(T.ground, 4, 77, 4), move="still", label="中間の確認",
                         src="内閣府 長期経済統計／球界金融道の計算", els=[
                             E(P(T.hbars, [("長嶋 契約金（1957）", 1.12, "約1億1200万円"), ("金田（1961）", 1.01, "約1億100万円"),
                                           ("長嶋（1970）", 1.56, "約1億5600万円"), ("王（1980）", 1.18, "約1億1800万円")],
                                 1760, 660, "球界最高を 2023年の物価で", [T.COLORS[2], T.COLORS[3], T.COLORS[4], T.COLORS[4]], 1.6),
                               940, 390, at=0, anim="fade"),
                             E(P(T.big, "約20年、1億円台で止まっていた", (232, 196, 110), 86), 960, 790, at=1, anim="slam", sfx="boom"),
                         ]))
            return
        if title.startswith("答え"):
            out.extend(answer_scenes(sec))
            return
        if not m:
            return
        k = int(m.group(1)) - 1
        half = m.group(2)
        dec = T.DECADES[k]
        sub = m.group(4)
        if half != "後半":
            out.append(door_scene(k, sub if not half else "前半　" + sub))
        else:
            out.append(S([], P(T.ground, k, 950, k), move="still", hold=3.5, label=f"{k + 1}層目 {dec}", src="", els=[
                E(P(T.big, "2004年", T.bright(T.COLORS[k], 1.6), 200, "8層目の後半　再編、スト、球団に200億円"), 960, 470,
                  anim="zoom", sfx="boom"),
                E(P(T.meter, k, GRADES[:k]), 1910, 560, anim="fade", anchor="r")]))
        for par in sec["pars"]:
            body = "\n".join(sentences(par))
            if re.match(r".*年代の判定", body.split("\n")[0]):
                out.append(verdict_scene(par, k))
                continue
            if par.startswith("（登録のお願い"):
                out.append(subscribe_scene(par, k))
                continue
            tp = topic(body) or topic(par.split("\n", 1)[-1])
            label = f"{dec}｜{tp}" if tp else f"{k + 1}層目 {dec}"
            out.append(build_par(body, k, label, src_for(body), photo=photo_for(body)))


def subscribe_scene(par, k):
    lines = sentences(par)
    return S(lines, P(T.ground, k, 404, k), move="still", label="まだ3層目", src="", hold=0.6, els=[
        E(P(T.column, [(GRADES[i], NOTE_GRADE[i]) for i in range(10)], 3, 2, 1100, 700, None), 700, 495, anim="fade"),
        E(P(T.chip, "チャンネル登録", (214, 52, 46), 60), 1560, 520, at=1, anim="slam", sfx="boom"),
    ])


def answer_scenes(sec):
    pars = [sentences(p) for p in sec["pars"]]
    out = []
    p0 = pars[0]  # 10の層を並べる〜どちらか
    out.append(column_scene(p0[:3], 10, {2, 7}, "10の層の判定", "答え", hold=0.4))
    out.append(S(p0[3:], P(T.ground, 9, 88, 9), move="still", label="答え", src="判定は球界金融道の見方", els=[
        E(P(T.stamp, "S", 250), 640, 430, at=0, anim="slam", sfx="boom"),
        E(P(T.big, "1950年代", T.bright(T.COLORS[2], 1.6), 90), 640, 650, at=0, anim="fade"),
        E(P(T.stamp, "S", 250), 1280, 430, at=0, delay=0.3, anim="slam", sfx="boom"),
        E(P(T.big, "2000年代", T.bright(T.COLORS[7], 1.6), 90), 1280, 650, at=0, delay=0.3, anim="fade"),
    ]))
    p1 = pars[1]  # 比べる前に…平均年俸の線…3つの物差しで並べる
    out.append(S(p1[:3], P(T.ground, 9, 89, 9), move="still", label="答え｜平均年俸の線", src="日本プロ野球選手会", els=[
        E(P(T.steps, [(1986, 1000), (1994, 2000), (1998, 3000), (2008, 3000), (2020, 4000), (2026, 5216)],
            1600, 640, "万円", "選手全体の平均年俸（だいたいの線）", (232, 196, 110), 6000,
            {1986: "1000万円超", 1994: "2000万円台", 1998: "3000万円台", 2008: "横ばい", 2020: "4000万円台",
             2026: "5216万円"}), 960, 470, at=0, anim="fade"),
    ]))
    rows = [("給料", "契約金が7年で36倍", "最高6億5000万円"),
            ("お金の事件", "テレビと1枚の通達", "合併とストライキ"),
            ("球団の持ち主", "映画会社・12球団", "IT の会社・200億円")]
    els = []
    for n, (a, b, c) in enumerate(rows):
        y = 150 + n * 230
        els.append(E(P(T.chip, a, (90, 90, 96), 50), 80, y + 40, at=(4 + n, 0), anim="rise", anchor="tl"))
        els.append(E(P(T.card, b, "1950年代", T.COLORS[2], 690, None, 66), 440, y, at=(4 + n, 1), anim="rise", anchor="tl"))
        els.append(E(P(T.card, c, "2000年代", T.COLORS[7], 690, None, 66), 1160, y, at=(4 + n, 2), anim="rise", anchor="tl"))
    out.append(S(p1[3:7], P(T.ground, 9, 90, 9), move="still", label="答え｜比べる", src="判定は球界金融道の見方", els=[
        E(e["fn"], e["x"], e["y"], at=(e["at"][0] - 3, e["at"][1]), anim="rise", anchor="tl") for e in els] + [
        E(P(T.big, "1950年代 と 2000年代", (232, 196, 110), 130), 960, 430, at=0, until=0, anim="rise")]))
    out.append(S(p1[7:], P(T.ground, 2, 91, 9), move="still", label="答え", src="判定は球界金融道の見方", hold=1.2, els=[
        E(P(T.big, "今も続いているのは？", (255, 255, 255), 90), 960, 300, at=0, anim="rise", until=1),
        E(P(T.big, "12球団の形 ＝ 1958年", (232, 196, 110), 80), 960, 450, at=1, anim="rise", until=1),
        E(P(T.stamp, "S", 330), 960, 420, at=2, anim="slam", sfx="boom"),
        E(P(T.big, "1950年代", T.bright(T.COLORS[2], 1.7), 150), 960, 720, at=2, anim="zoom"),
    ]))
    p2 = pars[2]  # 理由
    out.append(cards_scene(p2, [(1, 1, "1954年の通達", "親会社が赤字を埋める仕組み"), (2, 1, "1953年のテレビ中継", "地上波に頼るお金の流れ"),
                                (3, 1, "1957年の1800万円", "契約金の競争")],
                           "答え｜理由", "国税庁、東京ドーム、報道", k=2, hold=0.5))
    out[-1]["els"].append(E(P(T.big, "1950年代に作られたものの「終わり」", T.bright(T.COLORS[2], 1.6), 96), 960, 430,
                            at=0, until=0, anim="rise"))
    p3 = pars[3]  # 最後に、ひとつだけ（通達）
    out.append(S(p3, P(T.ground, 2, 92, 9), move="still", label="最後に", src="国税庁 直法1-147（1954年8月10日）", hold=1.5, els=[
        E(P(T.big, "最後に、ひとつだけ", (255, 255, 255), 130), 960, 430, at=0, until=0, anim="rise"),
        E(P(T.card, "職業野球団に対して支出した広告宣伝費等の取扱について", "1954年8月10日　国税庁の通達（今も国税庁のページに）",
            T.COLORS[2], None, "親会社の例：映画、新聞、地方鉄道", 60), 960, 400, at=1, anim="rise"),
        E(P(T.big, "70年、1枚の紙の上に", (232, 196, 110), 90), 960, 720, at=2, anim="slam", sfx="boom"),
    ]))
    p4 = pars[4]  # コメント
    out.append(S(p4, P(T.ground, 9, 93, 9), move="still", label="あなたの判定", src="", hold=1.0, els=[
        E(P(T.big, "どの10年に S をつけますか？", (255, 255, 255), 120), 960, 400, anim="rise"),
        E(P(T.chip, "コメントで教えてください", (214, 52, 46), 76), 960, 620, anim="rise", delay=0.6),
    ]))
    p5 = pars[5]  # 次回予告：一番上の空いた層に日付
    gr = [(GRADES[i], NOTE_GRADE[i]) for i in range(10)]
    out.append(S(p5, P(T.ground, 9, 94, 9), move="still", label="次回", src="", hold=1.5, els=[
        E(P(T.column, gr, 10, 9, 1100, 700, None), 660, 495, anim="fade"),
        E(P(T.card, "12月31日 夜6時", "2026年の契約更改 事件簿", T.COLORS[9], None, None, 76), 1530, 200, at=1, anim="slam",
          sfx="boom", anchor="t"),
    ]))
    return out


SPEECH_FIX = {
    "初任給の何か月分か": "初任給の、なんかげつぶんか",
    "哲治": "てつはる",          # 川上哲治。合成側はテツジ（ep23 と同じ）
    "正一": "まさいち",          # 金田正一。合成側はショウイチ（ep23 と同じ）
    "平沼定晴": "平沼さだはる",  # 合成側はジョウハレ（check_yomi）
    "江藤智": "江藤あきら",      # 合成側はサトシ（check_yomi）。Wikipedia「えとう あきら」
    "周東佑京": "周東うきょう",  # 合成側はタスクキョウ（check_yomi）
    "日拓": "にったく",          # 合成側はニチツブセ（check_yomi）
    "金鯱": "きんこ",            # 名古屋金鯱軍（なごやきんこぐん）。合成側はキンシャチ
    "一歩": "いっぽ",            # 合成側はイチホ（check_yomi）
    "江川卓": "江川すぐる",      # 合成側はタク
    "定岡": "さだおか",          # 合成側はテイオカ
    "世論": "よろん",            # 合成側はセロン
    "すべてを止めます": "すべてをとめます",  # 合成側はヤメマス（check_word で読み間違い）
    "考え方": "考えかた",        # カンガエホウに近く聞こえる所がある（check_word で微妙）
    "その日の夜": "そのひの夜",  # ニチに近く聞こえる（check_word で微妙）
    "1954年8月10日の、あの": "せんきゅうひゃくごじゅうよねん8月10日の、あの",  # この文だけ ゴジュウシ（check_word で読み間違い）
    "ました。年に": "ました。ねんに",  # 年に50億円。合成側はトシ
    "日本テレビ": "にっぽんテレビ",  # 正式な読み（日本テレビ放送網）
}


def _fix_speech(scenes):
    import readings
    keys = sorted(SPEECH_FIX, key=len, reverse=True)
    for sc in scenes:
        out = []
        for line in sc["lines"]:
            text, sp = (line if isinstance(line, tuple) else (line, readings.speech(line)))
            for key in keys:
                if key[:1].isdigit():
                    sp = re.sub(r"(?<![0-9０-９])" + re.escape(key), lambda mm, v=SPEECH_FIX[key]: v, sp)
                else:
                    sp = sp.replace(key, SPEECH_FIX[key])
            out.append((text, sp) if sp != text else text)
        sc["lines"] = out
    return scenes


SCENES = _fix_speech(build())
_used = [p for sc in SCENES for p in sc.get("photos", [])]
assert len(_used) == len(set(_used)), [p for p in _used if _used.count(p) > 1]
PHOTOS = _used
