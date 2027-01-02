# note記事の改行修正手順（恒久ルール）

## 背景（実測で判明）
- note editor への投入で改行が失われると、公開版が1段落に潰れる（実録22で発生、2027-01-02に修正済み）。
- 改行崩れの兆候: 公開側HTMLで本文 <p> が1個、段落区切りが「半角スペース2個」になっている。

## 正しい投入方法（確定済み）
1. Chrome（浩太プロファイル）で editor.note.com/notes/<記事ID>/edit/ を開く。
2. 本文欄は `.ProseMirror`（contenteditable）。
3. **`locator('.ProseMirror').first()` に `fill(本文)`** を実行する。
   - fill は改行込みで正常動作し、既存内容も置換される（実録22で514字→段落13を再現実測）。
   - タイトルは別途、同様に fill で全置換が安全。
4. 投入直後に段落数を検算する:
   `tab.playwright.evaluate(() => document.querySelector('.ProseMirror').querySelectorAll('p').length)`
   → 原稿の段落数と一致すること（実録22は13）。
5. 「一時保存」ボタンをクリック → 「保存しました」表示を確認。
6. 公開版への反映: 一時保存だけでは公開側が数分〜旧版のままのことがある。**「公開に進む」フローから更新保存する**のが確実。
7. 公開後 curl で検算: 公開側HTMLの本文 <p> 段落数が原稿と一致すること。

## 使ってはいけない方法（失敗実績あり）
- `document.execCommand` / `selectAll` / Range API: editor の evaluate（read-onlyスコープ）では使えない。
- setValue+paste フロー: 改行崩れリスクあり、以後禁止。
- typeText: caret が狂う既知の問題あり。

## 原稿の体裁ルール
- 1段落1〜3行＋段落間に空行。
- 本文は「1段落1〜3行＋空行」の Markdown 風プレーンテキストで書く。
