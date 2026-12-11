"""概要欄の「▼あわせて見たい」だけを script/links.json から入れ直す（チャプターなど他の行は触らない）。

  python3 tools/fill_links.py ep19 ep20 ...   （引数なしなら links.json の recommend にある回ぜんぶ）

書き出し済みの回は export_desc.py で作り直すとチャプターの時刻がずれることがあるので、URL を足すときはこちらを使う。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "docu"))
from export_desc import links_block  # noqa: E402

eps = sys.argv[1:] or list(json.loads((ROOT / "script" / "links.json").read_text())["recommend"])
for ep in eps:
    p = ROOT / "script" / f"{ep}_description.txt"
    if not p.exists():
        continue
    t = p.read_text()
    block = links_block(ep)
    if "▼あわせて見たい" in t:
        t = re.sub(r"▼あわせて見たい\n(?:・.*\n)*", block + "\n", t, count=1)
    else:
        first, _, rest = t.partition("\n\n")
        t = first + "\n\n" + block + "\n\n" + rest
    p.write_text(t)
    print(ep, "ok")
