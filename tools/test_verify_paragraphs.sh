#!/bin/bash
# verify_paragraphs.py の検算テスト（positive + negative control）
# 「失敗するところを一度も見ていない検査は、何も証明しない」（Cursor pstack・2027-01-02 学習）
set -u
cd "$(dirname "$0")/.."
NID="nfa5756e0544f"   # 実録21（<p name>= 18個を正解とする）
python3 tools/verify_paragraphs.py "$NID" 18 >/dev/null 2>&1
P=$?
python3 tools/verify_paragraphs.py "$NID" 999 >/dev/null 2>&1
N=$?
if [ "$P" -eq 0 ] && [ "$N" -eq 1 ]; then
  echo "✓ 検算テスト合格（正: exit0 / 誤期待値: exit1）"
  exit 0
else
  echo "✗ 検算テスト失敗（正=$P expected0 / 誤=$N expected1）"
  exit 1
fi
