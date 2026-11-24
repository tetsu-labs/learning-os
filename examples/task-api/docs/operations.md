# Task API v0.3 運用演習

## Flyway
新規DBはV1で初期化し、Hibernateはvalidateのみ実行する。
旧版で作成済みのDBにはFlyway履歴がないため、そのまま起動すると失敗する可能性がある。
学習用の空DBで検証するか、バックアップとスキーマ照合を行った上で明示的にFlyway baseline version 1を設定する。既存データを無断で削除しない。

## Health
curl -fsS http://localhost:8080/actuator/health
UPを確認する。DOWNならアプリログ、DBログ、接続設定を調べる。

## Terraform 第一段階
infra/ はECRとCloudWatch Logsの準備のみ。AWSアカウント・権限・料金を確認してから terraform init / validate / plan を実行する。applyは明示的な承認後に行う。
ECS、VPC、RDS、IAM、デプロイは未実装。ロググループだけではアプリログは転送されない。
AWSへの実デプロイは未実施。
