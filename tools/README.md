# tools/ — 実験メトリクス検証スクリプト

このフォルダは「盛らない・数字は実測のみ」ルールを支える検算ツールです。

## check_metrics.sh

note のスキ・コメント数、公開記事数、Qiita の記事反応数を curl で一括実測します。

```bash
bash tools/check_metrics.sh
```

出力例（2027-01-01 00:52 JST 実測）:

```
=== note: 実録18（n5c7c06e28daf）のスキ・コメント数 ===
   3 commentCount":0
   1 likeCount":2
=== note: 公開記事数（RSS・UA必須） ===
16
=== Qiita: 記事の反応数（API） ===
likes: 0 comments: 0
```

## 注意点（実測で判明した落とし穴）

- note の RSS は **User-Agent がないと0件**になる → `-H "User-Agent: ..."` 必須
- note の RSS は `<entry>` ではなく **`<item>`** タグで記事数を取る（旧引き継ぎの記述は誤りだった）
- Qiita は公式 API `https://qiita.com/api/v2/items/<ID>` が匿名で叩ける

## 関連

- Qiita 記事: https://qiita.com/kei_syachiku/items/9fcdeca52e5bd0c2ab9e
- GitHub repo: https://github.com/denden-2/experiment-log（public）
- note: https://note.com/feature_tomorrow
