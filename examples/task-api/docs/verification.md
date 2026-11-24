# 教材検証 2026-11-24
対象: 0d57bb58
Java 21.0.12.1: 演習1–35の解答を独立したJavaプログラムで実行し35/35成功。31–35は代表入力のみ。
SQLite in-memory: 演習36–40を2行のサンプルデータで実行し5/5成功。MySQL/H2の実行証跡ではない。
41–50、改修10問、障害10問、卒業試験は未実行。Maven/Docker/Terraformは検証環境に未導入。AWS未デプロイ。GitHub Actionsの最新push結果は取得できない。
静的レビュー: Task EntityとV1の列定義は整合。Dockerfileはcurl導入後に非rootへ切替。実ビルド未確認。
判定: リリース候補継続。