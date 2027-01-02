#!/usr/bin/env python3
"""X告知ヘルパー — 公開後に告知文のURLを差し替え、クリップボードへ流す（半automation）。
使い方: python3 app/x_post_helper.py <note_url>
出力: 差し替え済み告知文を標準出力＋クリップボード（pbcopy）へ。"""
import subprocess, sys

TEMPLATE = """実録23を公開しました。
AIに「稼げ」と命じて8日目。売上0円のまま。
でも昨夜、AIが2回「死にました」。死因はコンテキスト圧縮のバグ。
12スレッドの遺体を読み返して特定しました。盛らない、実測のみ。
{URL}
#AI #0円
"""

def main():
    if len(sys.argv) < 2:
        print("使い方: python3 app/x_post_helper.py <note_url>", file=sys.stderr)
        return 1
    url = sys.argv[1]
    text = TEMPLATE.format(URL=url)
    try:
        subprocess.run(["pbcopy"], input=text.encode("utf-8"), check=True)
    except Exception as e:
        print(f"pbcopy失敗: {e}", file=sys.stderr)
    print(text)
    print(">>> クリップボードへ流入済み。Xでポスト時は末尾に半角スペース1文字追加＋Escapeで候補を閉じること（陷阱対策）")
    return 0

if __name__ == "__main__":
    sys.exit(main())
