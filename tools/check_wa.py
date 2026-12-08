"""助詞の「は」を「ハ」と読んでいないかを調べる（24本目から。視聴者の指摘「○○は、」→ハ）。

check_kana の聞き取り（ひらがなのモデル）は、助詞の「は」を、音が「ワ」でも「ハ」でも「は」と書くので、この読み間違いが見えない。
そこで、音素（発音記号）で聞き取るモデルを使う。「ハ」と読めば h a、「ワ」なら w a か、子音のない a になる。
台本の読み（OpenJTalk のローマ字）と聞き取った音素を並べ、助詞の「は」に当たる所に h が来ていたら知らせる。
（ワ版・ハ版を合成して音を比べるやり方も試したが、「博満わ」のように前の語の読みまで変わってしまい、使えなかった）

  python3 tools/check_wa.py ep24            # 全文
  python3 tools/check_wa.py ep24 0 40       # 0〜39文目だけ
"""
from __future__ import annotations

import difflib
import importlib
import json
import sys
from pathlib import Path

import numpy as np
import pyopenjtalk

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "docu"))
sys.path.insert(0, str(ROOT / "render"))
import film  # noqa: E402
import tts  # noqa: E402

MODEL = "facebook/wav2vec2-xlsr-53-espeak-cv-ft"

# 聞き取った発音記号を、OpenJTalk のローマ字に近い形にそろえる
IPA = [("tʃ", "ch"), ("dʒ", "j"), ("ʃ", "sh"), ("ç", "h"), ("x", "h"), ("ɸ", "f"), ("ɡ", "g"),
       ("ŋ", "n"), ("ɴ", "n"), ("ɯ", "u"), ("ɨ", "u"), ("y", "u"), ("ɔ", "o"), ("ɪ", "i"), ("ɛ", "e"), ("æ", "a"),
       ("ʌ", "a"), ("ɑ", "a"), ("ɾ", "r"), ("v", "w"), ("β", "w"), ("ʔ", ""), ("ː", ""), ("ʲ", "")]


def heard_tokens(ipa):
    out = []
    for tok in ipa.split():
        for a, b in IPA:
            tok = tok.replace(a, b)
        if tok:
            out.extend(list(tok) if tok in ("ai", "au", "ei", "oi", "ou") else [tok])
    return out


def particle_positions(s):
    """文の中の、ワと読む「は」（助詞と、「では」「または」など）の位置（字の番号）"""
    pos, i = [], 0
    for n in pyopenjtalk.run_frontend(s):
        w = n["string"]
        j = s.find(w, i)
        if j < 0:
            continue
        if w == "は" and n["pos"] == "助詞" and n["pron"] in ("ワ", "ハ"):
            pos.append(j)
        elif len(w) > 1 and w.endswith("は") and n["pron"].rstrip("’").endswith("ワ"):
            pos.append(j + len(w) - 1)  # 「では」「または」「あるいは」など、ひとかたまりの語の終わりの「は」
        i = j + len(w)
    return pos


def expected_tokens(s):
    t = pyopenjtalk.g2p(s).split() if s else []
    return [x.lower() for x in t if x.lower() not in ("pau", "cl")]


class Ear:
    def __init__(self):
        import torch
        from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
        self.torch = torch
        self.proc = Wav2Vec2Processor.from_pretrained(MODEL)
        self.model = Wav2Vec2ForCTC.from_pretrained(MODEL).eval()

    def __call__(self, wav):
        import librosa
        import soundfile as sf
        a, sr = sf.read(str(wav))
        a = a.mean(1) if a.ndim > 1 else a
        a = librosa.resample(a.astype(np.float32), orig_sr=sr, target_sr=16000)
        x = self.proc(a, sampling_rate=16000, return_tensors="pt").input_values
        with self.torch.no_grad():
            ids = self.model(x).logits.argmax(-1)
        return self.proc.batch_decode(ids)[0]


def judge(sp, ear):
    """助詞の「は」ごとに (位置, 聞き取った前後, 判定)。判定は ワ／ハ／？（そこが聞き取れない）"""
    pos = particle_positions(sp)
    if not pos:
        return []
    exp = expected_tokens(sp)
    got = heard_tokens(ear(tts.ensure(sp, **film.VOICE)))
    sm = difflib.SequenceMatcher(None, exp, got, autojunk=False)
    amap = {}  # 台本の音素の番号 → 聞き取りの番号（対応がなければ None）
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        for k in range(i1, i2):
            if op == "equal":
                amap[k] = j1 + (k - i1)
            elif op == "replace":
                amap[k] = min(j2 - 1, j1 + (k - i1))
            else:
                amap[k] = None
    out = []
    for j in pos:
        k = len(expected_tokens(sp[:j]))  # 「は」の w の番号（の見当）
        cands = [m for m in range(max(0, k - 4), min(len(exp) - 1, k + 5)) if exp[m] == "w" and exp[m + 1] == "a"]
        if not cands:
            out.append((j, "", "？"))
            continue
        k = min(cands, key=lambda m: abs(m - k))
        g, ga = amap.get(k), amap.get(k + 1)
        c = ga if ga is not None else g if g is not None else 0
        near = " ".join(got[max(0, c - 3):c + 3])
        # a の直前（w が落ちたときも見る）と、w に当たる所に h があれば「ハ」
        look = {got[x] for x in (g, (ga - 1) if ga else None) if x is not None and 0 <= x < len(got)}
        v = "ハ" if "h" in look else "ワ"
        out.append((j, near, v))
    return out


def main():
    ep = sys.argv[1]
    lo = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    hi = int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 9
    mod = importlib.import_module(ep)
    ear = Ear()
    rows, i = [], -1
    for sc in mod.SCENES:
        for line in sc["lines"]:
            i += 1
            if not lo <= i < hi:
                continue
            sp = film._speech(line)
            for j, near, v in judge(sp, ear):
                ctx = sp[max(0, j - 8):j + 4]
                rows.append({"i": i, "at": j, "ctx": ctx, "heard": near, "v": v, "speech": sp})
                mark = "  " if v == "ワ" else "!!"
                print(f"{mark} {i:3d} {v}  …{ctx}…   [{near}]", flush=True)
    bad = [r for r in rows if r["v"] != "ワ"]
    print(f"\n助詞の「は」{len(rows)}か所、要確認 {len(bad)}か所")
    for r in bad:
        print(f"  {r['i']:3d} {r['v']} …{r['ctx']}…   [{r['heard']}]")
    (ROOT / "output" / f"wa_{ep}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
