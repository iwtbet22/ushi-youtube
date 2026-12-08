"""23本目（昭和のスターの年俸）で使う Wikimedia Commons の写真を取ってきて、credits.json に作者とライセンスを足す。

  python3 tools/fetch_ep23.py

Commons の API が回数制限で使えないため、作者とライセンスはファイルページ（?action=raw）で確かめた値を
下の表に書き、画像は upload.wikimedia.org から取る。CC BY / CC BY-SA / CC0 / パブリックドメイン以外は入れない。
"""
import hashlib
import json
import subprocess
import time
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "ep02" / "img"
UA = "EducationalVideoImageFetcher/1.0 (credits kept per file)"
# 保存名: (Commons のファイル名, 作者, ライセンス)
FILES = {
    "ep23_nagashima_rikkyo.jpg": ("1955年秋の早立1回戦 1.jpg", "朝日新聞社", "Public domain (PD-Japan)"),
    "ep23_nagashima_1958.jpg": ("Nagashima2.jpg", "Mainichi Shimbun", "Public domain (PD-Japan-organization)"),
    "ep23_nagashima_1962.png": ("Shigeo-Nagashima-1.png", "unknown", "Public domain (PD-Japan-organization)"),
    "ep23_on_1963.png": ("Sadaharu-Oh-2.png", "unknown", "Public domain (PD-Japan-organization)"),
    "ep23_oh_1962.png": ("Sadaharu-Oh-1-revised.png", "unknown", "Public domain (PD-Japan-organization)"),
    "ep23_kaneda_1956.jpg": ("Masaichi Kaneda 1956 Scan10003.JPG", "博友社 (Hakuyu-sha Co., Ltd.)", "Public domain (PD-Japan-oldphoto)"),
    "ep23_kawakami_1946.jpg": ("Kawakami Tetsuharu 1946.JPG", "unknown", "Public domain (PD-Japan-oldphoto)"),
    "ep23_kawakami_1951.jpg": ("Kawakami195104.jpg", "Mainichi Shimbun", "Public domain (PD-Japan-oldphoto)"),
    "ep23_murayama_1959.jpg": ("Minoru Murayama 1959 Scan10001.JPG", "ベースボール・マガジン社", "Public domain (PD-Japan-organization)"),
    "ep23_nomura_1959.jpg": ("Katsuya Nomura 1959 Scan10016 160913.jpg", "ベースボール・マガジン社", "Public domain (PD-Japan-organization)"),
    "ep23_bessho_1955.jpg": ("Bessho Takehiko.JPG", "朝日新聞社", "Public domain (PD-Japan-oldphoto)"),
    "ep23_yamamoto_2013.jpg": ("Koji Yamamoto on March 8, 2013.jpg", "Trevor Grieve (crop: UCinternational)", "CC BY 3.0"),
    "ep23_korakuen_1984.jpg": ("Korakuen stadium aerial photograph 1984.jpg", "国土地理院", "CC BY 4.0"),
    "ep23_korakuen_1946.jpg": ("戦後最初の早慶戦で超満員の後楽園球場（1946年6月15日）.jpg", "unknown", "Public domain (PD-Japan-oldphoto)"),
}


def main():
    cj = IMG / "credits.json"
    for local, (name, author, lic) in FILES.items():
        out = IMG / local
        if not out.exists():
            n = name.replace(" ", "_")
            h = hashlib.md5(n.encode()).hexdigest()
            q = urllib.parse.quote(n)
            for u in (f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/1920px-{q}",
                      f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}"):
                code = subprocess.run(["curl", "-s", "-o", str(out) + ".part", "-w", "%{http_code}", "-A", UA, u],
                                      capture_output=True, text=True).stdout
                if code == "200":
                    Path(str(out) + ".part").rename(out)
                    break
                Path(str(out) + ".part").unlink(missing_ok=True)
                time.sleep(10)
            print(local, code, flush=True)
            if not out.exists():
                continue
            time.sleep(20)
        credits = json.loads(cj.read_text())
        credits[local] = {"file": local, "author": author, "license": [lic],
                          "url": "https://commons.wikimedia.org/wiki/File:" + name.replace(" ", "_")}
        cj.write_text(json.dumps(credits, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
