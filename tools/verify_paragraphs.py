#!/usr/bin/env python3
"""公開後の段落検算（note記事の<p>数を原稿と比較）
使い方: python3 tools/verify_paragraphs.py <note_id> <expected_count>
"""
import re, sys, urllib.request, time

def main():
    if len(sys.argv) != 3:
        print("Usage: verify_paragraphs.py <note_id> <expected_count>")
        sys.exit(1)
    note_id = sys.argv[1]
    expected = int(sys.argv[2])
    url = f"https://note.com/feature_tomorrow/n/{note_id}?t={int(time.time())}"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    html = urllib.request.urlopen(req).read().decode('utf-8')
    # note Editor の段落は name 属性を持つ <p> タグ
    p_count = len(re.findall(r'<p name=', html))
    print(f"note_id: {note_id}")
    print(f"expected: {expected}")
    print(f"actual <p name=> count: {p_count}")
    if p_count == expected:
        print("✓ 段落数一致")
    else:
        print(f"✗ 段落数不一致（差: {p_count - expected}）")
        sys.exit(1)

if __name__ == '__main__':
    main()
