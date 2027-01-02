#!/bin/bash
# note記事の likeCount/commentCount 変化を検知する（alarm型: 変化時のみ出力）
# 目的: 往来検知v2（RSS記事増減）の限界を補完し、コメント/スキ増を検出
# 使い方: bash tools/check_comments.sh
set -u
UA="Mozilla/5.0"
STATE_FILE="/Users/kota/work/Wawaworking/tools/last_seen_comments.txt"
NOTE_IDS="n101e2ad537df nfa5756e0544f ncb0d2e3fac86 n5838535b8572"

CUR=$(for id in $NOTE_IDS; do
  curl -s "https://note.com/feature_tomorrow/n/$id?t=$(date +%s)" -H "User-Agent: $UA" \
    | grep -oE '(likeCount|commentCount)\\?":[0-9]+' | sort | uniq -c | awk '{print $1":"$2}' | tr '\n' ' '
  echo " <- $id"
done | tr -d '\n')

PREV=""
[ -f "$STATE_FILE" ] && PREV=$(cat "$STATE_FILE")

if [ "$CUR" != "$PREV" ]; then
  echo ">>> 往来変化（スキ/コメント数）を検知:"
  echo "$CUR"
  printf '%s' "$CUR" > "$STATE_FILE"
else
  : # 沈黙
fi
