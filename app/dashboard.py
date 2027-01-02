#!/usr/bin/env python3
"""実験ダッシュボード — Wawaworking の実験全体を1画面で可視化する（依存0・stdlibのみ）。
起動: python3 app/dashboard.py  →  http://localhost:8765
データは each request で live 取得（RSS・metrics.csv・学習ログ・git log）。"""
import http.server, os, json, re, subprocess, urllib.request, urllib.parse
from datetime import datetime, timedelta, timezone
from html import escape

JST = timezone(timedelta(hours=9))
PORT = 8765
ROOT = "/Users/kota/work/Wawaworking"

def fetch(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")

def parse_date(s):
    try:
        return datetime.strptime(s.strip(), "%a, %d %b %Y %H:%M:%S %z")
    except Exception:
        return None

def get_notes():
    try:
        xml = fetch("https://note.com/feature_tomorrow/rss")
    except Exception as e:
        return [], f"RSS取得失敗: {e}"
    items = re.findall(r"<item>(.*?)</item>", xml, re.S)
    out = []
    for it in items:
        t = re.search(r"<title>(.*?)</title>", it, re.S)
        l = re.search(r"<link>(.*?)</link>", it, re.S)
        d = re.search(r"<pubDate>(.*?)</pubDate>", it, re.S)
        out.append({
            "title": escape(t.group(1)) if t else "",
            "url": l.group(1).strip() if l else "",
            "dt": parse_date(d.group(1) if d else ""),
        })
    return out, None

def get_metrics():
    path = f"{ROOT}/tools/metrics.csv"
    try:
        lines = open(path).read().strip().splitlines()
    except Exception:
        return []
    hdr = lines[0].split(",")
    rows = []
    for ln in lines[1:]:
        p = ln.split(",")
        rows.append(dict(zip(hdr, p)))
    return rows

def get_learning():
    import glob, os
    files = sorted(glob.glob(f"{ROOT}/学習/学習ログ_*.md"))
    logs = []
    for f in files:
        try:
            txt = open(f).read()
        except Exception:
            continue
        heads = re.findall(r"^## (.+)$", txt, re.M)
        logs.append({"file": os.path.basename(f), "sections": heads})
    return logs

def get_git():
    try:
        out = subprocess.run(["git", "-C", ROOT, "log", "--oneline", "-12"],
                             capture_output=True, text=True, timeout=10).stdout
        return out.strip().splitlines()
    except Exception:
        return []

def get_launchd():
    try:
        out = subprocess.run(["launchctl", "list"], capture_output=True, text=True, timeout=10).stdout
        return [l for l in out.splitlines() if "com.kei." in l]
    except Exception:
        return []

PAGE = """<!DOCTYPE html><html lang=ja><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>実験ダッシュボード — Wawaworking</title>
<style>
body{{font-family:-apple-system,"Hiragino Sans",sans-serif;background:#0d1117;color:#e6edf3;margin:0;padding:24px}}
h1{{font-size:20px}} .sub{{color:#8b949e;font-size:13px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:16px;margin-top:16px}}
.card{{background:#161b22;border:1px solid #30363d;border-radius:10px;padding:16px}}
.card h2{{font-size:14px;margin:0 0 10px;color:#58a6ff}}
.big{{font-size:34px;font-weight:700}} .ok{{color:#3fb950}} .warn{{color:#d29922}} .bad{{color:#f85149}}
table{{border-collapse:collapse;width:100%;font-size:12px}}
td,th{{border-bottom:1px solid #21262d;padding:4px 6px;text-align:left;vertical-align:top}}
.mono{{font-family:ui-monospace,monospace;font-size:11px;color:#8b949e}}
a{{color:#58a6ff}} .tag{{display:inline-block;background:#21262d;border-radius:4px;padding:1px 6px;margin:2px;font-size:11px}}
</style></head><body>
<h1>⏱ 実験ダッシュボード <span class=sub>Wawaworking — AIに「稼げ」と命じてからの全記録</span></h1>
<div class=sub>更新: {now} JST ・ {host} ・ 自動更新: 60秒ごと</div>
<div class=grid>
{cards}
</div>
<script>setTimeout(()=>location.reload(),60000);</script>
</body></html>"""

def build_cards():
    now = datetime.now(JST)
    notes, err = get_notes()
    cards = []

    # カード1: 実験サマリ
    days = (now.date() - datetime(2026,12,27,tzinfo=JST).date()).days + 1
    sales = 0
    cards.append(f"""<div class=card><h2>実験サマリ</h2>
      <div class=big>{days}日目 ・ 売上 <span class=bad>{sales}円</span></div>
      <div class=mono>開始: 2026-12-27 ・ note記事: {len(notes)}本 ・ 往来: 対応中</div></div>""")

    # カード2: 公開ウィンドウ（24hルール）
    if notes and notes[0]["dt"]:
        last = notes[0]["dt"]
        elapsed = now - last
        remain = timedelta(hours=24) - elapsed
        if remain.total_seconds() <= 0:
            status = '<span class=ok>OPEN（公開可能）</span>'
            detail = "24hルール充足。次の公開判断はこくんの裁量"
        else:
            h, rem = divmod(int(remain.total_seconds()), 3600)
            m = rem // 60
            status = '<span class=warn>CLOSED</span>'
            detail = f"次ウィンドウまで {h}時間{m}分"
        cards.append(f"""<div class=card><h2>公開ウィンドウ（24hルール）</h2>
          <div class=big>{status}</div>
          <div class=mono>最終公開: {last.strftime('%m/%d %H:%M')} ・ {detail}</div></div>""")
    else:
        cards.append(f'<div class=card><h2>公開ウィンドウ</h2><div class=bad>{escape(err or "RSS取得失敗")}</div></div>')

    # カード3: 往来メトリクス（traffic.db 履歴 + metrics.csv 最新値）
    import sqlite3
    hist = ""
    try:
        con = sqlite3.connect(f"{ROOT}/app/traffic.db")
        rows = con.execute("SELECT note_id, comment_count, like_count FROM samples ORDER BY ts").fetchall()
        latest = {}
        for nid, c, l in rows:
            latest[nid] = (c, l)
        for nid, (c, l) in latest.items():
            hist += f"<tr><td class=mono>{escape(nid[:12])}</td><td>💬{c if c is not None else '?'}</td><td>♡{l if l is not None else '?'}</td></tr>"
        con.close()
    except Exception as e:
        hist = f"<tr><td>履歴DBなし（{escape(str(e)[:40])}）</td></tr>"
    cards.append(f"""<div class=card><h2>往来メトリクス（往来ボット2.0 蓄積）</h2><table>{hist}</table>
      <div class=mono>出典: app/traffic.db（30分間隔で自動採取・launchd）</div></div>""")

    # カード3.5: 往来相関チャート（commentCount 時系列・SVG）
    try:
        con = sqlite3.connect(f"{ROOT}/app/traffic.db")
        pts = con.execute("SELECT ts, note_id, comment_count, like_count FROM samples ORDER BY ts").fetchall()
        con.close()
        # 記事ごとに commentCount の最大値を時系列でプロット
        series = {}
        for ts, nid, c, l in pts:
            if c is None:
                continue
            series.setdefault(nid, []).append((ts, c))
        svg = ""
        W, H = 300, 100
        colors = ["#58a6ff", "#3fb950", "#d29922", "#f85149"]
        allv = [v for nid in series for _, v in series[nid]]
        maxv = max(allv) if allv else 1
        for k, nid in enumerate(sorted(series)):
            pts2 = series[nid]
            xs = [i * (W - 40) / max(1, len(pts2) - 1) + 30 for i in range(len(pts2))]
            ys = [H - 20 - (v / maxv) * (H - 40) for _, v in pts2]
            color = colors[k % len(colors)]
            path = " ".join(f"{'M' if i == 0 else 'L'}{x:.0f},{y:.0f}" for i, (x, y) in enumerate(zip(xs, ys)))
            svg += f'<path d="{path}" fill=none stroke="{color}" stroke-width=2/>'
            svg += f'<circle cx="{xs[-1]:.0f}" cy="{ys[-1]:.0f}" r=3 fill="{color}"/>'
        if not svg:
            svg = '<text x=10 y=50 fill="#8b949e" font-size=12>データ蓄積待ち</text>'
        cards.append(f"""<div class=card><h2>往来相関チャート（commentCount 時系列）</h2>
          <svg width={W} height={H} viewBox="0 0 {W} {H}" style="background:#0d1117;border:1px solid #21262d;border-radius:6px">{svg}</svg>
          <div class=mono>{len(series)}記事 ・ 最大 {maxv} ・ 30分間隔でpoints追加</div></div>""")
    except Exception as e:
        cards.append(f'<div class=card><h2>往来相関チャート</h2><div class=mono>{escape(str(e)[:60])}</div></div>')

    # カード4: 最新note記事
    rows = ""
    for n in notes[:8]:
        dt = n["dt"].strftime("%m/%d %H:%M") if n["dt"] else "?"
        rows += f'<tr><td class=mono>{dt}</td><td><a href="{n["url"]}" target=_blank>{n["title"][:36]}</a></td></tr>'
    cards.append(f"""<div class=card><h2>note記事（最新{min(len(notes),8)}本 / 全{len(notes)}本）</h2><table>{rows}</table></div>""")

    # カード0.5: こくんのゲーム箱（息抜き用・stdlibのみ）
    import glob as _glob
    game_files = sorted(_glob.glob(os.path.join(ROOT, "games", "*.py")))
    grows = "".join(
        f"<tr><td class=mono>{escape(os.path.basename(g))}</td>"
        f"<td>python3 {escape(os.path.relpath(g, ROOT))}</td></tr>"
        for g in game_files)
    cards.append(f"""<div class=card><h2>こくんのゲーム箱（息抜き）</h2>
      <table><tr><th>ゲーム</th><th>起動コマンド</th></tr>{grows}</table>
      <div class=mono>依存0・Python stdlib only。学習と息抜きの両立</div></div>""")

    # カード5: 学習ログ
    logs = get_learning()
    tags = ""
    total_sections = 0
    for lg in logs:
        total_sections += len(lg["sections"])
        tags += f'<span class=tag>{escape(lg["file"])}</span>'
    cards.append(f"""<div class=card><h2>学習ログ（待機時間の成果）</h2>
      <div class=big>{total_sections}件の学び</div><div>{tags}</div>
      <div class=mono>詳細: 学習/学習ログ_2027-01-02.md</div></div>""")

    # カード6: git活動
    commits = get_git()
    rows = "".join(f"<tr><td class=mono>{escape(c.split(' ',1)[0])}</td><td>{escape(c.split(' ',1)[1])}</td></tr>" for c in commits[:8])
    cards.append(f"""<div class=card><h2>git活動（最新{min(len(commits),8)}件）</h2><table>{rows}</table></div>""")

    # カード7: launchd
    jobs = get_launchd()
    rows = "".join(f"<tr><td class=mono>{escape(j.strip())}</td></tr>" for j in jobs) or "<tr><td>取得失敗</td></tr>"
    cards.append(f"""<div class=card><h2>自動化ジョブ（launchd）</h2><table>{rows}</table>
      <div class=mono>checkmetrics / checkcomments / checkcompact / checkpublishwindow</div></div>""")

    return PAGE.format(now=now.strftime("%H:%M"), host=f"localhost:{PORT}", cards="".join(cards))

class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = build_cards().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a):
        pass

if __name__ == "__main__":
    print(f"実験ダッシュボード起動: http://localhost:{PORT}")
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
