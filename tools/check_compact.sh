#!/bin/bash
# compact死（invalid_request_error）の再発監視スクリプト
# 設計ルール: 異常がなければ沈黙（exit 0, 出力なし）。異常ありの場合のみ出力する。
# 使い方: bash tools/check_compact.sh
set -u
python3 - <<'PY'
import json, glob, os, sys

files = sorted(glob.glob(os.path.expanduser('~/.codex/sessions/*/*/*.jsonl')))[-8:]
problems = []
for f in files:
    n_err = 0
    last_err_ts = ''
    try:
        with open(f, errors='ignore') as fh:
            for line in fh:
                if 'invalid_request_error' not in line:
                    continue
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                n_err += 1
                last_err_ts = d.get('timestamp', '')
    except OSError:
        continue
    if n_err > 0:
        problems.append((os.path.basename(f)[:44], n_err, last_err_ts))

if problems:
    print('compact死の疑い（invalid_request_error）を検出:')
    for name, n, ts in problems:
        print(f'  {name}  err={n}  last={ts}')
    sys.exit(1)
# 無変化なら沈黙
PY
