# Learning OS Reader (MV3)
Start the backend on 127.0.0.1:8000. In Chrome open chrome://extensions, enable developer mode and load this directory as unpacked. Select a term on a page, use the context menu, then open the extension and confirm the term and category. Ping-t results are entered manually using the result selector; no automatic scraping, login access or question text collection. Only the selected term is stored locally before confirmation. The backend is intended for loopback use, not public exposure. Existing concept names are matched by type and case-insensitive name; existing definitions are not overwritten. Chrome for Testingで辞書のブラウザ統合テスト済み。実際のChatGPTプラン認証・通信は別途確認する。

## Ping-t 即時用語辞書 (v0.3.0)

1. Chrome の `chrome://extensions` で開発者モードを有効にしてこの `extension` フォルダを読み込む（既存の拡張は更新ボタンで再読み込み）。
2. 拡張のポップアップから「Ping-t 用語辞書」を開く。Anki データ集 v5 の ZIP を展開し、CCNA、AWS SAA、Linux、IT技術英語の各 TSV をインポートする。ファイル名による分類、または手動分類を選択できる。Anki のテキスト書き出し（先頭2列: 用語・定義）も対応。
3. 学習中の分野を選び、Ping-t 上で用語を選択すると辞書を表示。Alt キーを押しながら単語にマウスを重ねてもローカル辞書を検索できる。既知語の検索にはサーバー・APIキーは不要。
4. 未登録語は「AIに聞く」で問い合わせ、その回答をローカル辞書に自動登録する。自動問い合わせを設定で有効にすると選択した未登録語を自動照会する（初期設定はオフ）。AI の回答は未検証として表示され、修正・削除可能。

### AI問い合わせの準備
リポジトリのルートで依存パッケージをインストールする。
```sh
python -m pip install -r backend/requirements.txt
```
既定は公式の Sign in with ChatGPT（APIキー不要）。ローカルでバックエンドを単一ワーカーで起動する。
```sh
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```
辞書設定の **Continue with ChatGPT** を押し、公式認証ページでアカウントとプラン利用許可を選択する。ログイン後「接続状態を確認」を押す。未登録語を選択して「AIで調べて登録」を押し、定義が保存され、再検索で問い合わせが発生しないことを確認する。APIキーは不要。プラン利用枠は共有され、上限時は停止する。利用枠・追加クレジットの設定はChatGPT側で管理する。
認証情報はユーザーのホームディレクトリの `~/.learning-os/chatgpt/` に保存する（WindowsはDPAPIで暗号化、Unixは所有者限定権限）。認証コードはログに出さない。APIキー・認証ファイル・AnkiデータはGitHubに保存しない。別アカウントはバックエンド起動時に `LEARNING_OS_CHATGPT_PROFILE` を別の名前に設定する。利用モデルはアカウントのカタログから取得し、必要に応じて `LEARNING_OS_CHATGPT_MODEL` で指定可能。
通常APIを使う場合だけ明示的に `LEARNING_OS_GLOSSARY_PROVIDER=api` と `OPENAI_API_KEY` を設定する（別料金）。ChatGPTプランで失敗しても自動切替しない。複数のバックエンドプロセスで同一プロファイルを使わないこと。
公式仕様: https://developers.openai.com/siwc/token-sharing-open-source
辞書はChromeのローカルストレージに保存し、設定画面からJSONに書き出せる。AIには選択語と分野のみを送る。問題の全文・ログイン情報・学習履歴は送らない。用語の選択に限定し、Ping-tの利用規約に従う。
