#!/usr/bin/env python3
"""往来ボット2.0 — 往来メトリクスの履歴をSQLiteに蓄積し、「往来が往来を生む」傾向を分析する。
使い方:
  python3 app/traffic_bot.py collect   # note RSS + 往来APIから現在値を採取しDBへ追記
  python3 app/traffic_bot.py report    # 傾向レポート（増減・往来相関）を標準出力
  python3 app/traffic_bot.py serve     # ダッシュボードの往来カードをHTML出力（--port 8766）
DB: app/traffic.db（WALモード）
"""
import argparse, csv, json, os, re, sqlite3, sys, time, urllib.request
from datetime import datetime, timedelta, timezone
from html import escape

JST = timezone(timedelta(hours=9))
ROOT = "/Users/kota/work/Wawaworking"
DB = os.path.join(ROOT, "app", "traffic.db")
UA = "Mozilla/5.0"

def now_jst():
    return datetime.now(JST)

def db():
    con = sqlite3.connect(DB)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("""CREATE TABLE IF NOT EXISTS samples(
        ts TEXT NOT NULL, note_id TEXT NOT NULL,
        comment_count INTEGER, like_count INTEGER,
        PRIMARY KEY (ts, note_id))""")
    con.execute("""CREATE TABLE IF NOT EXISTS events(
        ts TEXT NOT NULL, note_id TEXT NOT NULL,
        kind TEXT NOT NULL, detail TEXT,
        PRIMARY KEY (ts, note_id, kind))""")
    return con

def fetch(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")

def collect():
    """check_comments.sh と同じ note ペページから likeCount/commentCount を直接採取してDBへ。"""
    # RSS から最新記事IDを動的抽出＋既存監視IDを併合（全20本追跡）
    note_ids = list(dict.fromkeys(
        re.findall(r'feature_tomorrow/n/(n[0-9a-f]+)', fetch("https://note.com/feature_tomorrow/rss?t=%d" % int(time.time())))
        + ["n101e2ad537df", "nfa5756e0544f", "ncb0d2e3fac86", "n5838535b8572"]))
    con = db()
    ts = now_jst().strftime("%Y-%m-%d %H:%M:%S")
    n = 0
    for nid in note_ids:
        c = l = None
        try:
            html = fetch(f"https://note.com/feature_tomorrow/n/{nid}?t={int(time.time())}")
            m = re.findall(r'(likeCount|commentCount)\\?":([0-9]+)', html)
            for k, v in m:
                if k == "likeCount":
                    l = int(v)
                elif k == "commentCount":
                    c = int(v)
        except Exception as e:
            print(f"取得失敗 {nid}: {e}", file=sys.stderr)
        if c is None and l is None:
            continue
        try:
            con.execute("INSERT INTO samples(ts,note_id,comment_count,like_count) VALUES(?,?,?,?)",
                        (ts, nid, c, l))
            n += 1
        except sqlite3.IntegrityError:
            pass
    con.commit()
    print(f"collect: {n} 記事を {ts} 付けで保存")
    return 0

def report():
    con = db()
    rows = con.execute(
        "SELECT note_id, comment_count, like_count FROM samples ORDER BY ts").fetchall()
    if not rows:
        print("データなし。先に collect を実行してください。"); return
    latest = {}
    for nid, c, l in rows:
        latest[nid] = (c, l)
    print(f"=== 往来レポート {now_jst().strftime('%m/%d %H:%M')} JST ===")
    print(f"監視記事数: {len(latest)}")
    for nid, (c, l) in latest.items():
        print(f"  {nid[:12]}  💬{c if c is not None else '?'}  ♡{l if l is not None else '?'}")
    # 増減トレンド: comment_count の時系列変化
    trend = con.execute(
        "SELECT ts, note_id, comment_count FROM samples ORDER BY ts").fetchall()
    print("=== commentCount 増減 ===")
    for nid in dict.fromkeys(t[1] for t in trend):
        seq = [(t[0], t[2]) for t in trend if t[1] == nid and t[2] is not None]
        if len(seq) < 2:
            continue
        deltas = []
        for i in range(1, len(seq)):
            d = seq[i][1] - seq[i-1][1]
            if d:
                deltas.append(f"{seq[i][0][5:16]}:{d:+d}")
        print(f"  {nid[:12]}: {' '.join(deltas) if deltas else '変化なし'}")


def correlation():
    """commentCount と likeCount の増分の相関を分析する（往来が往来を生む検証）。"""
    con = db()
    rows = con.execute("SELECT ts, note_id, comment_count, like_count FROM samples ORDER BY ts").fetchall()
    if len(rows) < 2:
        print("データ不足（2サンプル以上必要）。先に collect を実行してください。")
        return
    # 記事ごとに増分を計算
    deltas = {}  # nid -> list of (d_comment, d_like)
    prev = {}
    for ts, nid, c, l in rows:
        if nid in prev:
            pc, pl = prev[nid]
            if c is not None and pc is not None:
                dc = c - pc
            else:
                dc = 0
            if l is not None and pl is not None:
                dl = l - pl
            else:
                dl = 0
            deltas.setdefault(nid, []).append((dc, dl))
        prev[nid] = (c, l)
    print(f"=== 往来相関分析 {now_jst().strftime('%m/%d %H:%M')} JST ===")
    for nid, ds in deltas.items():
        cc = sum(1 for dc, dl in ds if dc > 0)
        lc = sum(1 for dc, dl in ds if dl > 0)
        both = sum(1 for dc, dl in ds if dc > 0 and dl > 0)
        print(f"  {nid[:12]}: comment増 {cc}回 / like増 {lc}回 / 同時 {both}回 (samples {len(ds)})")

def serve_html():
    con = db()
    rows = con.execute(
        "SELECT ts, note_id, comment_count, like_count FROM samples ORDER BY ts").fetchall()
    latest = {}
    for ts, nid, c, l in rows:
        latest[nid] = (ts, c, l)
    tr = []
    for nid in dict.fromkeys(t[1] for t in rows):
        seq = [(t[0], t[2]) for t in rows if t[1] == nid and t[2] is not None]
        tr.append((nid, seq))
    body = ["<h2>往来ボット2.0 — 履歴</h2>",
            f"<p>{len(rows)}サンプル・{len(latest)}記事</p>",
            "<table border=1 cellpadding=4><tr><th>記事</th><th>最終採取</th><th>💬</th><th>♡</th></tr>"]
    for nid, (ts, c, l) in latest.items():
        body.append(f"<tr><td>{escape(nid[:12])}</td><td>{escape(ts)}</td><td>{c if c is not None else '?'}</td><td>{l if l is not None else '?'}</td></tr>")
    body.append("</table>")
    body.append("<h3>commentCount 増減</h3><ul>")
    for nid, seq in tr:
        if len(seq) < 2:
            continue
        ds = [f"{t[5:16]}:{seq[i][1]-seq[i-1][1]:+d}" for i, t in enumerate(seq) if i and seq[i][1] != seq[i-1][1]]
        body.append(f"<li>{escape(nid[:12])}: {escape(' '.join(ds)) if ds else '変化なし'}</li>")
    body.append("</ul>")
    return "\n".join(body)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["collect", "report", "html", "correlation"])
    a = ap.parse_args()
    if a.cmd == "collect":
        sys.exit(collect())
    if a.cmd == "report":
        report()
    elif a.cmd == "correlation":
        correlation()
    else:
        print(serve_html())

if __name__ == "__main__":
    main()
