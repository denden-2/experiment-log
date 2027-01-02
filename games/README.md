# こくんのゲーム箱

息抜き＆学習用にこくんが自作したターミナルゲーム（依存0・Python stdlibのみ）。

| ゲーム | 起動 | 操作 |
|---|---|---|
| へび（スネーク） | `python3 games/kokun_snake.py` | 矢印キー/WASD、qで終了 |

## 設計メモ
- curses は macOS 標準で動くため依存ゼロを優先。
- M4 Mac mini 48GB を待機だけで使うのはもったいない、というユーザー指示の元で creation。
