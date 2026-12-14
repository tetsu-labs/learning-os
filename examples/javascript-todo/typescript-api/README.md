# TypeScript + Node.js REST API実務演習

既存 `../index.html` のブラウザ学習を残したまま、独立したTypeScriptのAPIを追加する。初版はNode.js標準HTTPサーバー、strict TypeScript、入力バリデーション、優先度付きCRUD、標準テストランナーを扱う。

## 環境
Node.js 22以上、npm。

```bash
npm install
npm run typecheck
npm test
npm start
```

## API
| メソッド | パス | 動作 |
|---|---|---|
| GET | /health | 正常性確認 |
| GET | /todos | 一覧（高→中→低） |
| POST | /todos | `{"title":"CCNA","priority":"high"}` |
| GET | /todos/:id | 単一取得 |
| PATCH | /todos/:id | `{"done":true}` など部分更新 |
| DELETE | /todos/:id | 削除 |

## 主要学習ポイント
- `unknown` 入力を型ガードしてから扱う。`as any` で回避しない。
- `type`、`Pick`、`Partial`、文字列リテラルunion、`Record` を使う。
- `strict`、`noUncheckedIndexedAccess`、`exactOptionalPropertyTypes` を有効化。
- 入力不正400・存在しない404・許可しないメソッド405を区別。
- `node --test` と `fetch` でHTTPレベルのテストを書く。

## 限界と次の段階
初版は**メモリ保持**。プロセス再起動でデータが失われる。認証・データベース・マイグレーション・構造化ログ・外部公開時のセキュリティ対策は未実装。現在のブラウザ版はこのAPIと未接続。

次は①SQLite永続化（repository境界）、②ブラウザクライアントを`fetch`で接続、③異常系テスト・GitHub Actions、④Docker/クラウド配備、⑤初見Issue演習の順で拡張する。

## 演習
1. `dueDate` を任意型として追加し、無効日付を拒否する。
2. `?done=false` で一覧を絞り込む。
3. 各APIレスポンスに一貫したエラーフォーマットを導入する。
4. `TodoStore` インターフェースを定義してSQLite版と差し替える。

実務能力の判定は、回答の暗記ではなく、この実装を初見仕様に従い変更・テストし、障害原因を説明できること。
