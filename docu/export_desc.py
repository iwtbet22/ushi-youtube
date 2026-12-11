"""概要欄 (script/<名前>_description.txt) を書き出す。チャプターは動画の時刻から、
画像のクレジットは assets/ep02/img/credits.json から作る (実際に場面で使っている画像だけ)。

  python3 docu/export_desc.py [ep02|ep03]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import importlib  # noqa: E402
from functools import partial  # noqa: E402

import charts  # noqa: E402
import film  # noqa: E402
import look  # noqa: E402

LIC = {"cc-by-2.0": "CC BY 2.0", "cc-by-2.5": "CC BY 2.5", "cc-by-sa-2.0": "CC BY-SA 2.0", "cc-by-sa-3.0": "CC BY-SA 3.0",
       "cc-by-sa-3.0,2.5,2.0,1.0": "CC BY-SA 3.0", "cc-by-sa-all": "CC BY-SA 4.0", "cc-by-sa-3.0-migrated": "CC BY-SA 3.0",
       "cc-by-4.0": "CC BY 4.0", "cc-by-sa-4.0": "CC BY-SA 4.0", "cc-zero": "CC0",
       "cc0": "CC0", "cc-by-3.0": "CC BY 3.0"}


def _render_timeline(scenes):
    """書き出し (python3 film.py 回) と同じ時間割を出す。
    film.py は書き出しのとき自分を film として登録するので、各回が film.style() で決めた声の速さが書き出しにも効く。
    ここでも、各回が import した film の timeline をそのまま使う（概要欄のチャプターがずれないように）。"""
    return film.timeline(scenes)


def _hms(t):
    """YouTube のチャプターの時刻。1時間を超える動画は h:mm:ss"""
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60}:{t % 60:02d}"


def chapters(mod):
    items, _ = _render_timeline(mod.SCENES)
    out = ["0:00 オープニング"]
    named = any("chapter" in sc for sc in mod.SCENES)  # 章の名前を場面に持たせている回 (4本目から)
    for sc, it in zip(mod.SCENES, items):
        if named:
            if "chapter" in sc:
                t = int(it["start"])
                out.append(f"{_hms(t)} {sc['chapter']}")
            continue
        if sc["lines"]:
            continue
        fn = sc["els"][0]["fn"]  # 章の扉 / 事件簿の扉
        t = int(it["start"])
        if fn.func is charts.case_card:
            title = f"事件簿{fn.args[0]:02d} {fn.args[2]}"
        else:
            title = fn.args[1]
        out.append(f"{_hms(t)} {title}")
    t = int(items[-1]["start"])
    out.append(f"{_hms(t)} エンディング")
    # YouTube はチャプターの間隔が10秒未満だとチャプター全体を無効にするので、すぐ次が来るものは外す
    def _sec(x):
        n = 0
        for v in x.split()[0].split(":"):
            n = n * 60 + int(v)
        return n
    sec = [_sec(x) for x in out]
    return [x for k, x in enumerate(out) if k == len(out) - 1 or sec[k + 1] - sec[k] >= 10]


def _files(obj, found):
    """partial の引数をたどって、画像ファイル名を集める"""
    if isinstance(obj, partial):
        _files(obj.func, found)
        for a in list(obj.args) + list(obj.keywords.values()):
            _files(a, found)
    elif isinstance(obj, str) and re.search(r"\.(jpe?g|png)$", obj, re.I):
        found.add(obj)
    elif isinstance(obj, (list, tuple)):
        for a in obj:
            _files(a, found)


def used_images(mod):
    found = set()
    for sc in mod.SCENES:
        _files(sc["bg"], found)
        _files([fn for _, fn in sc.get("bgs", [])], found)
        for e in sc["els"]:
            _files(e["fn"], found)
    return [n for n in sorted(found) if (look.IMG / n).exists()]


def credit_lines(mod):
    """作者ごとにまとめて「作者（ライセンス、枚数）」の形にする (URL まで並べると概要欄の5000字を超えるため)"""
    cred = json.loads((look.IMG / "credits.json").read_text())
    by = {}
    for n in used_images(mod):
        c = cred.get(n)
        if not c:
            continue
        lic = next((LIC[l.lower()] for l in c["license"] if l.lower() in LIC), c["license"][0])
        author = re.sub(r"^User:", "", c["author"]).replace(" on Flickr", " (Flickr)")
        by.setdefault((author, lic), []).append(n)
    return [f"・{a}（{lic}{'、' + str(len(ns)) + '枚' if len(ns) > 1 else ''}）" for (a, lic), ns in sorted(by.items())]


def links_block(ep):
    """概要欄の「▼あわせて見たい」(script/links.json)。冒頭の文のすぐ下に入れる (「もっと見る」の前に見えるように)"""
    f = HERE.parent / "script" / "links.json"
    if not f.exists():
        return ""
    cfg = json.loads(f.read_text())
    rec = cfg.get("recommend", {}).get(ep)
    if not rec:
        return ""
    out = ["▼あわせて見たい"]
    for k in rec:
        item = cfg["videos"].get(k) or cfg["playlists"].get(k)
        url = item["url"] or "（URL）"
        if not item["url"]:
            print(f"[links] {ep}: {item['title']} の URL がまだない", file=sys.stderr)
        out.append(f"・{item['title']} {url}")
    return "\n".join(out)


def main():
    ep = sys.argv[1] if len(sys.argv) > 1 else "ep02"
    mod = importlib.import_module(ep)
    root = HERE.parent
    head = root / "script" / f"{ep}_description_head.txt"
    text = head.read_text().replace("{CHAPTERS}", "\n".join(chapters(mod))).replace(
        "{CREDITS}", "\n".join(credit_lines(mod)))
    block = links_block(ep)
    if block and "▼あわせて見たい" not in text:
        first, _, rest = text.partition("\n\n")
        text = first + "\n\n" + block + "\n\n" + rest
    (root / "script" / f"{ep}_description.txt").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
