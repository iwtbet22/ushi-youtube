"""12/9 のショート (縦 1080x1920)。

  DOCU_VERTICAL=1 python3 docu/film.py short_sn1

  short_sn1  12/9  1軍で投げないまま戦力外 → 9回目で公認会計士（18本目 戦力外のあと、引退のあと。12/10 公開の前日）

台本の文と数字は、本編の台本 (script/ep18_narration.txt。出典と確度は script/ep18_research.md の G「第2の人生の例」) から取っている。
奥村武博さんの写真は Commons にないので、阪神時代にちなんで甲子園の写真を使う。
"""
from functools import partial as P

import charts as C
import ep18
from film import E, S
import look as L
from shorts_ep04 import CX, GOLD, RED, WHITE, REDF, GOLDF, BLUEF, big, fit, fog, head, pic
from shorts_s3 import photo

SN_END = ["2026年の秋、戦力外や自由契約になった選手は、166人。",
          "明日の夜6時、戦力外のあと、引退のあとを追います。見逃さないよう、チャンネル登録をお願いします。"]

SN1 = [
    S(["1軍で、1度も投げないまま、4年で戦力外。",
       "1997年のドラフト6位で、阪神に入った、奥村武博さんです。"],
      photo(ep18.KOSHIEN2, 2101, REDF, (0.5, 0.5)), move="in", trans="cut", els=[
          head("1軍で投げないまま"),
          E(P(C.note, "※阪神甲子園球場", 30), CX, 940),
          big("4年で戦力外", 1060, 150, RED, until=0, anim="slam", sfx="boom"),
          big("ドラフト6位", 1060, 150, WHITE, at=1, anim="slam", sfx="boom"),
      ]),
    S(["トライアウトを受けても、声はかかりませんでした。",
       "仲間と始めたバーは、2年で撤退します。"],
      pic(P(C.big_number, "トライアウト", "声はかからず", 120), 2102, BLUEF, 860, 460), move="in", els=[
          head("戦力外のあと"),
          big("バーは2年で撤退", 1060, 130, RED, at=1, anim="slam", sfx="boom"),
      ]),
    S(["資格の予備校で働きながら、勉強を続けました。",
       "そして、9回目の挑戦で、公認会計士の試験に合格します。"],
      pic(P(C.big_number, "公認会計士の試験", "9回目で合格", 120), 2103, GOLDF, 860, 460), move="in", els=[
          head("働きながら勉強"),
          big("9回目", 1060, 170, GOLD, at=1, anim="slam", sfx="boom"),
      ]),
    S(["元プロ野球選手として、初めての公認会計士とされています。"],
      pic(P(C.big_number, "奥村武博さん", "元プロ初の公認会計士", 110), 2104, GOLDF, 860, 460), move="in", els=[
          head("2つ目の人生"),
      ]),
    # 締め：本編の予告（166人・明日の夜6時）と登録のお願い。ほかのショートの締めと見た目を変える
    S(SN_END, fog(2105, REDF, 0.9), move="in", hold=1.2, els=[
        head("2026年 戦力外・自由契約"),
        big("166人", 760, 220, RED, until=0, anim="slam", sfx="boom"),
        E(fit(P(L.text, "明日 夜6時 本編", "NotoSerifJP-Black.ttf", 110, L.GOLD)), CX, 700, at=1, anim="slam", sfx="boom"),
        E(fit(P(L.text, "戦力外のあと、引退のあと", "NotoSerifJP-Black.ttf", 80, L.WHITE)), CX, 880, at=1, delay=0.3, anim="rise"),
        E(fit(P(L.text, "チャンネル登録で 見逃さない", "NotoSerifJP-Black.ttf", 72, L.GOLD)), CX, 1080, at=1, delay=1.6, anim="rise"),
    ]),
]
SN1 = ep18._fix_speech(SN1)
