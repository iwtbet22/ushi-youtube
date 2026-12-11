"""年末のショート 3本 (縦 1080x1920)。本編の公開日か前日に出し、関連動画に本編をつなぐ。

  DOCU_VERTICAL=1 python3 docu/film.py short_ts1   (short_jt1, short_hk1)

  short_ts1  12/23〜24  佐藤ひとりの年俸 > オリックスの選手全員（27本目 佐藤輝明の191億円）
  short_jt1  12/25      阪神に入る譲渡金 約31億7000万円 > 球団の1年の利益（27本目）
  short_hk1  12/28      長嶋も王も、今のお金なら1億円台（24本目 プロ野球のお金の90年史）

台本の文と数字は、本編の台本から取っている（新しい数字は足さない）。
  27本目：script/ep27_narration.txt（出典と確度は script/ep27_research.md）
  24本目：script/ep24_narration.txt（今のお金は 2023年の物価で直した額）
締めの見せ方は3本で変える（収益化を守るきまり 1）。
"""
import re
from functools import partial as P

import charts as C
import look as L
from film import E, S
from shorts_ep04 import CX, GOLD, RED, WHITE, REDF, GOLDF, BLUEF, big, fit, fog, head, pic
from shorts_s3 import photo

SATO = "face_Teruaki-Sato-20240310-Koshien.jpg"
KOSHIEN = "Hanshin_Koshien_Stadium_2009.jpg"
NAGASHIMA = "ep23_nagashima_1958.jpg"
OH = "ep23_oh_1962.png"

SPEECH_FIX = {
    "王貞治": "王さだはる",
}


def _fix(scenes):
    import readings
    keys = sorted(SPEECH_FIX, key=len, reverse=True)
    for sc in scenes:
        out = []
        for line in sc["lines"]:
            text, sp = (line if isinstance(line, tuple) else (line, readings.speech(line)))
            for k in keys:
                sp = sp.replace(k, SPEECH_FIX[k])
            out.append((text, sp) if sp != text else text)
        sc["lines"] = out
    return scenes


def note(s, y=940):
    return E(P(C.note, s, 30), CX, y)


def line(s, y, size=90, color=WHITE, **k):
    return E(fit(P(L.text, s, "NotoSerifJP-Black.ttf", size, color)), CX, y, **k)


# ---- ② 佐藤ひとりの年俸 > オリックスの選手全員 ---------------------------------
TS1 = _fix([
    S(["2020年のドラフトで、年俸1600万円で阪神に入った新人がいます。",
       "6年後、その選手ひとりの年俸が、ひとつの球団の選手全員を上回りました。"],
      photo(SATO, 2201, GOLDF, (0.5, 0.35)), move="in", trans="cut", els=[
          head("年俸1600万円の新人"),
          note("※2024年3月　阪神の佐藤輝明（甲子園）"),
          big("1600万円", 1060, 150, WHITE, until=0, anim="slam", sfx="boom"),
          big("6年後", 1060, 160, GOLD, at=1, anim="slam", sfx="boom"),
      ]),
    S(["佐藤輝明。カブスと、6年1億2000万ドル。",
       "6年で割ると、1年あたり約32億円です。"],
      pic(P(C.big_number, "カブスと6年", "1億2000万ドル", 120), 2202, BLUEF, 860, 460), move="in", els=[
          head("佐藤輝明の契約"),
          big("1年 約32億円", 1060, 140, GOLD, at=1, anim="slam", sfx="boom"),
      ]),
    S(["今年のプロ野球12球団で、選手の年俸の総額が4番目に多いオリックスは、約31億4000万円。"],
      pic(P(C.big_number, "オリックス 選手全員", "約31億4000万円", 110), 2203, (1.0, 1.0, 1.0), 860, 460),
      move="in", els=[
          head("球団の年俸の総額"),
          note("※日本プロ野球選手会の調べ（2026年の開幕時）", 940),
          big("12球団で4番目", 1060, 120, WHITE, anim="rise"),
      ]),
    S(["佐藤ひとりの1年分が、オリックスの選手全員の年俸を、上回るのです。"],
      fog(2204, REDF, 0.85), move="in", els=[
          head("1年あたり"),
          line("佐藤ひとり", 520, 120, GOLD, anim="slam", sfx="boom"),
          line("約32億円", 670, 130, GOLD, anim="slam"),
          line("＞", 800, 110, WHITE, delay=0.6, anim="rise"),
          line("オリックス全員", 930, 110, WHITE, delay=0.9, anim="slam", sfx="boom"),
          line("約31億4000万円", 1070, 100, WHITE, delay=0.9, anim="rise"),
      ]),
    # 締め：本編へ（問いかけ型）
    S(["では、阪神には、いくら入るのか。191億円の中身と、阪神の帳簿は、関連動画の本編で。"],
      fog(2205, GOLDF, 0.9), move="in", hold=1.2, els=[
          line("阪神には", 620, 110, WHITE, anim="rise"),
          line("いくら入る？", 780, 130, GOLD, anim="slam", sfx="boom"),
          E(fit(P(C.name_plate, "佐藤輝明の191億円", "下の関連動画から")), CX, 1000, delay=0.8, anim="rise"),
      ]),
])

# ---- ③ 譲渡金 約31億7000万円 > 阪神の1年の利益 ---------------------------------
JT1 = _fix([
    S(["佐藤輝明をメジャーに送り出した阪神には、お金が入ります。",
       "ポスティングの、譲渡金です。"],
      photo(KOSHIEN, 2301, GOLDF, (0.5, 0.5)), move="in", trans="cut", els=[
          head("阪神に入るお金"),
          note("※阪神甲子園球場"),
          big("譲渡金", 1060, 170, GOLD, at=1, anim="slam", sfx="boom"),
      ]),
    S(["譲渡金は、契約の総額で決まります。",
       "佐藤の1億2000万ドルに当てはめると、500万ドルと、437万5000ドルと、1050万ドル。"],
      fog(2302, BLUEF, 0.85), move="in", els=[
          head("譲渡金の計算"),
          line("契約の総額で決まる", 780, 100, GOLD, until=0, anim="slam", sfx="boom"),
          line("2500万ドル × 20%", 560, 72, WHITE, at=1, anim="rise"),
          line("＝ 500万ドル", 650, 80, GOLD, at=1, anim="rise"),
          line("2500万ドル × 17.5%", 790, 72, WHITE, at=1, delay=0.8, anim="rise"),
          line("＝ 437万5000ドル", 880, 80, GOLD, at=1, delay=0.8, anim="rise"),
          line("7000万ドル × 15%", 1020, 72, WHITE, at=1, delay=1.6, anim="rise"),
          line("＝ 1050万ドル", 1110, 80, GOLD, at=1, delay=1.6, anim="rise"),
      ]),
    S(["合わせて、1987万5000ドル。日本円で、約31億7000万円。",
       "日本の野手では、最も大きな譲渡金です。"],
      pic(P(C.big_number, "1987万5000ドル", "約31億7000万円", 110), 2303, GOLDF, 860, 460), move="in", els=[
          head("合わせて"),
          big("日本の野手で最大", 1060, 110, RED, at=1, anim="slam", sfx="boom"),
      ]),
    S(["阪神タイガースの、2026年3月期の純利益は、約27億5000万円。",
       "選手1人を送り出して入るお金が、球団が1年かけて出した利益を、上回るのです。"],
      fog(2304, REDF, 0.85), move="in", els=[
          head("阪神の1年の利益と比べると"),
          line("球団の純利益", 600, 90, WHITE, anim="rise"),
          line("約27億5000万円", 720, 110, WHITE, anim="slam", sfx="boom"),
          note("※2026年3月期", 810),
          line("佐藤の譲渡金", 960, 90, GOLD, at=1, anim="rise"),
          line("約31億7000万円", 1080, 120, GOLD, at=1, anim="slam", sfx="boom"),
      ]),
    # 締め：本編へ（帳簿の続き）
    S(["このオフ、阪神は、よその球団からFAで3人を取りました。入るお金と出るお金の帳簿は、関連動画の本編で。"],
      fog(2305, GOLDF, 0.9), move="in", hold=1.2, els=[
          line("FAで3人", 620, 130, WHITE, anim="slam", sfx="boom"),
          line("帳簿の続きは本編で", 800, 90, GOLD, delay=0.6, anim="rise"),
          E(fit(P(C.name_plate, "佐藤輝明の191億円", "下の関連動画から")), CX, 1000, delay=1.0, anim="rise"),
      ]),
])

# ---- ⑤ 長嶋も王も、今のお金なら1億円台 ------------------------------------------
HK1 = _fix([
    S(["1970年、長嶋茂雄の年俸は、4560万円。球界の最高でした。",
       "今のお金に直すと、約1億5600万円です。"],
      photo(NAGASHIMA, 2401, GOLDF, (0.5, 0.35)), move="in", trans="cut", els=[
          head("1970年 長嶋茂雄"),
          note("※1958年の長嶋茂雄"),
          big("4560万円", 1060, 150, WHITE, until=0, anim="slam", sfx="boom"),
          big("今なら 約1億5600万円", 1060, 110, GOLD, at=1, anim="slam", sfx="boom"),
      ]),
    S(["1980年、王貞治は、8160万円。",
       "今のお金に直すと、約1億1800万円。1970年の長嶋より、低いのです。"],
      photo(OH, 2402, BLUEF, (0.5, 0.35)), move="in", els=[
          head("1980年 王貞治"),
          note("※1962年の王貞治"),
          big("8160万円", 1060, 150, WHITE, until=0, anim="slam", sfx="boom"),
          big("今なら 約1億1800万円", 1060, 110, GOLD, at=1, anim="slam", sfx="boom"),
      ]),
    S(["額は、10年で約1.8倍に上がりました。",
       "けれども、今のお金で見ると、球界の最高は、約20年間、1億円台で止まっていたのです。"],
      fog(2403, REDF, 0.85), move="in", els=[
          head("球界最高の給料を今のお金で"),
          line("額は 約1.8倍", 760, 130, WHITE, until=0, anim="slam", sfx="boom"),
          line("約20年間", 680, 130, WHITE, at=1, anim="slam", sfx="boom"),
          line("1億円台のまま", 860, 130, RED, at=1, delay=0.4, anim="slam", sfx="boom"),
          note("※2023年の物価で直した額", 1000),
      ]),
    # 締め：本編へ（クイズ型）
    S(["では、プロ野球の年俸が跳ね上がったのは、いつなのか。",
       "答えは、関連動画のプロ野球 お金の90年史で。"],
      fog(2404, GOLDF, 0.9), move="in", hold=1.2, els=[
          line("跳ね上がったのは", 620, 100, WHITE, anim="rise"),
          line("いつ？", 790, 170, GOLD, anim="slam", sfx="boom"),
          E(fit(P(C.name_plate, "プロ野球 お金の90年史", "下の関連動画から")), CX, 1020, at=1, anim="rise"),
      ]),
])
