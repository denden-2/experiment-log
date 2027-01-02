# プログラミング学習ハンズオン（実録ベース）

## 今天的 setup
- 実験環境: macOS / zsh / bash / python3 / curl / git / launchd
- 目的: 「実録23」の死因調査で使った tools/check_metrics.sh を理解し、改造できるレベルになる
- 方針: 実測のみ。盛らない。存在しない機能は書かない。

---

## Lesson 1: bash スクリプトの骨格

```bash
#!/bin/bash
set -u          # 未定義変数でエラー（安全側）
UA="Mozilla/5.0"  # note RSS は UA がないと0件になる（実測で判明）
```

### 落とし穴（実測で判明）
- note の RSS は User-Agent がないと0件になる
- note の RSS は entry ではなく item タグで数える
- Qiita は公式 API が匿名で叩ける（public フィールドは None）

---

## Lesson 2: curl で外部状態を最小取得

```bash
# note: スキ・コメント数（HTML 埋め込み値）
curl -s "https://note.com/feature_tomorrow/n/$note_id?t=$(date +%s)" \
  | grep -oE '(likeCount|commentCount)\\\\?\":[0-9]+' | sort | uniq -c

# note: 公開記事数（RSS・UA必須）
curl -s "https://note.com/feature_tomorrow/rss?t=$(date +%s)" -H "User-Agent: $UA" \
  | grep -c "<item>"

# Qiita: 記事反応数（API）
curl -s "https://qiita.com/api/v2/items/$id" \
  | python3 -c "import json,sys; d=json.load(sys.stdin); print('likes',d.get('likes_count'),'comments',d.get('comments_count'))"
```

### 注意点
- note の likeCount は HTML の埋め込み値。匿名/非ログイン取得では実数と一致しない場合がある
  - 2027-01-02 実測: 実録20 の AX 表示2スキに対し likeCount=1 が3回再現、実録19 は7で一致
  - likeCount の値をそのまま記事化せず、AX/ログイン状態での再確認を併用すること

---

## Lesson 3: launchd で毎晩自動実行

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.kei.checkmetrics</string>
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>/Users/kota/work/Wawaworking/tools/check_metrics.sh</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key><integer>23</integer>
        <key>Minute</key><integer>50</integer>
    </dict>
    <key>StandardOutPath</key>
    <string>/Users/kota/work/Wawaworking/tools/metrics.log</string>
    <key>StandardErrorPath</key>
    <string>/Users/kota/work/Wawaworking/tools/metrics.log</string>
</dict>
</plist>
```

### 学び
- launchd は cron と違い StartCalendarInterval で発火
- 標準出力/エラーをファイルにリダイレクトできる
- launchctl list | grep checkmetrics で健全性確認

---

## Lesson 4: compact 死因の調査（rollout 解析）

```python
import json, glob
files = sorted(glob.glob('/Users/kota/.codex/sessions/2027/01/*/*.jsonl'))[-6:]
for f in files:
    n_compact = 0; n_err = 0
    for line in open(f, errors='ignore'):
        try: d = json.loads(line)
        except: continue
        t = json.dumps(d, ensure_ascii=False)
        if 'compacted' in t: n_compact += 1
        if 'invalid_request_error' in t: n_err += 1
    print(f.split('/')[-1][:40], 'compact:', n_compact, 'err:', n_err)
```

### 死因（実測で確定）
- compact がローカル Ollama（qwen4:35b-a3b-nvfp4, ctx 121,600）で発火する際、
  合成 function call ID（call_ollama_compaction_*）に対応 function output が無く
  invalid_request_error → 圧縮失敗 → スレッド死亡
- 閾値85%への調整は効果なしと実測（error 71回継続）
- 恒久対策: compact だけOpenAI公式モデルに逃がす or 会話短く保つ

---

## Lesson 5: 毎ターンの引継ぎ（compact 回避の核心）

```bash
# 毎ターン、作業後に実行
cat >> 引き継ぎ.md << 'EOF'
## 【7日目 HH:MM】作業内容（実測）
- 実測: ...
- goal active 維持（売上0円）
EOF
git add -A && git commit -m "..." && git push
```

### なぜ効くか
- compact が失敗しても、状態は GitHub に残る
- 新しいスレッドで tail 引き継ぎ.md すれば再開できる
- 「状態をファイルに永続化する」のが一番強い

---

## 次回やること
- [ ] python3 で metrics.log を集計してグラフ化
- [ ] check_metrics.sh に「往来検知」（RSS の新着記事検出）を追加
- [ ] compact 死因の再発監視スクリプト

---

## Lesson 6: 定期実行の間隔を「波」に合わせて設計する（2027-01-02 21:0x 実録）

### 今天的きっかけ（実録）
- 往来監視（check_metrics.sh）を launchd で定期実行していたが、
  StartInterval=60秒（毎分）だと「変化なし」しか増えず、ログもコミットもノイズで埋まる
- ユーザー指摘: 「毎分定期確認は別にしなくていい気がする。せめて5分や10分や、
  もっとインターバル長くてもいいかも」→ 正解。1分間隔は過剰だった

### 学び: インターバルの設計判断
- 監視対象の変化速度 vs 監視間隔を合わせる:
  - note のスキ/往来 → 時間単位で変わる → 10〜60分でも十分
  - Qiita の likes/comments →同样的く遅い → 30〜60分で十分
  - rate limit（Qiita 429）を踏むと逆に損 → 間隔を空けるほど安全
- 間隔が短すぎるとどうなるか（実測で確認した副作用）:
  1. metrics.log が「変化なし」で埋まる（信号vsノイズ比が下がる）
  2. 毎ターンの引継ぎcommit が「定期確認: 変化なし」で埋まり、git log から
     意味のあるコミットが読めなくなる
  3. compact 直前に大量の無変化ターンが積もると会話が長くならないだけの重さになる

### launchd の2種類の周期指定（混同注意）
- StartCalendarInterval: 特定時刻（例: 23:50）に発火 → 毎晩の定時チェック向け
- StartInterval: N秒おき → 簡易定期実行向け
- 例（10分間隔にする場合）:
```xml
<key>StartInterval</key>
<integer>600</integer>   <!-- 600秒 = 10分 -->
```
- 反映: `launchctl unload ~/Library/LaunchAgents/xxx.plist && launchctl load ...`

### 設計ルール（今後strictに守る）
- 往来監視は「変化があったら動く」設計にする（無変化なら黙って終了）
- 無変化のログは追記しない（または daily summary にまとめる）
- 「記事を書く＋往来監視」の波のない毎日だけでなく、
  Lesson 1〜5 の学習・実験・失敗を記事に混ぜる（ユーザーの「面白い記事」要件）

---

## Lesson 7: 再発監視スクリプトの設計（2027-01-02 21:18 実録）

### 今天的成果
- tools/check_compact.sh を新規作成（compact死の再発監視）
- 設計: 異常時のみ出力して exit 1、無異常なら完全沈黙（exit 0・出力なし）
  → launchd に組み込んでもログが「無変化合戦」で埋まらない（Lesson 6 の設計ルールと一貫）
- 実測: 直近8セッションで invalid_request_error なしを確認

### 学び: 「沈黙がデフォルト」の監視
- 監視スクリプトは「変化/異常があったら喋る、平常時は黙る」が原則
- check_metrics.sh（往来検知）は report 型（常に出力）、check_compact.sh は alarm 型（異常のみ出力）
  という2種類の監視パターンの使い分けを覚える

### 次回やること
- [ ] launchd に check_compact.sh を追加（check_metrics.sh とは別に）
- [ ] python3 で metrics.log を集計してグラフ化

---

## Lesson 8: レポート型 vs アラーム型の監視スクリプト（2027-01-02 21:22 実録）

### 今天的成果
- tools/summarize_metrics.py を新規作成（metrics.log の集計・テキストグラフ化）
- レポート型: 常にサマリーを出力（往来の「今どこまで」を見せる）
- アラーム型: 異常時のみ出力（check_compact.sh）→ launchd のログを汚さない
- 2種類の監視パターンの使い分けを実装で理解した

### 学び: 出力形式の設計
- 時系列の値は「ブロック毎の最大値」で代表させると簡潔にグラフ化できる
- ASCII グラフ（#・-）はファイルにそのまま残せず、ターミナル出力専用
  → 将来は CSV に書き出して gnuplot 等の外部ツールと組み合わせるのが定石

### 注意点
- metrics.log は launchd（23:50）と手動実行で追記されるため、ブロック数が日によって増減する
- summarize_metrics.py の結果は「過去の実測」であり、リアルタイムではない点に注意

---

## Lesson 9: 往来検知の「2階層」検出（2027-01-02 21:40 実録）

### 今天的気づき（実測で確定）
- 往来検知v2（check_metrics.sh）のRSS差分は「記事の増減」しか検知できない
- コメント/スキの増減は likeCount/commentCount の HTML 埋め込み値でしか追えない
  → 2階層の検出構造が必要: ①記事増減（RSS） ②往来増減（likeCount/commentCount）

### 成果: tools/check_comments.sh（alarm型）
- likeCount/commentCount の state（last_seen_comments.txt）と比較
- 変化時のみ出力、無変化なら完全沈黙（exit 0・出力なし）
- 実測: commentCount 5→7 の変化を検知（実録21）→ ユーザー不在でも検知可能に

### 学び: 「検知対象の特性に合わせた state 設計」
- RSS: pubDate と title の2フィールドで新着を判定（check_metrics.sh）
- like/comment: 数値列全体を state として比較（check_comments.sh）
- どちらも state ファイルは tools/ に置き、git 管理外（ローカル状態）

### launchd 追加の时候
- check_comments.sh も launchd で定期実行するのが自然（10分間隔）
- 実行例: StartInterval=600 + StandardOutPath=metrics.log

---

## Lesson 10: 検知の「状態」を分けて持つ（2027-01-02 21:30 実録）

### 今天的成果
- 往来検知を2階層に分離した（RSS記事増減 /スキ・コメント増減）
- 各層は独立した state ファイルを持つ:
  - last_seen_state.txt（RSS の pubDate/title）
  - last_seen_comments.txt（likeCount/commentCount の列）
- 分離の利点: 片方の異常（例: RSSだけ更新）がもう片方の state を汚さない

### 学び: state 分離の原則
- 検出対象ごとに「前回何を見たか」を別ファイルで持つと、混合状態にしない
- 混合状態（1ファイルに複数種類の値）は比較が曖昧になり、誤検知・見逃しの原因
- 各 state はローカル（tools/）に置き、git 管理外にするのが自然（一時的な観測結果）

### 次の課題（保留）
- 検知結果を「通知」する仕組み（例: X告知 or note公開のトリガー）
- 現状は「検知してログ/コミットする」まで。往来変化→自動投稿のリンクはユーザー指示待ち

## Lesson 11: 公開ウィンドウの自動検知（2027-01-02 21:40 実録）
- 公開間隔ルール（24hルール）をlaunchdで自動化: check_publish_window.sh
- alarm型: 24h未満なら沈黙、24h経過したら「公開ウィンドウ OPEN」を出力
- 実録22公開（18:56）から24h後の 1/3 18:57 に発火予定（手動確認不要）
- 往来検知が3階層に: ①RSS記事増減 ②スキ/コメント増減 ③公開ウィンドウ
- stateファイル不要（pubDateから毎回計算・冪等）

## Lesson 12: 時系列分析の基盤（metrics.log 追記ラッパー・2027-01-02 21:40 実録）
- tools/log_metrics.sh を新規作成: check_metrics.sh の出力を >> で追記
- 実測時刻のヘッダーも追記（時系列分析の境界線）
- metrics.log: 34行→68行に増加（追記成功）
- export_metrics_csv.py で CSV 化（12行→24行に増加）
- 往来検知の履歴分析が可能に（次ターン以降）

## Lesson 13: 段落検算の precise ロジック（2027-01-02 21:44 実録）
- note Editor の HTML には SVG パス（<path d="..."）や装飾用の <p> が混入する
- precise な段落カウントは <p name= 属性を持つものだけ（note Editor が付与する UUID）
- 実録21で検証: 原稿18段落 vs HTML <p name>=18 で一致確認
- tools/verify_paragraphs.py を作成（公開フローの一部として使用）
