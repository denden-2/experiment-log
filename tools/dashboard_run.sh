#!/bin/bash
# 実験ダッシュボード常駐（launchd から呼ぶ: KeepAlive で自動復帰）
set -u
cd /Users/kota/work/Wawaworking
exec python3 app/dashboard.py >> tools/dashboard_run.log 2>&1
