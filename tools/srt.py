"""動画の字幕ファイル (.srt) を書き出す。YouTube Studio の「字幕」から上げる用。

  python3 tools/srt.py ep18          → output/upload/ep18.srt

時刻は書き出しと同じタイムライン (docu/film.py の timeline と sub_pages) から作るので、画面の字幕と同じ区切り・同じ時刻になる。
音声はキャッシュ (output/voice) があればそれを使い、なければ作る。
"""
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "docu"))
import film  # noqa: E402


def ts(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main(mod):
    # 書き出しは film.py が回のファイルを film として読み込むので、回のファイルの VOICE・TAIL がそのまま効く。字幕も同じ値で出す
    scenes = importlib.import_module(mod).SCENES
    items, total = film.timeline(scenes)
    out, n = [], 0
    for it in items:
        for s in it["sents"]:
            for a, b, p in film.sub_pages(s):
                n += 1
                out.append(f"{n}\n{ts(it['start'] + a)} --> {ts(it['start'] + b)}\n{p}\n")
    dst = ROOT / "output" / "upload" / f"{mod}.srt"
    dst.write_text("\n".join(out), encoding="utf-8")
    print(dst, n, "件", f"{total:.1f}s")


if __name__ == "__main__":
    for m in sys.argv[1:]:
        main(m)
