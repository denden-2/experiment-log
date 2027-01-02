# tools/ — 実験メトリクス検証スクリプト

## check_metrics.sh
note のスキ・コメント数、公開記事数、Qiita の記事反応数を curl で一括実測します。

```bash
bash tools/check_metrics.sh
```

## 注意点（実測で判明した落とし穴）
- note の RSS は **User-Agent がないと0件**になる → `-H "User-Agent: ..."` 必須
- note の RSS は **`<entry>` ではなく `<item>`** タグで数える
- Qiita は公式 API `https://qiita.com/api/v2/items/<ID>` が匿名で叩ける（public フィールドは None）

## 関連
- Qiita記事3: https://qiita.com/kei_syachiku/items/72308dbbead0ea83e923（cron × curl の0円検算環境）

## 2027-01-02 更新
- 対象記事を実録21（nfa5756e0544f）に更新（実録20・19は据え置き）
- 実測: 実録21 likeCount=1（AX表示9スキとの差異は注記どおり）、記事20本、Qiita likes2/comments2
