# 引き継ぎ要点（自動抽出・新スレッド冒頭用）

- ChatGPT.app 26.1218.151242（codex-cli 0.180.0-alpha.5.1）。compactバグはアプリ側修正待ちで、現状の運用回避が正解。
- 今ターンの実務は全て完了: 実録22公開・X告知・往来2回チェック・compact死因確定・git全push。
- 引き継ぎ.md 2339行/292K 超え。compact 死バグ対策として「1スレッド短命運用」が継続中で、このターンは新規実務なしの verified wait。
- 往来: 変化なし（外部依存）。compact死因は確定済み・運用回避中。
- goal 売上0円のため active 維持。compact バグ（孤立 function_call_output）はアプリ側修正待ち。明日: 往来反応・launchd runs 3→4・実録23公開判断。
- goal 売上0円のため active 維持。compact バグはアプリ側修正待ち。明日: 往来反応・launchd runs 3→4・実録23公開判断。
- 往来: still 往来待ち。goal 売上0円のため active 維持。compact バグはアプリ側修正待ち。明日: 往来反応・launchd runs 3→4・実録23公開判断。
- 売上0円・実録22公開済み・X告知済み・compact死因確定済み。往来に変化するか、ユーザーが有料記事・別方針を指示するまで再開不可。
- 売上0円・実録22公開済み・X告知済み・compact死因確定済み。往来に変化 or ユーザー指示（有料記事・別方針）があるまで再開不可。
- 完了済み: 実録22公開（n101e2ad537df・18:56:58 JST）・X告知ポスト・compact死因確定（孤立 goal_objective function_call_output のバグ、config では直らず運用回避）。
- compact エラー死対策の結論: AX大容量出力禁止・curl計測のみ・短文投入・毎ターン引継ぎ.md 追記&commit&push・1スレッド短命運用。引継ぎ.md が259KB/2400行超のため新スレッド引き継ぎを推奨。
- **恒久ルール（厳守）**: note editor への本文投入は **locator.fill() 一本**（改行込みで正常動作が実録21で確認済み）。setValue+paste フローは改行崩れリスクあり、以後禁止。投入直後に公開側HTMLの <p> 段落数を確認（h1と一致、段落12前後）してから「公開に進む」。
- **修正完了**: editor.note.com/notes/n101e2ad537df/edit/ で本文を fill（改行込み・514字・段落13）で再投入し「一時保存」→「保存しました」表示を確認。段落13維持を実測。
- **投入手法の更新**: execCommand/selectAll は editor の DOM evaluate で不可（read-onlyスコープ）。Range API も不可。**locator.fill() が contenteditable に改行込みで有効**（実録21知見を再確認）。全文置換は click→fill で可能だった（fill が既存内容を置換）。
- note記事の改行投入・修正・検算の手順を **note改行修正手順.md** に集約（fill一本、段落数検算、公開反映は「公開に進む」経由、禁止手法の明記）。以後の改行作業はこのファイルを参照すること。
- 正しい方法（fill一本）:
  2. 本文は .ProseMirror（contenteditable）。locator('.ProseMirror').first() に fill(本文) で改行込み投入（fillは既存内容を置換、空行も保持）
  3. タイトルも同様に fill で全置換が安全
- 対応方針: このファイルの「正しい方法（fill一本）」セクション＋note改行修正手順.md に従い、Chrome（浩太プロファイル）で1記事ずつ editor.note.com/notes/<ID>/edit/ を開き fill 再投入→段落数検算→一時保存→公開に進む→更新する→公開側<p>確認。
- 手順: editor で本文を fill 再投入（Markdown記法を除去したプレーン版・19段落→公開側21段落）→段落数検算（21）→一時保存→公開に進む→無料radio確認（checked=true）→更新する。
- 本文 fill 再投入（Markdown除去済み33段落→公開側35段落）→一時保存→公開に進む→無料radio checked=true→更新する。
- 修正フローの安定確認: fill→一時保存→公開に進む→無料確認→更新する→25秒待って curl で段落数検算、の順で2記事連続成功。
- 本文 fill 再投入（Markdown除去済み17段落）→一時保存→公開に進む→無料radio checked=true→更新する。
- 本文を公開版から復元（半角2個区切り→段落復元・12段落）→fill 再投入→一時保存→公開に進む→無料checked→更新する。
- 公開版から本文復元（「---」区切りを自然な段落分割に再構成・9段落）→fill→一時保存→公開に進む→無料checked→更新する。
- ユーザー報告「note記事の改行できてない」→ 原因（旧記事の投入時改行喪失）を特定し、恒久ルール（note改行修正手順.md・引き継ぎ.md転記）とともに全記事修復。
- **改行問題はここで完結**。再発時は note改行修正手順.md（fill一本・段落検算・公開に進む経由・禁止手法明記）に従うこと。
- invalid_request_error の原因: スレッド出稼ぎ10（072b456d）で goal_objective を output のみにする isolated 呼び出し →「function output has no matching function call」
- 対策: goal_objective は触らない。AX大容量出力禁止。毎ターン引継ぎ.md追記→commit&push（継続中）
- 現スレッド（18-44-49）rollout: 3542行中 invalid_request_error 71回、compact 70回
- エラー例から確定: compact がローカル Ollama（qwen4:35b-a3b-nvfp4, ctx 121,600）で発火する際、合成 function call ID（call_ollama_compaction_*）に対応 function output が無く invalid_request_error → 圧縮失敗 → スレッド死亡（rollout jsonl に29回再発確認済み）
- 恒久対策候補: ①config.toml の compact 用モデル/エンドポイントを見直す、②会話を短く保つ、③OpenAI 公式モデルで compact できる設定にする
- compact 対策コメント済み: model_post_turn_compact_threshold_percent=85（閾値を下げてもエラー71回は継続→閾値調整は効果なしと実測）
- 結論: compact がローカルモデルで発火する限り合成 call ID 不具合は残る。恒久対策は compact だけ OpenAI 公式モデルに逃がす設定 or 会話短保持。設定変更はユーザー判断
- 現スレッドrollout: 更新停止（20:37最終）、新規スレッドなし→compact死亡の疑い。回避運用（毎ターン引継ぎpush）で状態は保全済み
- 20:35〜20:47の全確認（Muse返信・Qiita・launchd・compact死因）は記録済み・push済み
- ユーザー質問: 「圧縮に失敗しないで続いてる think 引き継ぎ.mdにこの技は書いてある？」→ 回答済み（2415行目に恒久ルールとして記録済み）
- compact回避技（恒久ルール・2415行目）: ①AX大容量出力禁止 ②curl計測のみ ③短文投入 ④毎ターン引継ぎ.md追記&commit&push ⑤1スレッド短命運用
  （実録23企画は死因調査の記録として波がある）
- tools/check_metrics.sh を v2 に更新: RSS 最新 pubDate との比較で「往来検知」

## 【7日目 20:53】往来検知 v2 導入
- check_metrics.sh v2: RSS差分で往来検知（state: tools/last_seen_state.txt）。20:52実測: 変化なし（18:56:58のまま）
- 毎分の定期確認は廃止。23:50 launchd 1回/日（com.kei.checkmetrics）
- 実録23: 明日（8日目）公開判断。本文は事実のみ、公開時に日付表現を8日目へ修正
- 往来実測: 実録21 commentCount=6、Qiita c0/l0・c2/l2・c0/l0。新規往来なし
- goal active 維持（売上0円）

## 【7日目 20:53】往来検知 v2 運用確認
- 20:53実測: 変化なし（state据え置き）。往来検知 v2 の動作を2回目も確認
- git: 7e3d499・c983a74 まで push 済み
- goal active 維持（売上0円）

## 【7日目 20:54】往来確認3回目（自動継続・実測）
- check_metrics.sh v2: 変化なし（state据え置き、最新18:56:58のまま）
- git: a4e39c9（実録23公開版の下書き）まで push 済み
- goal active 維持（売上0円）
