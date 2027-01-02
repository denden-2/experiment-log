#!/bin/bash
# check_metrics.sh の出力を metrics.log に追記するラッパー（時系列分析用）
# 使い方: bash tools/log_metrics.sh
bash /Users/kota/work/Wawaworking/tools/check_metrics.sh >> /Users/kota/work/Wawaworking/tools/metrics.log 2>&1
echo "=== 実測時刻: $(date '+%Y-%m-%d %H:%M:%S') JST ===" >> /Users/kota/work/Wawaworking/tools/metrics.log
echo "" >> /Users/kota/work/Wawaworking/tools/metrics.log
