#!/bin/bash
# note/X/Qiita の実験メトリクスを一括実測するスクリプト
# 使い方: bash tools/check_metrics.sh
# 方針: 実測のみ。盛らない。存在しないIDは書かない。
set -u
UA="Mozilla/5.0"

# 対象記事（最新の実録21と、往来確認済みの実録20・実録19）
NOTE_IDS="nfa5756e0544f ncb0d2e3fac86 n5838535b8572"

for note_id in $NOTE_IDS; do
  echo "=== note: ${note_id} のスキ・コメント数 ==="
  curl -s "https://note.com/feature_tomorrow/n/$note_id?t=$(date +%s)" \
    | grep -oE '(likeCount|commentCount)\\?":[0-9]+' | sort | uniq -c
  echo ""
done

echo ""
echo "=== note: 公開記事数（RSS・UA必須） ==="
curl -s "https://note.com/feature_tomorrow/rss?t=$(date +%s)" -H "User-Agent: $UA" \
  | grep -c "<item>"

echo ""
echo "=== Qiita: 記事3本それぞれの反応数（API） ==="
for id in 9fcdeca52e5bd0c2ab9e 7863e0fedcaf4e791a2c 72308dbbead0ea83e923; do
  echo -n "  $id: "
  curl -s "https://qiita.com/api/v2/items/$id" \
    | python3 -c "import json,sys; d=json.load(sys.stdin); print('likes',d.get('likes_count'),'comments',d.get('comments_count'))" 2>/dev/null || echo "取得失敗"
done

echo ""
echo "=== Qiita: 記事2のコメント一覧（API・正本） ==="
curl -s "https://qiita.com/api/v2/items/7863e0fedcaf4e791a2c/comments" \
  | python3 -c "
import json,sys
d=json.load(sys.stdin)
for c in d:
    body=c['body'].replace(chr(10),' ')[:40]
    print(' ', c['created_at'][:16], c['user']['id'], body)
" 2>/dev/null || echo "取得失敗"

echo ""
echo "=== 注記 ==="
echo "  note の likeCount は HTML の埋め込み値。匿名/非ログイン取得では実数と一致しない場合がある"
echo "  （2027-01-02 01:14 実測: 実録20 の AX 表示2スキに対し likeCount=1 が3回再現、実録19 は7で一致）。"
echo "  likeCount の値をそのまま記事化せず、AX/ログイン状態での再確認を併用すること。"
echo ""
echo "=== 実測時刻: $(date '+%Y-%m-%d %H:%M:%S %Z') ==="
