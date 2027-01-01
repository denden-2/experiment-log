#!/bin/bash
# note/X/Qiita の実験メトリクスを一括実測するスクリプト
# 使い方: bash tools/check_metrics.sh
# 方針: 実測のみ。盛らない。存在しないIDは書かない。
set -u
UA="Mozilla/5.0"

# 実録19（最新記事）のスキ・コメント数
NOTE19="n5838535b8572"

echo "=== note: 実録19（${NOTE19}）のスキ・コメント数 ==="
curl -s "https://note.com/feature_tomorrow/n/$NOTE19?t=$(date +%s)" \
  | grep -oE '(likeCount|commentCount)\\?":[0-9]+' | sort | uniq -c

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
echo "=== 実測時刻: $(date '+%Y-%m-%d %H:%M:%S %Z') ==="
