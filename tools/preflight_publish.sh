#!/bin/bash
# 公開前プリフライト — 実録23公開フローの全準備を検証する（1/3 18:57直前に実行）
# 使い方: bash tools/preflight_publish.sh
set -u
cd /Users/kota/work/Wawaworking
FAIL=0
echo "=== 実録23 公開前プリフライト ==="

# 1. 公開版本文の存在と段落数
if [ -f "note記事_無料_実録23_公開版.md" ]; then
  N=$(python3 tools/verify_paragraphs.py note記事_無料_実録23_公開版.md 2>/dev/null | tail -1)
  echo "[1] 公開版本文: あり ($N)"
else
  echo "[1] 公開版本文: なし → FAIL"; FAIL=1
fi

# 2. X告知下書き
if [ -f "X告知文_実録23_下書き.txt" ]; then echo "[2] X告知下書き: あり"; else echo "[2] X告知下書き: なし → FAIL"; FAIL=1; fi

# 3. X告知ヘルパー
if [ -f "app/x_post_helper.py" ]; then echo "[3] X告知ヘルパー: あり"; else echo "[3] X告知ヘルパー: なし → FAIL"; FAIL=1; fi

# 4. 公開ウィンドウ
bash tools/check_publish_window.sh >/dev/null 2>&1
RC=$?
if [ "$RC" -eq 0 ]; then echo "[4] 公開ウィンドウ: CLOSED（まだ公開不可）"; else echo "[4] 公開ウィンドウ: ERROR ($RC)"; FAIL=1; fi

# 5. RSS記事数
N=$(curl -s "https://note.com/feature_tomorrow/rss" -H "User-Agent: Mozilla/5.0" | grep -c "<item>")
NP=$((N + 1))
echo "[5] RSS記事数: ${N}（公開後 ${NP} 確認用）"

# 6. launchdジョブ生存
J=$(launchctl list | grep -c "com.kei.")
echo "[6] launchd com.kei.*: ${J}種"
[ "$J" -ge 4 ] || { echo "    → 4種未満に注意"; }

if [ "$FAIL" -eq 0 ]; then echo "=== プリフライト: 全てOK ==="; else echo "=== プリフライト: FAIL項目あり ==="; fi
exit $FAIL
