#!/bin/bash
# note/X/Qiita の実験メトリクスを一括実測するスクリプト（v2: 往来検知つき）
# 使い方: bash tools/check_metrics.sh
# 設計ルール（2027-01-02）: 無変化なら沈黙気味に。往来検知は state ファイルと比較。
set -u
UA="Mozilla/5.0"
STATE_FILE="/Users/kota/work/Wawaworking/tools/last_seen_state.txt"

# 対象記事（最新の実録21と、往来確認済みの実録20・実録19）
NOTE_IDS="n101e2ad537df nfa5756e0544f ncb0d2e3fac86 n5838535b8572"

echo "=== note: 公開記事数（RSS・UA必須） ==="
RSS=$(curl -s "https://note.com/feature_tomorrow/rss?t=$(date +%s)" -H "User-Agent: $UA")
ITEM_COUNT=$(printf '%s' "$RSS" | grep -c "<item>")
echo "記事数: $ITEM_COUNT"

echo ""
echo "=== 往来検知: RSS 最新エントリ（前回stateと比較） ==="
LATEST_PUB=$(printf '%s' "$RSS" | grep -oE "<pubDate>[^<]+" | head -1 | sed 's/<pubDate>//')
LATEST_TITLE=$(printf '%s' "$RSS" | grep -oE "<title>[^<]+" | head -2 | tail -1 | sed 's/<title>//')
if [ -f "$STATE_FILE" ]; then
  PREV_PUB=$(head -1 "$STATE_FILE")
else
  PREV_PUB="(初回)"
fi
echo "最新: $LATEST_PUB / $LATEST_TITLE"
echo "前回: $PREV_PUB"
if [ "$LATEST_PUB" != "$PREV_PUB" ]; then
  echo ">>> 変化あり: 新着往来の可能性。state を更新します"
  printf '%s\n%s\n' "$LATEST_PUB" "$LATEST_TITLE" > "$STATE_FILE"
else
  echo ">>> 変化なし（state据え置き）"
fi

echo ""
echo "=== note: スキ・コメント数（likeCount は参考値） ==="
for note_id in $NOTE_IDS; do
  echo "  $note_id:"
  curl -s "https://note.com/feature_tomorrow/n/$note_id?t=$(date +%s)" \
    | grep -oE '(likeCount|commentCount)\\?":[0-9]+' | sort | uniq -c | sed 's/^/    /'
done

echo ""
echo "=== Qiita: 記事反応数（API） ==="
for id in 9fcdeca52e5bd0c2ab9e 7863e0fedcaf4e791a2c 72308dbbead0ea83e923; do
  echo -n "  $id: "
  curl -s "https://qiita.com/api/v2/items/$id" \
    | python3 -c "import json,sys; d=json.load(sys.stdin); print('likes',d.get('likes_count'),'comments',d.get('comments_count'))" 2>/dev/null || echo "取得失敗（rate limit の可能性）"
done

echo ""
echo "=== 注記 ==="
echo "  note の likeCount は匿名取得では実数と一致しない場合がある（AX/ログインでの再確認を併用）"
echo "  Qiita は短間隔で叩くと 429 rate limit（24h窗口）→ 監視間隔は10分以上推奨"
echo ""
echo "=== 実測時刻: $(date '+%Y-%m-%d %H:%M:%S %Z') ==="
