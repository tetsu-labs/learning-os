# Learning OS Reader (MV3)
Start the backend on 127.0.0.1:8000. In Chrome open chrome://extensions, enable developer mode and load this directory as unpacked. Select a term on a page, use the context menu, then open the extension and confirm the term and category. Ping-t results are entered manually using the result selector; no automatic scraping, login access or question text collection. Only the selected term is stored locally before confirmation. The backend is intended for loopback use, not public exposure. Existing concept names are matched by type and case-insensitive name; existing definitions are not overwritten. Browser installation and live integration remain to be tested.

## Ping-t 即時用語辞書 (v0.2.0)

1. Chrome の `chrome://extensions` で開発者モードを有効にしてこの `extension` フォルダを読み込む（既存の拡張は更新ボタンで再読み込み）。
2. 拡張のポップアップから「Ping-t 用語辞書」を開く。Anki データ集 v5 の ZIP を展開し、CCNA、AWS SAA、Linux、IT技術英語の各 TSV をインポートする。ファイル名による分類、または手動分類を選択できる。Anki のテキスト書き出し（先頭2列: 用語・定義）も対応。
3. 学習中の分野を選び、Ping-t 上で用語を選択すると辞書を表示。Alt キーを押しながら単語にマウスを重ねてもローカル辞書を検索できる。既知語の検索にはサーバー・APIキーは不要。
4. 未登録語は「AIに聞く」で問い合わせ、その回答をローカル辞書に自動登録する。自動問い合わせを設定で有効にすると選択した未登録語を自動照会する（初期設定はオフ）。AI の回答は未検証として表示され、修正・削除可能。

### AI問い合わせの準備
リポジトリのルートで依存パッケージをインストールする。
```sh
python -m pip install -r backend/requirements.txt
```
OpenAI API キーをローカルの環境変数 `OPENAI_API_KEY` に設定する（PowerShell: `$env:OPENAI_API_KEY="自分のキー"`、bash: `export OPENAI_API_KEY="自分のキー"`）。
```sh
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```
既定モデルは `gpt-4.1-mini`（`LEARNING_OS_GLOSSARY_MODEL` で変更可）。API利用料金はChatGPT契約と別。キーやAnkiデータをGitHubに保存しないこと。
辞書はChromeのローカルストレージに保存し、設定画面からJSONに書き出せる。AIには選択語と分野のみを送る。問題の全文・ログイン情報・学習履歴は送らない。用語の選択に限定し、Ping-tの利用規約に従う。
