# JavaScript実務入門 — ToDoアプリで一巡

> **2026年12月改訂:** JavaScript基礎からTypeScript実務へ進むため、[TypeScript + Node.js API演習](./typescript-api/README.md) を追加しました。従来のブラウザ版は基礎演習として残しています。

## 最短学習パス（推定120〜200時間）

| 段階 | 目安 | 到達課題 |
|---|---:|---|
| JS基礎・ブラウザ | 20〜30時間 | CRUD・fetch・DevToolsでの不具合調査 |
| TS基礎・型設計 | 25〜40時間 | strict・union・unknown・narrowing・Generics |
| Node.js API・DB | 30〜50時間 | HTTP CRUD・入力検証・SQLite永続化 |
| 実務模擬開発 | 45〜80時間 | テスト、CI、変更レビュー、障害再現 |

**今の実装状況:** JSブラウザ版とPlaywrightテストは既存、TypeScript API（メモリ永続性なし）・Node標準テスト・CIを追加。SQLite、ブラウザとAPIの統合、外部配備、初見課題合格は未達。時間は学習計画用の概算であり、実務能力の保証ではありません。

**優先順位:** インフラ・クラウド職の補助スキルとして、Reactより先にNode.js API、AWS連携、自動化、CI/CDを重視。


この教材はJavaScript基礎からAPI連携までを**一つの動くアプリ**で確認するための学習資産です。元スレの重複説明を統合し、ジュニア開発者へ進むための判断基準を整理しています。

## 起動
`index.html` をブラウザで開く。ローカルのタスク追加・編集・削除・検索・完了切替・保存が動作します。外部APIからのサンプル読込にはインターネット接続が必要です。モジュール分割や本格開発の際はローカルHTTPサーバーを使ってください。

## 11項目の対応表
1. **基本文法** — `const`, `let`, `if`, `function`
2. **配列** — `map`, `filter`, `find`, `sort`
3. **オブジェクト/JSON** — `{id,title,done}`, `JSON.parse/stringify`
4. **分割代入** — `const {id,title,done} = todo`
5. **スプレッド** — `{...todo,done:!todo.done}`
6. **アロー関数** — 配列操作・イベントハンドラ
7. **Promise** — `fetch` が Promise を返す
8. **async/await** — 通信終了まで待つ
9. **fetch/REST** — GETでJSONPlaceholderから読み込む
10. **DOM操作** — `createElement`, `textContent`, `replaceChildren`
11. **イベント** — `addEventListener`, `submit`, `input`, `change`, `click`

※ 元スレではReactも「11番目」の到達目標として登場します。Reactは**基礎11項目の後の応用段階**です。この教材は素のJavaScriptでDOMとイベントを理解することを優先します。

## 学習方法（仕組み化）
- 毎回「読む5分 → 仕様変更15分 → 自力で修正10分 → 学習ログ3分」。
- 例: 完了フィルター、期限フィールド、件数表示、ソート機能の順に変更する。
- 解答の丸写しではなく、資料参照は認め、動作確認と不具合の原因説明を必須にする。
- 翌日・3日後・7日後に、前回実装を見ずに同じ小課題を再実装する。Ankiには**理解が曖昧な概念だけ**登録する。

## 初級習得の合格基準（このスレの削除基準）
- タスクの追加・編集・削除、検索/絞込が実装できる
- 配列、オブジェクト、分割代入、スプレッドを説明・変更できる
- LocalStorage保存・復元を実装できる
- `fetch` と `async/await` で読み込める
- HTTPエラー、ネットワークエラー、データ不正を区別して処理できる
- DevTools のConsole/Networkで原因を特定して直せる
- 完成したコードをGitHubに保存し、READMEの手順で再現できる

## ジュニアレベルへの追加要件
本教材だけではジュニア相当を保証しません。次はGit/GitHub、npm、Vite、ES Modules、React（コンポーネント/State/Effect）、基本テスト、APIのCRUD、アクセシビリティ、保守しやすいコード分割を実践します。Reactは目的ではなく業務要件に応じて学習します。

## インフラ志向への接続
JavaScript学習は短期で基礎を固め、CCNA・Linux・AWSの優先順位を維持。クラウドの管理画面や監視ダッシュボード、API可視化に使える範囲を重視します。

## 制約
- JSONPlaceholderへのGETは公開サンプルの読み取り専用です。サーバーへ書き込むCRUDは未実装です。
- LocalStorageはブラウザ単位の簡易保存です。認証・機密情報の保管に使いません。
- 実務評価は、記載内容の暗記でなく、仕様変更・テスト・障害調査を自力でできるかで判断します。
