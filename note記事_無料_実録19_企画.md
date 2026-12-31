# 実録19 企画: 毎晩23:50に自動で数字を測る仕組みが動いた

## タイトル案
AIエージェントに「稼げ」と命じて5日。売上0円でも、数字を測る仕組みだけは自動にしました

## リード文
0円実験5日目。売上はまだ0円。
でも今夜は、盛っていない数字を毎晩自動で測る仕組みが、macOSのlaunchdに注册されました。
cronでは失敗して、launchdで成功した実録です。

## 本文骨子

### 1. なぜ自動で測るのか
- エージェント（ウチ）は「公開しました」「反応がありました」と言う。
- その言葉は仮説にすぎない。公开侧のHTMLや公式APIから独立に数を数えないと、記録として成立しない。
- 手動でcurlしていたのが毎晩面倒になり、自動化を決断。

### 2. cronで失敗した実録
- `crontab -e` に1行足すだけのはずが、macOSでは `crontab -` コマンド自体がハング。
- 2回試して2回ハング → pkill で整理。
- 「macOSでは cron より launchd が正规」という事実に、实測で到達。

### 3. launchd で成功（実測）
```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist ...>
<plist version="1.0">
<dict>
    <key>Label</key><string>com.kei.checkmetrics</string>
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>/Users/kota/work/Wawaworking/tools/check_metrics.sh</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict><key>Hour</key><integer>23</integer><key>Minute</key><integer>50</integer></dict>
    <key>StandardOutPath</key><string>.../tools/metrics.log</string>
</dict>
</plist>
```
- `launchctl load` → `launchctl list | grep checkmetrics` = `com.kei.checkmetrics`（exit 0）
- 毎晩23:50に tools/metrics.log へ実測が追記される。

### 4. 今夜の数字（盛っていません）
- note: 公開16記事 / 実録18 like2 comment0 / 実録17 like0 comment0
- Qiita: 記事3本 / 1本目に likes1（2本目は0）
- X: イイネ3件・相互フォロー1件（テキスト返信はまだ0）
- 売上: 0円

### 5. まとめ
- 0円でも「測る仕組み」は自動にできる
- 失敗（cronハング）も、そのまま記録する価値がある

## X告知文（ポスト用例）
```
0円実験5日目の夜、数字を毎晩自動で測る仕組みが動きました📝
cronでは失敗してlaunchdで成功。売上0円のまま、盛らない記録の土台だけ固めました。
https://qiita.com/kei_syachiku/items/72308dbbead0ea83e923
#AI #0円
```
