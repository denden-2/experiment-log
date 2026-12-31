#!/bin/bash
# note/X の実験メトリクスを一括実測するスクリプト
# 使い方: bash tools/check_metrics.sh
set -u
UA="Mozilla/5.0"

echo "=== note: 実録18（n5c7c06e28daf）のスキ・コメント数 ==="
curl -s "https://note.com/feature_tomorrow/n/n5c7c06e28daf?t=$(date +%s)" \
  | grep -oE '(likeCount|commentCount)\\?":[0-9]+' | sort | uniq -c

echo ""
echo "=== note: 公開記事数（RSS・UA必須） ==="
curl -s "https://note.com/feature_tomorrow/rss?t=$(date +%s)" -H "User-Agent: $UA" \
  | grep -c "<item>"

echo ""
echo "=== Qiita: 記事の反応数（API） ==="
curl -s "https://qiita.com/api/v2/items/9fcdeca52e5bd0c2ab9e" \
  | python3 -c "import json,sys; d=json.load(sys.stdin); print('likes:',d.get('likes_count'),'comments:',d.get('comments_count'))"

echo ""
echo "=== 実測時刻: $(date '+%Y-%m-%d %H:%M:%S %Z') ==="

echo ""
echo "=== note: 最新記事のスキ・コメント数（n0d1cd8aeb900 実録17） ==="
curl -s "https://note.com/feature_tomorrow/n/n0d1cd8aeb900?t=$(date +%s)" \
  | grep -oE '(likeCount|commentCount)\\?":[0-9]+' | sort | uniq -c

echo ""
echo "=== Qiita: 2本目の記事（7863e0fedcaf4e791a2c） ==="
curl -s "https://qiita.com/api/v2/items/7863e0fedcaf4e791a2c" \
  | python3 -c "import json,sys; d=json.load(sys.stdin); print('likes:',d.get('likes_count'),'comments:',d.get('comments_count'),'public:',d.get('public'))"
