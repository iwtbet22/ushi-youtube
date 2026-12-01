"""2つ目のチャンネル「もうけの裏側」のショート動画 (縦 1080x1920)。

  DOCU_VERTICAL=1 python3 docu/film.py short_c2n1   (short_c2t1)

台本の文と数字は、本編の台本 (ch2/script/c2ep02・c2ep03_narration.txt。出典は各回の factcheck) から取っている。
置き方は 1つ目のチャンネルのショート (shorts_s3) と同じ (x=480 中心、幅 840 以内、絵は上半分、大きな文字はその下)。
声は本編と同じ Nanami。読みの指定も本編 (各回の SPEECH_FIX) を使う。
最後は本編への誘導ではなく、チャンネル登録をお願いして締める。
"""
from functools import partial as P

import charts as C
import look as L
import props as R
import c2ep02
import c2ep03
from c2ep01 import quote_card
from film import E, S
from shorts_ep04 import CX, GOLD, RED, WHITE, REDF, GOLDF, BLUEF, big, fit, fog, head, pic

NARRATOR = c2ep03.NARRATOR
NAME = "もうけの裏側"


def note(s, y=900):
    return E(P(C.note, s, 30), CX, y)


def bars(rows, unit, seed, tint, vmax=None):
    return pic(P(C.vbars, rows, unit, 420, 200, 70, vmax), seed, tint, 820, 480)


def photo(name, seed, tint=(1.0, 1.0, 1.0), focus=(0.5, 0.45), rot=-3):
    """霧の上に、白い縁の写真を1枚"""
    return pic(P(R.print_photo, name, 760, rot, focus), seed, tint, 840, 520, 640)


def subscribe(seed, lines):
    """最後の「チャンネル登録をお願いします」"""
    return S(lines, fog(seed, GOLDF, 0.9), move="in", hold=1.2, els=[
        E(fit(P(L.text, NAME, "NotoSerifJP-Black.ttf", 110, L.GOLD)), CX, 560, anim="rise"),
        E(fit(P(L.text, "会社のお金の流れを毎回解説", "NotoSerifJP-Black.ttf", 80, L.WHITE)), CX, 760, delay=0.4,
          anim="slam", sfx="boom"),
        E(fit(P(L.text, "チャンネル登録で 次も見逃さない", "NotoSerifJP-Black.ttf", 72, L.GOLD)), CX, 980, delay=1.0,
          anim="rise"),
    ])


END = ["もうけの裏側では、誰でも知っている会社の決算を、読み解いています。",
       "チャンネル登録して、次も見逃さないでください。"]

SRC26 = "※任天堂 2026年3月期 決算説明資料"
SRC_H1 = "※任天堂 2027年3月期 第2四半期 決算説明資料"

# ---- 1本目：任天堂 ゲーム機が売れた年ほど、利益率が下がる ----------------------------
N1 = [
    S(["新しいゲーム機、ニンテンドースイッチ2が出た年、任天堂の売上は、およそ2倍になりました。",
       "それなのに、利益率は、大きく下がりました。"],
      bars([("2025年3月期", 11649, "1兆1649億円", False), ("2026年3月期", 23130, "2兆3130億円", True)], "億円",
           1301, GOLDF), move="in", trans="cut", els=[
          head("売上は 約2倍"),
          note(SRC26),
          big("売上 約2倍", 1060, 150, GOLD, until=0, anim="slam", sfx="boom"),
          big("利益率は 下がった", 1060, 130, RED, at=1, anim="slam", sfx="boom"),
      ]),
    S(["売上から、作るのにかかったお金を引いた残りの割合は、61パーセントから、39パーセントへ。"],
      bars([("2025年3月期", 61.0, "61.0%", False), ("2026年3月期", 39.3, "39.3%", True)], "%", 1302, REDF),
      move="in", els=[
          head("売上総利益率"),
          note(SRC26),
          big("61% → 39%", 1060, 150, RED, anim="slam", sfx="boom", delay=1.5),
      ]),
    S(["理由は、売れたものの中身です。",
       "ゲーム機本体などの売上の割合が、44パーセントから67パーセントに上がりました。"],
      bars([("2025年3月期", 43.7, "43.7%", False), ("2026年3月期", 66.7, "66.7%", True)], "%", 1303, BLUEF),
      move="in", els=[
          head("ゲーム機本体などの割合"),
          note(SRC26 + "（アクセサリなどを含む）"),
          big("売れたものの中身", 1060, 120, WHITE, until=0, anim="rise"),
          big("本体の割合 44%→67%", 1060, 110, GOLD, at=1, anim="slam", sfx="boom"),
      ]),
    S(["会社自身も、ゲーム機本体を、「比較的利益率が低いハードウェア」と書いています。"],
      pic(P(quote_card, "比較的利益率が低い\nハードウェア」", "2014年3月期 有価証券報告書", 16, 76), 1304, GOLDF, 840, 460),
      move="in", els=[
          head("会社自身の言葉"),
          big("利益率が低い ゲーム機", 1060, 110, GOLD, anim="rise", delay=1.0),
      ]),
    S(["では、その次の半年は。",
       "スイッチ2の本体は37パーセント減り、ソフトは19パーセント増えました。"],
      pic(P(C.bullet_list, ["スイッチ2 本体　649万台（－37%）", "スイッチ2 ソフト　2449万本（＋19%）"], 58, None, 34, "◆", 820),
          1305, BLUEF, 840, 420), move="in", els=[
          head("2026年4〜9月"),
          note(SRC_H1),
          big("その次の半年は？", 1060, 120, WHITE, until=0, anim="rise"),
          big("本体↓ ソフト↑", 1060, 140, GOLD, at=1, anim="slam", sfx="boom"),
      ]),
    S(["すると、利益の割合は、36パーセントから50パーセントに上がりました。",
       "アメリカの関税が戻ってきた分も含みます。"],
      bars([("2025年4〜9月", 36.2, "36.2%", False), ("2026年4〜9月", 50.4, "50.4%", True)], "%", 1306, GOLDF),
      move="in", els=[
          head("売上総利益率"),
          note(SRC_H1),
          big("36% → 50%", 1060, 150, GOLD, until=0, anim="slam", sfx="boom"),
          big("関税の還付も含む", 1060, 110, WHITE, at=1, anim="rise"),
      ]),
    S(["売上は12パーセント減ったのに、営業利益は49パーセント増えました。",
       "まずゲーム機を広め、そのあとソフトで稼ぐ。"],
      bars([("2025年4〜9月", 1451, "1451億円", False), ("2026年4〜9月", 2165, "2165億円", True)], "億円",
           1307, GOLDF), move="in", els=[
          head("営業利益"),
          note(SRC_H1),
          big("売上12%減 利益49%増", 1060, 110, GOLD, until=0, anim="slam", sfx="boom"),
          big("広めてから ソフトで稼ぐ", 1060, 110, WHITE, at=1, anim="rise"),
      ]),
    subscribe(1308, END),
]

N1 = c2ep03._fix_speech(N1)


# ---- 2本目：東宝 映画館が閉まった年、支えたのはビルの家賃 ---------------------------------
SEG21 = "※東宝 2021年2月期 有価証券報告書（セグメント利益）"


def years(rows, seed, tint, vmax=520):
    """年ごとの棒 (東宝の本編と同じ数字。高さの基準をそろえて比べる)"""
    rows = [(y[2:] + "年", v, t.replace("億円", ""), hi) for y, v, t, hi in rows]
    return pic(P(C.vbars, rows, "億円", 480, 105, 26, vmax), seed, tint, 840, 520)


T1 = [
    S(["2020年の春、TOHOシネマズは、全国の映画館を休業したと報じられています。",
       "2021年2月までの1年間、東宝の映画館の事業は、11億円の赤字でした。"],
      photo(c2ep02.HIBIYA, 1401, BLUEF, (0.5, 0.5)), move="in", trans="cut", els=[
          head("映画館が閉まった年"),
          E(P(C.note, "※東宝日比谷ビル", 30), CX, 940),
          big("全国の映画館が休業", 1060, 110, WHITE, until=0, anim="rise"),
          big("映画館は 11億円の赤字", 1060, 110, RED, at=1, anim="slam", sfx="boom"),
      ]),
    S(["ところが、東宝は、その年も黒字でした。",
       "営業利益は、224億円です。"],
      pic(P(C.big_number, "2021年2月期 会社全体", "営業利益 224億円", 120), 1402, GOLDF, 820, 460), move="in", els=[
          head("それでも黒字"),
          note("※東宝 2021年2月期 決算短信"),
          big("その年も 黒字", 1060, 140, GOLD, anim="slam", sfx="boom"),
      ]),
    S(["この年、いちばん利益を出したのは、映画ではありません。",
       "ビルの家賃、不動産の事業です。利益は170億円でした。"],
      bars([("映画", 103.51, "103億円", False), ("不動産", 170.62, "170億円", True)], "億円", 1403, GOLDF),
      move="in", els=[
          head("いちばん稼いだのは？"),
          note(SEG21),
          big("映画ではない", 1060, 140, WHITE, until=0, anim="rise"),
          big("ビルの家賃", 1060, 160, GOLD, at=1, anim="slam", sfx="boom"),
      ]),
    S(["不動産の利益を6年並べると、166億円から190億円の間。",
       "ほとんど動いていません。"],
      years([(y, v, t, False) for y, v, t in c2ep02.RE_YEARS], 1404, GOLDF), move="in", els=[
          head("不動産の利益（2021〜2026年2月期）", 70),
          note("※東宝 各年の有価証券報告書（セグメント利益）", 950),
          big("6年間 ほぼ同じ高さ", 1060, 120, GOLD, anim="slam", sfx="boom", delay=1.5),
      ]),
    S(["一方で、アニメも含めた映画の利益は、少ない年で103億円、多い年で508億円。",
       "ヒットで大きく動く映画を、動かない家賃が、下から支えているのです。"],
      years([(y, v, t, False) for y, v, t in c2ep02.FILM_YEARS], 1405, REDF), move="in", els=[
          head("映画の利益（2021〜2025年2月期）", 70),
          note("※東宝 各年の有価証券報告書（セグメント利益）", 950),
          big("103億 〜 508億", 1060, 130, RED, until=0, anim="slam", sfx="boom"),
          big("家賃が 下から支える", 1060, 120, GOLD, at=1, anim="slam", sfx="boom"),
      ]),
    S(["東宝は、1932年に、東京宝塚劇場という名前で始まりました。",
       "劇場や映画館があった場所が、今は、貸しているビルになっています。"],
      photo(c2ep02.CREA, 1406, GOLDF, (0.5, 0.5), 3), move="in", els=[
          head("劇場の街の土地"),
          E(P(C.note, "※東京宝塚ビル（東京宝塚劇場）", 30), CX, 940),
          big("1932年 東京宝塚劇場", 1060, 110, WHITE, until=0, anim="rise"),
          big("劇場 → ビルへ", 1060, 140, GOLD, at=1, anim="slam", sfx="boom"),
      ]),
    subscribe(1407, END),
]

T1 = c2ep02._fix_speech(T1)
