#!/usr/bin/env python3
"""巡回清掃マニュアルの予約番号と期限を書き換える（標準ライブラリのみ）。
使い方: python tools/set_netprint.py --resv XXXXXXXX --until YYYY-MM-DD [--file PATH]
"""
import argparse, re, sys, datetime, os, tempfile

DEFAULT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "worker", "junkai-manual", "index.html")
RESV_RE = re.compile(r'(<b id="resv">)([^<]*)(</b>)')
EXP_RE = re.compile(r'(<span\b[^>]*\bid="resv-exp"[^>]*>)([^<]*)(</span>)')

def die(msg):
    print("中止: " + msg, file=sys.stderr)
    sys.exit(1)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--resv", required=True)
    ap.add_argument("--until", required=True)
    ap.add_argument("--file", default=DEFAULT)
    a = ap.parse_args()
    if not re.fullmatch(r"[A-Z0-9]{8,10}", a.resv):
        die("番号は英大文字と数字の8〜10文字")
    try:
        d = datetime.datetime.strptime(a.until, "%Y-%m-%d").date()
    except ValueError:
        die("期限は YYYY-MM-DD")
    with open(a.file, encoding="utf-8", newline="") as f:
        src = f.read()
    if len(RESV_RE.findall(src)) != 1 or len(EXP_RE.findall(src)) != 1:
        die('id="resv" と id="resv-exp" がちょうど1つずつ見つからん')
    text = f"{d.year}年{d.month}月{d.day}日まで使えます。番号は2週間ほどで新しくなるので、刷る前にこのページで確かめてください。"
    out = RESV_RE.sub(lambda m: m.group(1) + a.resv + m.group(3), src)
    out = EXP_RE.sub(lambda m: m.group(1) + text + m.group(3), out)
    assert len(RESV_RE.findall(out)) == 1 and RESV_RE.search(out).group(2) == a.resv
    assert EXP_RE.search(out).group(2) == text
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(a.file)), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
        f.write(out)
    os.replace(tmp, a.file)
    print(f"OK: 番号={a.resv} 期限={d.year}年{d.month}月{d.day}日")

if __name__ == "__main__":
    main()
