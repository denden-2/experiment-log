#!/usr/bin/env python3
"""metrics.log を CSV に正規化する（レポート型・冪等）
出力: tools/metrics.csv（列: timestamp, source, id, metric, value）
"""
import re, sys, pathlib

LOG = pathlib.Path('/Users/kota/work/Wawaworking/tools/metrics.log')
OUT = pathlib.Path('/Users/kota/work/Wawaworking/tools/metrics.csv')

def main():
    text = LOG.read_text(encoding='utf-8', errors='replace')
    # ブロックを空行で区切り
    rows = []
    cur_ts = None
    cur_section = None
    for line in text.splitlines():
        m = re.search(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) JST', line)
        if '実測時刻' in line and m:
            cur_ts = m.group(1)
        m2 = re.search(r'note: (\w+) の', line)
        if m2:
            cur_section = ('note', m2.group(1))
        m3 = re.search(r' Qiita: .*?([0-9a-f]{13}):', line)
        if m3:
            cur_section = ('qiita', m3.group(1))
        m4 = re.search(r'(likeCount|commentCount)\\?":(\d+)', line)
        if m4 and cur_section and cur_section[0] == 'note':
            rows.append((cur_ts or '', cur_section[0], cur_section[1], m4.group(1), m4.group(2)))
        m5 = re.search(r'([0-9a-f]{13}): likes (\d+) comments (\d+)', line)
        if m5:
            rows.append((cur_ts or '', 'qiita', m5.group(1), 'likes', m5.group(2)))
            rows.append((cur_ts or '', 'qiita', m5.group(1), 'comments', m5.group(3)))
        m6 = re.search(r'^\s*(\d+)\s*$', line) and '記事数' in text
        if '記事数:' in line:
            v = re.search(r'記事数: (\d+)', line)
            if v:
                rows.append((cur_ts or '', 'rss', 'note_total', 'items', v.group(1)))
    OUT.write_text('timestamp,source,id,metric,value\n' + '\n'.join(','.join(map(str, r)) for r in rows) + '\n', encoding='utf-8')
    print(f'CSV export: {len(rows)} rows -> {OUT}')

if __name__ == '__main__':
    main()
