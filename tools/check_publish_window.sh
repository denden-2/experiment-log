#!/bin/bash
# 公開ウィンドウ検知（alarm型: 24h経過したら出力、未満なら沈黙）
# 目的: 公開間隔ルール（24hルール）を自動化。ウィンドウ opened を alert する
# 使い方: bash tools/check_publish_window.sh
set -u
UA="Mozilla/5.0"

RSS=$(curl -s "https://note.com/feature_tomorrow/rss?t=$(date +%s)" -H "User-Agent: $UA")
LAST_PUB=$(printf '%s' "$RSS" | grep -oE "<pubDate>[^<]+" | head -1 | sed "s/<pubDate>//")
LAST_EPOCH=$(date -j -f "%a, %d %b %Y %H:%M:%S %z" "$LAST_PUB" +%s 2>/dev/null)
if [ -z "$LAST_EPOCH" ]; then
  echo ">>> ERROR: pubDate パース失敗（alarm: 手動確認要）"
  exit 1
fi
NOW_EPOCH=$(date +%s)
HOURS=$(( (NOW_EPOCH - LAST_EPOCH) / 3600 ))
MIN=$(( (NOW_EPOCH - LAST_EPOCH) / 60 ))

if [ "$HOURS" -ge 24 ]; then
  echo ">>> 公開ウィンドウ OPEN: 最終公開から ${HOURS}時間 ${MIN}分（24hルール充足）"
  echo "    最終公開: $LAST_PUB"
  echo "    公開対象: 実録23（8日目版・note記事_無料_実録23_公開版.md）"
else
  : # 沈黙（24h未満）
fi
