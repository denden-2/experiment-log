#!/usr/bin/env python3
"""metrics.log を集計してテキストグラフ化する。
設計: レポート型（常にサマリー出力）。往来検知のreport型 complements check_compact.sh のalarm型。"""
import re
from collections import defaultdict

LOG = "/Users/kota/work/Wawaworking/tools/metrics.log"

# セクション（=== で区切られたブロック）ごとに集計
blocks = []
cur = []
for line in open(LOG, errors="ignore"):
    if line.startswith("==="):
        if cur:
            blocks.append(cur)
        cur = [line.strip()]
    elif cur:
        cur.append(line.rstrip("\n"))
if cur:
    blocks.append(cur)

# 各ブロックの like/comment 値を抽出して時系列にする
likes_seq = []
comments_seq = []
for b in blocks:
    text = "\n".join(b)
    lk = [int(x) for x in re.findall(r'likeCount\\?":(\d+)', text)]
    cm = [int(x) for x in re.findall(r'commentCount\\?":(\d+)', text)]
    if lk:
        likes_seq.append(max(lk))   # 1記事あたり最大値を代表値に
    if cm:
        comments_seq.append(max(cm))

def bar(v, width=40):
    return "#" * min(v, width)

print("=== metrics.log サマリー ===")
print(f"ブロック数: {len(blocks)}")
print()
print("likeCount（各ブロック最大値の時系列）:")
for i, v in enumerate(likes_seq):
    print(f"  #{i+1:>2} {bar(v)} {v}")
print()
print("commentCount（同上）:")
for i, v in enumerate(comments_seq):
    print(f"  #{i+1:>2} {'-' * min(v, 40)} {v}")
print()
# compact検知の記録
compact_blocks = [b for b in blocks if "compact" in b[0].lower() or "compact" in "\n".join(b).lower()]
print(f"compact監視ブロック: {len(compact_blocks)}件")
for b in compact_blocks:
    print("  " + b[0])
