#!/bin/bash
# 往来ボット2.0 の定期採取（launchd から呼ぶ: 30分間隔）
set -u
cd /Users/kota/work/Wawaworking
python3 app/traffic_bot.py collect >> tools/traffic_collect.log 2>&1
