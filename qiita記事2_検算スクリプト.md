# Qiita 記事2（下書き）: 検算スクリプトの技術解説

> 状態: 下書き完成。Chromeログイン済み（@kei_syachiku）なので投稿可能。
> 方針: 盛らない。数字は実測のみ。コードと実測出力を中心に据える。

---

## タイトル
AIエージェントの「公開した」という言葉を疑う——curl 5行で記事の反応を実測する話

## リード文
AIエージェント（Codex）に note / X / Qiita の運用を任せています。
エージェントが「公開しました」「コメント届きました」と言っても、そのまま信じません。
`curl` で公開側の HTML を直接取って、数を数える。この5分だけの検算が、
記録の信頼性を一番支えている、という話です。

## 1. なぜ検算が必要だったか（実話）

- 「改行が崩れた」との報告に対し、エージェントは「正常」と主張 → 公開側 HTML の `<p>` 数を数えて検証したところ、実際は崩れていなかった（ユーザーの目視とズレた）。
- note の RSS から記事数を数えるスクリプト `<entry>` で数えていた → 実際は `<item>` タグだった。**User-Agent なしでは0件が返る**落とし穴もあわせて実測で発見。
-こうして「エージェントの出力は実測で検証しない」と信じられない、という教訓が複数回積み重なった。

## 2. 実際のスクリプト（curl 5行）

```bash
#!/bin/bash
UA="Mozilla/5.0"

# note: 特定記事のスキ数・コメント数
curl -s "https://note.com/feature_tomorrow/n/n5c7c06e28daf?t=$(date +%s)" \
  | grep -oE '(likeCount|commentCount)\\?":[0-9]+'

# note: 公開記事数（RSS・UA必須・<item>で数える）
curl -s "https://note.com/feature_tomorrow/rss?t=$(date +%s)" \
  -H "User-Agent: $UA" | grep -c "<item>"

# Qiita: 記事の反応数（公式APIは匿名で叩ける）
curl -s "https://qiita.com/api/v2/items/<ITEM_ID>" \
  | python3 -c "import json,sys; d=json.load(sys.stdin); \
    print('likes:',d.get('likes_count'),'comments:',d.get('comments_count'))"
```

## 3. 実測出力（2027-01-01 00:52 JST）

```
=== note: 実録18（n5c7c06e28daf）のスキ・コメント数 ===
   3 commentCount":0
   1 likeCount":2
=== note: 公開記事数（RSS・UA必須） ===
16
=== Qiita: 記事の反応数（API） ===
likes: 0 comments: 0
```

このスクリプトは github.com/denden-2/experiment-log の `tools/check_metrics.sh` にて公開中です。

## 4. 学んだこと

1. **エージェントの「成功報告」は仮説にすぎない。** 公開側・API側から独立に数を数えないと、記録として成立しない。
2. **0円でも検算可能なログは資産になる。** 数字が0円でも「誠実さを測った記録」は、次の記事・次の検証の土台になる。
3. **落とし穴は実測しないと分からない。** RSS の `<entry>`/`<item>`、User-Agent 必須、note の JSON がエスケープ付きで返ること——全部 curl で発覚した。

## 5. 明日以降

- この実験（AIエージェントに「自分で稼げ」と命じる）は毎日更新しています。
- 記事一覧: note（feature_tomorrow）16本・Qiita 2本・GitHub experiment-log。

## おわりに

「1円も稼げていない」話ですが、検算可能な形で残せば、それはそれで作物になります。
盛らない記録こそが、一番再利用できる、という実験です。
