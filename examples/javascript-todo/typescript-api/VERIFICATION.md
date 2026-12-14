# TypeScript API検証記録（2026-12-14）

## ローカル再現テスト

GitHubに保存した `src/core.ts` / `src/server.ts` の内容をもとにローカル環境で再現し、Node.js 22.16.0とTypeScript 5.8.3で以下を確認した。

| 項目 | 結果 |
|---|---|
| `tsc --noEmit` strict型チェック | PASS |
| health / POST / GET / PATCH / DELETE | PASS |
| 不正入力の400応答・サーバー継続 | PASS |
| 優先度 high→low の並び替え | PASS |
| `node --test` | 3 passed / 0 failed |

実行した統合テストのTAP出力: `tests 3, pass 3, fail 0`。これは**ローカル再現環境**での確認であり、GitHub Actionsの実行ログを確認した結果ではない。

## 環境上の制限

- npmレジストリにアクセスできず、依存パッケージの新規ダウンロードは未実施。
- ローカルにあるTypeScript 5.8.3・Node型定義を使用。`package.json` の `typescript: ^5.9.0` と**厳密に同一の依存バージョン**ではない。
- GitHub Actionsのこのコミットに対する実行結果は取得できていない。CIの成功判定をこの報告で代用しないこと。

## 次の検証

1. GitHub Actions画面で `JavaScript to TypeScript API CI` の実行結果とログを確認する。
2. CIが通ればSQLite永続化と再起動復元テストを追加する。
3. 次にブラウザ版をAPIに接続し、Playwrightを統合する。
